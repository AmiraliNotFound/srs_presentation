/**
 * ============================================================================
 * SRS MOBILE PRESENTER REMOTE
 * Ultra-minimalist stage controller with Volume Up/Down & MediaSession shortcuts
 * ============================================================================
 */

class PresenterRemote {
  constructor() {
    this.slides = [];
    this.quizzes = {};
    this.interludes = [];
    this.activeVideo = null;
    this.state = { slideIndex: 0, fragmentIndex: -1, totalFragments: 0 };
    this.presenterConnected = false;
    this.presenterRemoteReady = false;

    this.socket = null;
    this.pingTimer = null;
    this.pollTimer = null;
    this.timerInterval = null;
    this.timerSync = {
      durationSeconds: 900,
      remainingAtSync: 900,
      syncedAtMs: Date.now(),
      running: true,
    };

    // Volume shortcut direction: true => Vol+ = Next, Vol- = Prev
    this.volUpIsNext = this.loadVolPref();
    this.mediaArmed = false;
    this.silentAudio = null;
    this.wakeLock = null;

    this.els = {
      deckDot: document.getElementById('deck-dot'),
      deckStatus: document.getElementById('deck-status-text'),
      timer: document.getElementById('presentation-timer'),
      counter: document.getElementById('slide-counter'),
      btnJump: document.getElementById('btn-jump'),

      speaker: document.getElementById('speaker-name'),
      slideTag: document.getElementById('slide-tag'),
      title: document.getElementById('slide-title'),
      stepProgress: document.getElementById('step-progress'),
      nextPreview: document.getElementById('next-preview'),
      cueWrap: document.getElementById('cue-wrap'),
      cueBody: document.getElementById('cue-body'),

      swipeArea: document.getElementById('swipe-area'),
      btnPrev: document.getElementById('btn-prev'),
      btnNext: document.getElementById('btn-next'),

      btnArmVol: document.getElementById('btn-arm-vol'),
      volArmState: document.getElementById('vol-arm-state'),
      btnVolDir: document.getElementById('btn-vol-dir'),
      volDirLabel: document.getElementById('vol-dir-label'),
      btnHud: document.getElementById('btn-hud'),
      btnFs: document.getElementById('btn-fs'),
      btnVidPlay: document.getElementById('btn-vid-play'),
      btnVidMute: document.getElementById('btn-vid-mute'),
      btnQuiz: document.getElementById('btn-quiz'),

      drawer: document.getElementById('jump-drawer'),
      jumpList: document.getElementById('jump-list'),
      btnCloseJump: document.getElementById('btn-close-jump'),
    };

    this.init();
  }

  loadVolPref() {
    try {
      return localStorage.getItem('srs_vol_up_next') !== '0';
    } catch {
      return true;
    }
  }

  saveVolPref(val) {
    try {
      localStorage.setItem('srs_vol_up_next', val ? '1' : '0');
    } catch {}
  }

  async init() {
    this.updateVolDirLabel();
    this.bindControls();
    this.bindHardwareKeys();
    await this.fetchSlides();
    await this.fetchState();
    this.connectSocket();
    this.requestWakeLock();
    this.startTimerLoop();
    this.pollTimer = setInterval(() => {
      if (!this.socket || this.socket.readyState !== WebSocket.OPEN) {
        this.fetchState();
      }
    }, 4000);
  }

  bindControls() {
    this.els.btnNext.addEventListener('click', () => this.sendCmd('next', this.els.btnNext));
    this.els.btnPrev.addEventListener('click', () => this.sendCmd('prev', this.els.btnPrev));
    this.els.btnHud.addEventListener('click', () => this.sendCmd('hud'));
    this.els.btnFs.addEventListener('click', () => this.sendCmd('fullscreen'));
    if (this.els.btnVidPlay) {
      this.els.btnVidPlay.addEventListener('click', () => this.sendCmd('video_toggle', this.els.btnVidPlay));
    }
    if (this.els.btnVidMute) {
      this.els.btnVidMute.addEventListener('click', () => this.sendCmd('video_mute', this.els.btnVidMute));
    }

    this.els.btnQuiz.addEventListener('click', () => {
      const slide = this.slides[this.state.slideIndex || 0];
      const qid = slide && slide.quizTrigger;
      if (qid) this.revealQuiz(qid);
    });

    this.els.btnVolDir.addEventListener('click', () => {
      this.volUpIsNext = !this.volUpIsNext;
      this.saveVolPref(this.volUpIsNext);
      this.updateVolDirLabel();
      this.haptic(10);
    });

    this.els.btnArmVol.addEventListener('click', () => this.toggleArmMediaKeys());

    this.els.btnJump.addEventListener('click', () => this.openJump());
    this.els.btnCloseJump.addEventListener('click', () => this.closeJump());
    this.els.drawer.addEventListener('click', (e) => {
      if (e.target === this.els.drawer) this.closeJump();
    });

    // Horizontal swipe on context area
    let touchX = null;
    this.els.swipeArea.addEventListener('touchstart', (e) => {
      touchX = e.touches && e.touches[0] ? e.touches[0].clientX : null;
    }, { passive: true });
    this.els.swipeArea.addEventListener('touchend', (e) => {
      if (touchX === null) return;
      const endX = e.changedTouches && e.changedTouches[0] ? e.changedTouches[0].clientX : touchX;
      const dx = endX - touchX;
      touchX = null;
      if (Math.abs(dx) > 48) {
        if (dx < 0) this.sendCmd('next', this.els.btnNext);
        else this.sendCmd('prev', this.els.btnPrev);
      }
    }, { passive: true });
  }

  bindHardwareKeys() {
    window.addEventListener('keydown', (e) => {
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) return;

      const key = e.key || '';
      const code = e.code || '';
      const kc = e.keyCode || 0;

      // Volume Up / Down (Android / Bluetooth clickers / WebViews that pass AudioVolumeUp/Down)
      const isVolUp = key === 'AudioVolumeUp' || key === 'VolumeUp' || code === 'AudioVolumeUp' || kc === 175 || kc === 24;
      const isVolDown = key === 'AudioVolumeDown' || key === 'VolumeDown' || code === 'AudioVolumeDown' || kc === 174 || kc === 25;

      if (isVolUp) {
        e.preventDefault();
        this.triggerVolumeAction(true);
        return;
      }
      if (isVolDown) {
        e.preventDefault();
        this.triggerVolumeAction(false);
        return;
      }

      // Standard presenter clickers & keyboard shortcuts
      if (['ArrowRight', 'PageDown', 'Space', ' ', 'MediaTrackNext'].includes(key) || ['ArrowRight', 'PageDown', 'Space'].includes(code)) {
        e.preventDefault();
        this.sendCmd('next', this.els.btnNext);
      } else if (['ArrowLeft', 'PageUp', 'MediaTrackPrevious'].includes(key) || ['ArrowLeft', 'PageUp'].includes(code)) {
        e.preventDefault();
        this.sendCmd('prev', this.els.btnPrev);
      } else if (code === 'KeyH') {
        e.preventDefault();
        this.sendCmd('hud');
      } else if (code === 'KeyF') {
        e.preventDefault();
        this.sendCmd('fullscreen');
      }
    }, { passive: false });
  }

  triggerVolumeAction(isUp) {
    const goNext = this.volUpIsNext ? isUp : !isUp;
    if (goNext) this.sendCmd('next', this.els.btnNext);
    else this.sendCmd('prev', this.els.btnPrev);
  }

  updateVolDirLabel() {
    this.els.volDirLabel.textContent = this.volUpIsNext ? 'Vol+ → Next' : 'Vol− → Next';
  }

  toggleArmMediaKeys() {
    if (this.mediaArmed) {
      this.mediaArmed = false;
      if (this.silentAudio) {
        try { this.silentAudio.pause(); } catch {}
      }
      this.els.btnArmVol.classList.remove('armed');
      this.els.volArmState.textContent = 'Off';
      return;
    }

    try {
      // Tiny silent WAV loop to claim OS MediaSession for Bluetooth/headset/media keys
      if (!this.silentAudio) {
        const silentWav = 'data:audio/wav;base64,UklGRigAAABXQVZFZm10IBIAAAABAAEARKwAAIhYAQACABAAAABkYXRhAgAAAAEA';
        this.silentAudio = new Audio(silentWav);
        this.silentAudio.loop = true;
        this.silentAudio.volume = 0.01;
      }
      this.silentAudio.play().then(() => {
        this.mediaArmed = true;
        this.els.btnArmVol.classList.add('armed');
        this.els.volArmState.textContent = 'Armed';
        this.registerMediaSession();
      }).catch(() => {
        this.els.volArmState.textContent = 'Blocked';
      });
    } catch {
      this.els.volArmState.textContent = 'N/A';
    }
  }

  registerMediaSession() {
    if (!('mediaSession' in navigator)) return;
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: 'SRS Presentation Remote',
        artist: 'University of Tehran',
      });
      navigator.mediaSession.setActionHandler('nexttrack', () => this.sendCmd('next', this.els.btnNext));
      navigator.mediaSession.setActionHandler('previoustrack', () => this.sendCmd('prev', this.els.btnPrev));
      navigator.mediaSession.setActionHandler('seekforward', () => this.sendCmd('next', this.els.btnNext));
      navigator.mediaSession.setActionHandler('seekbackward', () => this.sendCmd('prev', this.els.btnPrev));
    } catch {}
  }

  async requestWakeLock() {
    if ('wakeLock' in navigator) {
      try {
        this.wakeLock = await navigator.wakeLock.request('screen');
      } catch {}
    }
    document.addEventListener('visibilitychange', async () => {
      if (document.visibilityState === 'visible') {
        this.renderTimer();
        if (this.socket && this.socket.readyState === WebSocket.OPEN) {
          this.socket.send(JSON.stringify({ type: 'PING' }));
        } else {
          this.fetchState();
        }
        if ('wakeLock' in navigator) {
          try { this.wakeLock = await navigator.wakeLock.request('screen'); } catch {}
        }
      }
    });
  }

  haptic(ms = 14) {
    if (navigator.vibrate) {
      try { navigator.vibrate(ms); } catch {}
    }
  }

  flashBtn(btn) {
    if (!btn) return;
    btn.classList.add('flash');
    setTimeout(() => btn.classList.remove('flash'), 160);
  }

  async fetchSlides() {
    try {
      const res = await fetch('/api/slides');
      if (!res.ok) return;
      const data = await res.json();
      this.slides = data.slides || [];
    } catch {}
  }

  async fetchState() {
    try {
      const res = await fetch('/api/remote/state', { cache: 'no-store' });
      if (!res.ok) return;
      const data = await res.json();
      this.applySync(data);
    } catch {}
  }

  connectSocket() {
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${proto}//${window.location.host}/ws?role=remote`;
    try {
      const ws = new WebSocket(wsUrl);
      this.socket = ws;

      ws.addEventListener('open', () => {
        clearInterval(this.pingTimer);
        this.pingTimer = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ type: 'PING' }));
        }, 20000);
      });

      ws.addEventListener('message', (evt) => {
        try {
          const msg = JSON.parse(evt.data);
          if (msg.type === 'STATE_SYNC') {
            this.applySync(msg);
          } else if (msg.type === 'PONG' && msg.timer) {
            this.syncTimer(msg.timer);
          }
        } catch {}
      });

      ws.addEventListener('close', () => {
        clearInterval(this.pingTimer);
        this.presenterConnected = false;
        this.presenterRemoteReady = false;
        this.updateDeckStatus();
        setTimeout(() => this.connectSocket(), 2500);
      });
    } catch {}
  }

  sendCmd(cmd, flashEl = null, slideIndex = null) {
    this.haptic(14);
    this.flashBtn(flashEl);

    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({ type: 'REMOTE_CMD', cmd, slideIndex }));
    } else {
      fetch('/api/remote/cmd', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cmd, slideIndex }),
      }).catch(() => {});
    }
  }

  revealQuiz(quizId) {
    this.haptic(18);
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({ type: 'QUIZ_REVEAL', quizId }));
    } else {
      fetch('/api/remote/cmd', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cmd: 'quiz_reveal', quizId }),
      }).catch(() => {});
    }
  }

  applySync(payload) {
    if (!payload) return;
    if (payload.state) this.state = payload.state;
    if (payload.timer) this.syncTimer(payload.timer);
    this.activeVideo = payload.activeVideo || null;
    if (Array.isArray(payload.interludes)) this.interludes = payload.interludes;
    if (payload.quizzes) this.quizzes = payload.quizzes;
    if (typeof payload.presenterConnected === 'boolean') {
      this.presenterConnected = payload.presenterConnected;
    }
    if (typeof payload.presenterRemoteReady === 'boolean') {
      this.presenterRemoteReady = payload.presenterRemoteReady;
    }
    this.updateDeckStatus();
    this.render();
  }

  syncTimer(timer) {
    if (!timer || typeof timer.remainingSeconds !== 'number') return;
    this.timerSync = {
      durationSeconds: Number(timer.durationSeconds || 900),
      remainingAtSync: Number(timer.remainingSeconds),
      syncedAtMs: Date.now(),
      running: Boolean(timer.running),
    };
    this.renderTimer();
  }

  updateDeckStatus() {
    this.els.deckDot.classList.remove('online', 'warn');
    this.els.deckStatus.classList.remove('online', 'warn');
    if (this.presenterConnected && this.presenterRemoteReady) {
      this.els.deckDot.classList.add('online');
      this.els.deckStatus.classList.add('online');
      this.els.deckStatus.textContent = 'Deck Live';
    } else if (this.presenterConnected) {
      this.els.deckDot.classList.add('warn');
      this.els.deckStatus.classList.add('warn');
      this.els.deckStatus.textContent = 'Reload Deck Tab';
    } else {
      this.els.deckStatus.textContent = 'No Laptop';
    }
  }

  startTimerLoop() {
    clearInterval(this.timerInterval);
    this.renderTimer();
    this.timerInterval = setInterval(() => {
      this.renderTimer();
    }, 250);
  }

  getRemainingSeconds() {
    if (!this.timerSync) return 900;
    let rem = this.timerSync.remainingAtSync;
    if (this.timerSync.running) {
      rem -= (Date.now() - this.timerSync.syncedAtMs) / 1000;
    }
    return rem;
  }

  renderTimer() {
    if (!this.els.timer) return;
    const rem = this.getRemainingSeconds();
    const absFloor = Math.floor(Math.abs(rem));
    const sec = rem > 0 ? Math.ceil(rem) : (absFloor === 0 ? 0 : -absFloor);
    const neg = sec < 0;
    const abs = Math.abs(sec);
    const m = Math.floor(abs / 60);
    const s = abs % 60;
    const paused = this.timerSync && !this.timerSync.running;
    const warn = !paused && !neg && sec <= 60;

    this.els.timer.textContent = `${neg ? '-' : ''}${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    this.els.timer.classList.toggle('overtime', neg);
    this.els.timer.classList.toggle('warn', warn);
    this.els.timer.classList.toggle('paused', paused);
  }

  escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  render() {
    if (!this.slides.length) return;
    const total = this.slides.length;
    const idx = Math.max(0, Math.min(this.state.slideIndex || 0, total - 1));
    const slide = this.slides[idx];

    this.els.counter.textContent = `${String(idx + 1).padStart(2, '0')} / ${String(total).padStart(2, '0')}`;
    this.els.speaker.textContent = slide.speakerShort || 'A. Navidi';
    this.els.speaker.className = 'speaker-name ' + (
      slide.speaker === 'person2' ? 'p2' : slide.speaker === 'person3' ? 'p3' : 'p1'
    );
    this.els.slideTag.textContent = this.activeVideo ? `${slide.slideId || ''} · VIDEO` : (slide.slideId || '');
    this.els.title.innerHTML = this.activeVideo
      ? this.escapeHtml(this.activeVideo.title || 'Video')
      : this.escapeHtml(slide.headline || slide.manimScene || '');

    // Step progress
    const steps = slide.steps || [];
    const fragIdx = this.state.fragmentIndex ?? -1;
    if (steps.length > 0 && !this.activeVideo) {
      this.els.stepProgress.innerHTML = steps
        .map((_, sIdx) => {
          let cls = 'step-seg';
          if (sIdx < fragIdx) cls += ' done';
          else if (sIdx === fragIdx) cls += ' active';
          return `<span class="${cls}"></span>`;
        })
        .join('');
      this.els.stepProgress.classList.remove('hidden');
    } else {
      this.els.stepProgress.classList.add('hidden');
    }

    // Next step / video / slide preview
    if (this.activeVideo) {
      if (idx + 1 < total) {
        const nxt = this.slides[idx + 1];
        this.els.nextPreview.textContent = `Next Slide › ${nxt.slideId}: ${nxt.headline}`;
      } else {
        this.els.nextPreview.textContent = 'End of Video';
      }
    } else if (fragIdx + 1 < steps.length) {
      this.els.nextPreview.textContent = `Next (${fragIdx + 2}/${steps.length}) › ${steps[fragIdx + 1]}`;
    } else {
      const nextInterlude = this.interludes.find((v) => v.afterSlideId === slide.slideId);
      if (nextInterlude) {
        this.els.nextPreview.textContent = `Next Video › ${nextInterlude.title}`;
      } else if (idx + 1 < total) {
        const nxt = this.slides[idx + 1];
        this.els.nextPreview.textContent = `Next Slide › ${nxt.slideId}: ${nxt.headline}`;
      } else {
        this.els.nextPreview.textContent = 'Final Slide';
      }
    }

    if (this.els.btnVidPlay && this.els.btnVidMute) {
      if (this.activeVideo) {
        this.els.btnVidPlay.classList.remove('hidden');
        this.els.btnVidMute.classList.remove('hidden');
        this.els.btnVidPlay.textContent = this.activeVideo.playing ? 'Pause' : 'Play';
      } else {
        this.els.btnVidPlay.classList.add('hidden');
        this.els.btnVidMute.classList.add('hidden');
      }
    }

    // Speaker cue
    if (slide.mobileNotes) {
      this.els.cueBody.textContent = slide.mobileNotes;
      this.els.cueWrap.classList.remove('hidden');
    } else {
      this.els.cueWrap.classList.add('hidden');
    }

    // Quiz quick reveal button when on quiz slide
    if (slide.quizTrigger && this.quizzes[slide.quizTrigger]) {
      const q = this.quizzes[slide.quizTrigger];
      this.els.btnQuiz.classList.remove('hidden');
      this.els.btnQuiz.textContent = q.revealed ? `Hide ${q.id}` : `Reveal ${q.id}`;
    } else {
      this.els.btnQuiz.classList.add('hidden');
    }

    if (window.renderMathInElement) {
      try {
        window.renderMathInElement(this.els.title, {
          delimiters: [{ left: '$', right: '$', display: false }],
          throwOnError: false,
        });
      } catch {}
    }
  }

  openJump() {
    if (!this.slides.length) return;
    const cur = this.state.slideIndex || 0;
    this.els.jumpList.innerHTML = this.slides
      .map(
        (s) => `
          <button type="button" class="drawer-item ${s.index === cur ? 'current' : ''}" data-idx="${s.index}">
            <span><span class="drawer-num">${String(s.index + 1).padStart(2, '0')}</span>${this.escapeHtml(s.headline || s.slideId)}</span>
            <span class="drawer-num">${this.escapeHtml(s.speakerShort)}</span>
          </button>
        `
      )
      .join('');
    this.els.jumpList.querySelectorAll('.drawer-item').forEach((btn) => {
      btn.addEventListener('click', () => {
        const idx = parseInt(btn.dataset.idx, 10);
        this.closeJump();
        this.sendCmd('goto', null, idx);
      });
    });
    this.els.drawer.classList.remove('hidden');
    this.els.drawer.setAttribute('aria-hidden', 'false');
  }

  closeJump() {
    this.els.drawer.classList.add('hidden');
    this.els.drawer.setAttribute('aria-hidden', 'true');
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.srsRemote = new PresenterRemote();
});
