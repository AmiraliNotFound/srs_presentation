/**
 * ============================================================================
 * SRS COMPANION CLIENT — 3BLUE1BROWN PURE-BLACK SYNC & TRACKING
 * ============================================================================
 */

class CompanionClient {
  constructor() {
    this.slides = [];
    this.quizzes = {};
    this.liveState = { slideIndex: 0, fragmentIndex: -1, totalFragments: 0, activeQuizOverride: null };
    this.activeVideo = null;
    this.viewIndex = 0;
    this.followLive = true;
    this.socket = null;
    this.pollTimer = null;
    this.pingTimer = null;

    this.me = null;
    this.authToken = this.loadStoredToken();
    this.localVotes = {};
    this.lastTrackedSlide = null;
    this.loginMode = 'student';
    this.guestRole = 'professor';

    this.els = {
      loginGate: document.getElementById('login-gate'),
      loginForm: document.getElementById('login-form'),
      tabStudent: document.getElementById('tab-student'),
      tabGuest: document.getElementById('tab-guest'),
      studentIdGroup: document.getElementById('student-id-group'),
      guestRoleGroup: document.getElementById('guest-role-group'),
      roleOpts: Array.from(document.querySelectorAll('.role-opt')),
      inputId: document.getElementById('input-student-id'),
      inputName: document.getElementById('input-full-name'),
      loginError: document.getElementById('login-error'),
      btnLogin: document.getElementById('btn-login'),

      shell: document.getElementById('companion-shell'),
      main: document.getElementById('companion-main'),
      dot: document.getElementById('sync-dot'),
      counter: document.getElementById('slide-counter'),
      btnToc: document.getElementById('btn-toc'),
      studentLabel: document.getElementById('student-label'),
      btnLogout: document.getElementById('btn-logout'),

      speaker: document.getElementById('speaker-name'),
      slideTag: document.getElementById('slide-tag'),
      metaLine: document.querySelector('#companion-main > .meta-line'),
      summary: document.getElementById('slide-summary'),
      stepProgress: document.getElementById('step-progress'),
      stepCue: document.getElementById('step-cue'),
      equations: document.getElementById('equations-block'),
      mainHairline: document.querySelector('#companion-main > .hairline'),
      takeawaysList: document.getElementById('takeaways-list'),
      deepDiveWrap: document.getElementById('deep-dive-wrap'),
      deepDiveBody: document.getElementById('deep-dive-body'),

      closingStage: document.getElementById('closing-stage'),

      quizBlock: document.getElementById('quiz-block'),
      quizKicker: document.getElementById('quiz-kicker'),
      quizStatusPill: document.getElementById('quiz-status-pill'),
      quizQuestion: document.getElementById('quiz-question'),
      quizOptions: document.getElementById('quiz-options'),
      quizExplanation: document.getElementById('quiz-explanation'),
      quizMeta: document.getElementById('quiz-meta'),

      linksBlock: document.getElementById('links-block'),
      linksList: document.getElementById('links-list'),

      liveVideoBanner: document.getElementById('live-video-banner'),
      liveVideoStatus: document.getElementById('live-video-status'),
      liveVideoTitle: document.getElementById('live-video-title'),
      liveVideoSub: document.getElementById('live-video-sub'),
      liveVideoLink: document.getElementById('live-video-link'),

      btnPrev: document.getElementById('btn-prev'),
      btnNext: document.getElementById('btn-next'),
      btnLive: document.getElementById('btn-live'),
      liveLabel: document.getElementById('live-label'),

      drawer: document.getElementById('slide-drawer'),
      drawerList: document.getElementById('drawer-list'),
      btnCloseDrawer: document.getElementById('btn-close-drawer'),
    };

    this.init();
  }

  loadStoredToken() {
    try {
      return localStorage.getItem('srs_audience_token') || '';
    } catch {
      return '';
    }
  }

  saveStoredToken(tok) {
    this.authToken = tok || '';
    try {
      if (tok) localStorage.setItem('srs_audience_token', tok);
      else localStorage.removeItem('srs_audience_token');
    } catch {}
  }

  authHeaders() {
    const h = { 'Content-Type': 'application/json' };
    if (this.authToken) h['X-Audience-Token'] = this.authToken;
    return h;
  }

  async init() {
    this.bindControls();
    await this.fetchSlides();
    await this.fetchState();

    if (this.me) {
      this.enterCompanion();
    } else {
      this.showLoginGate();
    }
    this.startFallbackPoller();
  }

  bindControls() {
    this.els.loginForm.addEventListener('submit', (e) => {
      e.preventDefault();
      this.handleLogin();
    });

    const setMode = (mode) => {
      this.loginMode = mode;
      this.els.tabStudent.classList.toggle('active', mode === 'student');
      this.els.tabGuest.classList.toggle('active', mode === 'guest');
      this.els.studentIdGroup.classList.toggle('hidden', mode !== 'student');
      this.els.guestRoleGroup.classList.toggle('hidden', mode !== 'guest');
      this.els.inputName.placeholder = mode === 'guest' ? 'Dr. Yousefi Koma' : 'Ali Rezaei';
      this.els.loginError.classList.add('hidden');
    };

    this.els.tabStudent.addEventListener('click', () => setMode('student'));
    this.els.tabGuest.addEventListener('click', () => setMode('guest'));

    this.els.roleOpts.forEach((btn) => {
      btn.addEventListener('click', () => {
        this.guestRole = btn.dataset.role || 'guest';
        this.els.roleOpts.forEach((b) => b.classList.toggle('active', b === btn));
      });
    });

    this.els.btnLogout.addEventListener('click', () => this.handleLogout());

    this.els.btnPrev.addEventListener('click', () => {
      if (this.viewIndex > 0) {
        this.followLive = false;
        this.viewIndex -= 1;
        this.render();
        this.reportSlideView();
      }
    });

    this.els.btnNext.addEventListener('click', () => {
      if (this.viewIndex < this.slides.length - 1) {
        this.followLive = false;
        this.viewIndex += 1;
        this.render();
        this.reportSlideView();
      }
    });

    this.els.btnLive.addEventListener('click', () => {
      this.followLive = true;
      this.viewIndex = this.liveState.slideIndex || 0;
      this.render();
      this.reportSlideView();
    });

    this.els.btnToc.addEventListener('click', () => this.openDrawer());
    this.els.btnCloseDrawer.addEventListener('click', () => this.closeDrawer());
    this.els.drawer.addEventListener('click', (e) => {
      if (e.target === this.els.drawer) this.closeDrawer();
    });

    if (this.els.closingStage) {
      this.els.closingStage.querySelectorAll('.closing-track-link').forEach((a) => {
        a.addEventListener('click', () => {
          this.reportLinkClick(a.dataset.label || a.textContent.trim(), a.getAttribute('href') || '');
        });
      });
    }

    if (this.els.liveVideoLink) {
      this.els.liveVideoLink.addEventListener('click', () => {
        if (!this.activeVideo) return;
        this.reportLinkClick(`YouTube: ${this.activeVideo.title}`, this.activeVideo.youtubeUrl || '');
      });
    }
  }

  showLoginGate(msg = '') {
    this.me = null;
    this.els.shell.classList.add('hidden');
    this.els.loginGate.classList.remove('hidden');
    if (msg) {
      this.els.loginError.textContent = msg;
      this.els.loginError.classList.remove('hidden');
    } else {
      this.els.loginError.classList.add('hidden');
    }
    if (this.socket) {
      try { this.socket.close(); } catch {}
      this.socket = null;
    }
  }

  enterCompanion() {
    this.els.loginGate.classList.add('hidden');
    this.els.shell.classList.remove('hidden');
    const roleTag = this.me.role && this.me.role !== 'student'
      ? `${this.me.role.toUpperCase()} · `
      : '';
    const displayId = this.me.role && this.me.role !== 'student' ? 'Guest' : this.me.studentId;
    this.els.studentLabel.textContent = `${roleTag}${this.me.fullName} · ${displayId}`;
    this.connectWebSocket();
    this.render();
    this.reportSlideView();
  }

  normalizeDigits(str) {
    const map = { '۰':'0','۱':'1','۲':'2','۳':'3','۴':'4','۵':'5','۶':'6','۷':'7','۸':'8','۹':'9','٠':'0','١':'1','٢':'2','٣':'3','٤':'4','٥':'5','٦':'6','٧':'7','٨':'8','٩':'9' };
    return String(str || '').replace(/[۰-۹٠-٩]/g, (c) => map[c] || c).replace(/\s+/g, '');
  }

  async handleLogin() {
    const rawId = this.normalizeDigits(this.els.inputId.value);
    const rawName = (this.els.inputName.value || '').trim().replace(/\s+/g, ' ');

    if (this.loginMode === 'student' && !/^\d{6,12}$/.test(rawId)) {
      this.els.loginError.textContent = 'Enter your valid Student ID (or switch to Prof / TA Guest).';
      this.els.loginError.classList.remove('hidden');
      this.els.inputId.focus();
      return;
    }
    if (rawName.length < 2) {
      this.els.loginError.textContent = 'Enter your full name.';
      this.els.loginError.classList.remove('hidden');
      this.els.inputName.focus();
      return;
    }

    this.els.loginError.classList.add('hidden');
    this.els.btnLogin.disabled = true;
    this.els.btnLogin.textContent = 'Signing in…';

    try {
      const res = await fetch('/api/audience/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mode: this.loginMode,
          studentId: rawId,
          fullName: rawName,
          guestRole: this.guestRole,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        this.els.loginError.textContent = data.detail || 'Sign-in failed.';
        this.els.loginError.classList.remove('hidden');
        return;
      }

      this.me = data.me;
      this.localVotes = (data.me && data.me.votes) || {};
      this.saveStoredToken(data.token || '');
      if (data.state) this.liveState = data.state;
      this.activeVideo = data.activeVideo || null;
      if (data.quizzes) this.quizzes = data.quizzes;
      if (this.followLive) this.viewIndex = this.liveState.slideIndex || 0;
      this.enterCompanion();
    } catch {
      this.els.loginError.textContent = 'Network error. Please try again.';
      this.els.loginError.classList.remove('hidden');
    } finally {
      this.els.btnLogin.disabled = false;
      this.els.btnLogin.textContent = 'Enter Presentation ›';
    }
  }

  async handleLogout() {
    try {
      await fetch('/api/audience/logout', { method: 'POST', headers: this.authHeaders() });
    } catch {}
    this.saveStoredToken('');
    this.localVotes = {};
    this.lastTrackedSlide = null;
    this.showLoginGate();
  }

  async fetchSlides() {
    try {
      const res = await fetch('/api/slides');
      if (!res.ok) return;
      const data = await res.json();
      this.slides = data.slides || [];
    } catch (err) {
      console.warn('[Companion] Failed to fetch slides:', err);
    }
  }

  async fetchState() {
    try {
      const res = await fetch('/api/state', {
        cache: 'no-store',
        headers: this.authToken ? { 'X-Audience-Token': this.authToken } : {},
      });
      if (!res.ok) return;
      const payload = await res.json();
      if (payload.me) {
        this.me = payload.me;
        this.localVotes = payload.me.votes || {};
      } else if (this.me) {
        this.saveStoredToken('');
        this.showLoginGate('Your session was reset by the presenter. Please sign in again.');
        return;
      }
      this.applySyncPayload(payload);
    } catch {
      this.setStatus('offline');
    }
  }

  connectWebSocket() {
    if (!this.me) return;
    if (this.socket && (this.socket.readyState === WebSocket.OPEN || this.socket.readyState === WebSocket.CONNECTING)) {
      return;
    }

    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const tokParam = this.authToken ? `&token=${encodeURIComponent(this.authToken)}` : '';
    const wsUrl = `${proto}//${window.location.host}/ws?role=audience${tokParam}`;

    try {
      const ws = new WebSocket(wsUrl);
      this.socket = ws;

      ws.addEventListener('open', () => {
        this.setStatus('live');
        this.reportSlideView();
        clearInterval(this.pingTimer);
        this.pingTimer = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'PING' }));
          }
        }, 20000);
      });

      ws.addEventListener('message', (event) => {
        try {
          const msg = JSON.parse(event.data);
          if (msg.type === 'STATE_SYNC') {
            this.applySyncPayload(msg);
          } else if (msg.type === 'SESSION_REVOKED') {
            this.saveStoredToken('');
            this.showLoginGate('Your session was signed out by the presentation manager.');
          }
        } catch {}
      });

      ws.addEventListener('close', (evt) => {
        clearInterval(this.pingTimer);
        this.socket = null;
        if (evt.code === 4001) return;
        this.setStatus('connecting');
        if (this.me) {
          setTimeout(() => this.connectWebSocket(), 2500);
        }
      });

      ws.addEventListener('error', () => {
        this.setStatus('connecting');
      });
    } catch {
      this.setStatus('offline');
    }
  }

  startFallbackPoller() {
    this.pollTimer = setInterval(() => {
      if (!this.me) return;
      const wsOpen = this.socket && this.socket.readyState === WebSocket.OPEN;
      if (!wsOpen) {
        this.fetchState();
      }
    }, 3500);
  }

  setStatus(mode) {
    this.els.dot.classList.remove('live', 'connecting', 'offline');
    this.els.dot.classList.add(mode);
  }

  applySyncPayload(payload) {
    if (!payload || !payload.state) return;
    const prevSlide = this.liveState.slideIndex;
    const prevFrag = this.liveState.fragmentIndex;
    const prevVidId = this.activeVideo ? this.activeVideo.id : null;
    const prevVidPlaying = this.activeVideo ? Boolean(this.activeVideo.playing) : false;

    this.liveState = payload.state;
    this.activeVideo = payload.activeVideo || null;
    if (payload.quizzes) {
      this.quizzes = payload.quizzes;
    }

    if (this.followLive) {
      this.viewIndex = this.liveState.slideIndex || 0;
    }

    const nextVidId = this.activeVideo ? this.activeVideo.id : null;
    const nextVidPlaying = this.activeVideo ? Boolean(this.activeVideo.playing) : false;
    const slideChanged = prevSlide !== this.liveState.slideIndex || prevFrag !== this.liveState.fragmentIndex;
    const videoChanged = prevVidId !== nextVidId || prevVidPlaying !== nextVidPlaying;
    if (this.me) {
      this.render((slideChanged && this.followLive) || videoChanged);
      if (slideChanged && this.followLive) {
        this.reportSlideView();
      }
    }
  }

  reportSlideView() {
    if (!this.me || !this.slides.length) return;
    const idx = Math.max(0, Math.min(this.viewIndex, this.slides.length - 1));
    const key = `${idx}:${this.followLive ? 1 : 0}`;
    if (this.lastTrackedSlide === key) return;
    this.lastTrackedSlide = key;

    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(
        JSON.stringify({
          type: 'SLIDE_VIEW',
          slideIndex: idx,
          followLive: this.followLive,
        })
      );
    } else {
      fetch('/api/audience/track', {
        method: 'POST',
        headers: this.authHeaders(),
        body: JSON.stringify({
          eventType: 'SLIDE_VIEW',
          slideIndex: idx,
          slideId: this.slides[idx]?.slideId,
          followLive: this.followLive,
        }),
      }).catch(() => {});
    }
  }

  reportLinkClick(label, url) {
    if (!this.me) return;
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({ type: 'LINK_CLICK', label, url }));
    } else {
      fetch('/api/audience/track', {
        method: 'POST',
        headers: this.authHeaders(),
        body: JSON.stringify({ eventType: 'LINK_CLICK', label, url }),
      }).catch(() => {});
    }
  }

  escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  renderKaTeX(target) {
    if (!window.renderMathInElement || !target) return;
    try {
      window.renderMathInElement(target, {
        delimiters: [
          { left: '$$', right: '$$', display: true },
          { left: '$', right: '$', display: false },
        ],
        throwOnError: false,
      });
    } catch {}
  }

  render(animate = false) {
    if (!this.slides.length || !this.me) return;

    const total = this.slides.length;
    const idx = Math.max(0, Math.min(this.viewIndex, total - 1));
    const slide = this.slides[idx];

    if (animate) {
      this.els.main.classList.add('fade-swap');
      setTimeout(() => this.els.main.classList.remove('fade-swap'), 140);
    }

    this.els.counter.textContent = `${String(idx + 1).padStart(2, '0')} / ${String(total).padStart(2, '0')}`;

    const isClosing = Boolean(slide.isClosing || slide.slideId === 'SLIDE-21');
    if (this.els.shell) this.els.shell.classList.toggle('is-closing', isClosing);

    if (isClosing && this.els.closingStage) {
      if (this.els.metaLine) this.els.metaLine.classList.add('hidden');
      this.els.summary.classList.add('hidden');
      this.els.stepProgress.classList.add('hidden');
      this.els.stepCue.classList.add('hidden');
      this.els.equations.classList.add('hidden');
      if (this.els.mainHairline) this.els.mainHairline.classList.add('hidden');
      this.els.takeawaysList.classList.add('hidden');
      this.els.deepDiveWrap.classList.add('hidden');
      this.els.linksBlock.classList.add('hidden');

      this.els.closingStage.classList.remove('hidden');
      this.renderKaTeX(this.els.closingStage);
    } else {
      if (this.els.closingStage) this.els.closingStage.classList.add('hidden');
      if (this.els.metaLine) this.els.metaLine.classList.remove('hidden');
      this.els.summary.classList.remove('hidden');
      if (this.els.mainHairline) this.els.mainHairline.classList.remove('hidden');

      this.els.speaker.textContent = slide.speakerShort || 'A. Navidi';
      this.els.speaker.className = 'speaker-name ' + (
        slide.speaker === 'person2' ? 'p2' : slide.speaker === 'person3' ? 'p3' : 'p1'
      );
      this.els.slideTag.textContent = slide.slideId || `SLIDE-${idx + 1}`;

      this.els.summary.innerHTML = this.escapeHtml(slide.headline || slide.mobileSummary || slide.manimScene || '');
      this.renderKaTeX(this.els.summary);

      // Razor-thin step progress + active step label
      const steps = slide.steps || [];
      const isLiveSlide = idx === this.liveState.slideIndex;
      const fragIdx = this.liveState.fragmentIndex;
      if (steps.length > 0 && isLiveSlide) {
        this.els.stepProgress.innerHTML = steps
          .map((_, sIdx) => {
            let cls = 'step-seg';
            if (sIdx < fragIdx) cls += ' done';
            else if (sIdx === fragIdx) cls += ' active';
            return `<span class="${cls}"></span>`;
          })
          .join('');
        this.els.stepProgress.classList.remove('hidden');

        if (fragIdx >= 0 && steps[fragIdx]) {
          this.els.stepCue.textContent = `Step ${fragIdx + 1}/${steps.length} · ${steps[fragIdx]}`;
          this.els.stepCue.classList.remove('hidden');
        } else {
          this.els.stepCue.classList.add('hidden');
        }
      } else {
        this.els.stepProgress.classList.add('hidden');
        this.els.stepCue.classList.add('hidden');
      }

      // Floating Equations
      const eqs = slide.equations || [];
      if (eqs.length > 0) {
        this.els.equations.innerHTML = eqs
          .map((tex) => `<div class="equation-line">$$${tex}$$</div>`)
          .join('');
        this.els.equations.classList.remove('hidden');
        this.renderKaTeX(this.els.equations);
      } else {
        this.els.equations.innerHTML = '';
        this.els.equations.classList.add('hidden');
      }

      // Concise Takeaways
      const takeaways = slide.takeaways || [];
      if (takeaways.length > 0) {
        this.els.takeawaysList.innerHTML = takeaways
          .map((item) => `<li>${this.escapeHtml(item)}</li>`)
          .join('');
        this.els.takeawaysList.classList.remove('hidden');
        this.renderKaTeX(this.els.takeawaysList);
      } else {
        this.els.takeawaysList.innerHTML = '';
        this.els.takeawaysList.classList.add('hidden');
      }

      // Deep Dive
      if (slide.deepDive) {
        this.els.deepDiveBody.innerHTML = this.escapeHtml(slide.deepDive);
        this.els.deepDiveWrap.classList.remove('hidden');
        this.renderKaTeX(this.els.deepDiveBody);
      } else {
        this.els.deepDiveWrap.classList.add('hidden');
        this.els.deepDiveWrap.open = false;
      }

      // Inline Hairline Links
      const links = slide.links || [];
      if (links.length > 0) {
        this.els.linksList.innerHTML = links
          .map((lnk) => {
            const kind = lnk.kind || 'external';
            const isLocal = lnk.url.startsWith('/');
            const targetAttr = isLocal ? 'target="_blank" rel="noopener"' : 'target="_blank" rel="noopener noreferrer"';
            return `
              <a class="resource-link ${this.escapeHtml(kind)}"
                 href="${this.escapeHtml(lnk.url)}"
                 data-label="${this.escapeHtml(lnk.label)}"
                 ${targetAttr}>${this.escapeHtml(lnk.label)} &nearr;</a>
            `;
          })
          .join('');
        this.els.linksList.querySelectorAll('.resource-link').forEach((a) => {
          a.addEventListener('click', () => {
            this.reportLinkClick(a.dataset.label || a.textContent.trim(), a.getAttribute('href') || '');
          });
        });
        this.els.linksBlock.classList.remove('hidden');
      } else {
        this.els.linksList.innerHTML = '';
        this.els.linksBlock.classList.add('hidden');
      }
    }

    this.renderLiveVideo();

    // Quiz (only shown if pushed live or attached to slide)
    const activeQuizId = this.liveState.activeQuizOverride || slide.quizTrigger;
    this.renderQuiz(activeQuizId, Boolean(this.liveState.activeQuizOverride && this.liveState.activeQuizOverride !== slide.quizTrigger));

    // Footer
    this.els.btnPrev.disabled = idx <= 0;
    this.els.btnNext.disabled = idx >= total - 1;
    this.els.btnLive.classList.toggle('active', this.followLive);
    this.els.liveLabel.textContent = this.followLive
      ? 'Following Live'
      : `Return to Live (${String((this.liveState.slideIndex || 0) + 1).padStart(2, '0')})`;
  }

  renderLiveVideo() {
    const banner = this.els.liveVideoBanner;
    if (!banner) return;
    const vid = this.activeVideo;
    if (!vid || !vid.youtubeUrl) {
      banner.classList.add('hidden');
      banner.classList.remove('is-paused');
      if (this.els.liveVideoLink) this.els.liveVideoLink.setAttribute('href', '#');
      return;
    }

    banner.classList.remove('hidden');
    banner.classList.toggle('is-paused', !vid.playing);
    if (this.els.liveVideoStatus) {
      this.els.liveVideoStatus.textContent = vid.playing ? 'PLAYING ON SCREEN' : 'VIDEO ON SCREEN';
    }
    if (this.els.liveVideoTitle) {
      this.els.liveVideoTitle.textContent = vid.title || 'Live Video';
    }
    if (this.els.liveVideoSub) {
      this.els.liveVideoSub.textContent = vid.subtitle || 'Open the YouTube video currently playing on stage.';
    }
    if (this.els.liveVideoLink) {
      this.els.liveVideoLink.setAttribute('href', vid.youtubeUrl);
    }
  }

  renderQuiz(quizId, isPushed = false) {
    if (!quizId || !this.quizzes[quizId]) {
      this.els.quizBlock.classList.add('hidden');
      return;
    }

    const quiz = this.quizzes[quizId];
    const myChoice = this.localVotes[quizId] || null;
    const totalVotes = quiz.total || 0;
    const revealed = Boolean(quiz.revealed);
    const showResults = Boolean(myChoice) || revealed;

    this.els.quizBlock.classList.remove('hidden');
    this.els.quizKicker.textContent = `${isPushed ? 'LIVE · ' : ''}${quiz.id} · ${quiz.title.toUpperCase()}`;
    this.els.quizStatusPill.textContent = revealed ? 'REVEALED' : 'OPEN';
    this.els.quizStatusPill.classList.toggle('revealed', revealed);
    this.els.quizQuestion.innerHTML = this.escapeHtml(quiz.question);

    this.els.quizOptions.innerHTML = quiz.options
      .map((opt) => {
        const count = (quiz.counts && quiz.counts[opt.id]) || 0;
        const pct = totalVotes > 0 ? Math.round((count / totalVotes) * 100) : 0;
        const isSelected = myChoice === opt.id;
        const isCorrect = revealed && quiz.correct === opt.id;
        const isWrong = revealed && isSelected && quiz.correct !== opt.id;

        return `
          <button type="button"
                  class="quiz-opt ${isSelected ? 'selected' : ''} ${isCorrect ? 'correct' : ''} ${isWrong ? 'wrong' : ''}"
                  data-opt="${opt.id}"
                  ${revealed ? 'disabled' : ''}>
            <span class="quiz-opt-fill" style="width: ${showResults ? pct : 0}%"></span>
            <span class="quiz-opt-text"><span class="quiz-opt-key">${opt.id}</span>${this.escapeHtml(opt.label)}</span>
            <span class="quiz-opt-pct">${showResults ? `${pct}%` : ''}</span>
          </button>
        `;
      })
      .join('');

    if (!revealed) {
      this.els.quizOptions.querySelectorAll('.quiz-opt').forEach((btn) => {
        btn.addEventListener('click', () => this.submitVote(quizId, btn.dataset.opt));
      });
    }

    if (revealed && quiz.explanation) {
      this.els.quizExplanation.innerHTML = this.escapeHtml(quiz.explanation);
      this.els.quizExplanation.classList.remove('hidden');
    } else {
      this.els.quizExplanation.classList.add('hidden');
    }

    if (revealed) {
      this.els.quizMeta.textContent = `Answer revealed (${totalVotes} response${totalVotes === 1 ? '' : 's'}) · Locked`;
    } else if (myChoice) {
      this.els.quizMeta.textContent = `Recorded ${myChoice} (${totalVotes} total) · Tap to change before reveal`;
    } else {
      this.els.quizMeta.textContent = `Tracked to ${this.me.studentId} · Tap an option`;
    }

    this.renderKaTeX(this.els.quizBlock);
  }

  async submitVote(quizId, optionId) {
    try {
      const res = await fetch(`/api/quiz/${encodeURIComponent(quizId)}/vote`, {
        method: 'POST',
        headers: this.authHeaders(),
        body: JSON.stringify({ option: optionId }),
      });
      if (res.status === 401) {
        this.saveStoredToken('');
        this.showLoginGate('Please sign in again before voting.');
        return;
      }
      const data = await res.json();
      if (!res.ok) {
        this.els.quizMeta.textContent = data.detail || 'Could not record vote.';
        return;
      }
      if (data.myVotes) this.localVotes = data.myVotes;
      else this.localVotes[quizId] = optionId;
      if (data.quizzes) this.quizzes = data.quizzes;
      this.renderQuiz(quizId, Boolean(this.liveState.activeQuizOverride));
    } catch (err) {
      console.warn('[Companion] Vote error:', err);
    }
  }

  openDrawer() {
    if (!this.slides.length) return;
    const groups = [
      { title: 'PART I — A. NAVIDI', slides: this.slides.filter((s) => s.speaker === 'person1') },
      { title: 'PART II — S. ASADI', slides: this.slides.filter((s) => s.speaker === 'person2') },
      { title: 'PART III — S. SHARIFI', slides: this.slides.filter((s) => s.speaker === 'person3') },
    ];

    this.els.drawerList.innerHTML = groups
      .map((g) => {
        const itemsHtml = g.slides
          .map((s) => {
            const isCurrent = s.index === this.viewIndex;
            const isLive = s.index === this.liveState.slideIndex;
            return `
              <button type="button" class="drawer-item ${isCurrent ? 'current' : ''}" data-idx="${s.index}">
                <span class="drawer-item-main">
                  <span class="drawer-item-num">${String(s.index + 1).padStart(2, '0')}</span>
                  <span class="drawer-item-title">${this.escapeHtml(s.headline || s.slideId)}</span>
                </span>
                <span class="drawer-badges">
                  ${isLive ? '<span class="mini-tag">LIVE</span>' : ''}
                  ${s.quizTrigger ? '<span class="mini-tag quiz">QUIZ</span>' : ''}
                </span>
              </button>
            `;
          })
          .join('');
        return `<div><div class="drawer-group-title">${g.title}</div><div class="drawer-items">${itemsHtml}</div></div>`;
      })
      .join('');

    this.els.drawerList.querySelectorAll('.drawer-item').forEach((btn) => {
      btn.addEventListener('click', () => {
        const idx = parseInt(btn.dataset.idx, 10);
        this.followLive = idx === this.liveState.slideIndex;
        this.viewIndex = idx;
        this.closeDrawer();
        this.render();
        this.reportSlideView();
      });
    });

    this.els.drawer.classList.remove('hidden');
    this.els.drawer.setAttribute('aria-hidden', 'false');
    this.renderKaTeX(this.els.drawerList);
  }

  closeDrawer() {
    this.els.drawer.classList.add('hidden');
    this.els.drawer.setAttribute('aria-hidden', 'true');
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.srsCompanion = new CompanionClient();
});
