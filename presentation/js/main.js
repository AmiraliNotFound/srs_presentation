/**
 * ============================================================================
 * SHOCK RESPONSE SPECTRUM (SRS) — 3BLUE1BROWN FULLSCREEN CONTROLLER ENGINE
 * Department of Mechanical Engineering — University of Tehran
 * ============================================================================
 * Features:
 *  - Zero Website Chrome: 100% full-bleed 16:9 Manim canvas
 *  - Slide State Machine & Fragment Stepper (Bidirectional)
 *  - Hidden Rehearsal Presenter HUD (Toggled via 'H' key)
 *  - Mouse Cursor Auto-Hide (2s inactivity timeout)
 *  - Pure Keyboard Navigation (Arrows, Space, Home/End, F, H) & Mouse Click
 *  - Smooth Manim Video Preload & Graceful Watermark Fallback
 *  - Phase 4 Mobile Companion Hook & WebSocket Event Telemetry
 *  - Mathematical KaTeX Auto-Rendering
 */

const INTERLUDE_VIDEOS = [
  {
    id: 'VID-01',
    afterSlideId: 'SLIDE-03C', // After slide 5/26
    speaker: 'person1',
    title: 'Static vs. Dynamic Load',
    src: 'assets/additional/clip_01_static_vs_dynamic.mp4',
    mutedByDefault: true,
  },
  {
    id: 'VID-02',
    afterSlideId: 'SLIDE-11', // After slide 14/26
    speaker: 'person2',
    title: 'Zero Residual Vibration',
    src: 'assets/additional/clip_02_zero_residual.mp4',
    mutedByDefault: false,
  },
  {
    id: 'VID-03',
    afterSlideId: 'SLIDE-13', // After slide 16/26
    speaker: 'person2',
    title: 'SRS Construction',
    src: 'assets/additional/clip_03_srs_construction.mp4',
    mutedByDefault: true,
  },
];

class PresentationController {
  constructor() {
    // Stage & Slide DOM Elements
    this.stage = document.getElementById('stage');
    this.slides = Array.from(document.querySelectorAll('.slide'));
    this.totalSlides = this.slides.length;
    this.currentSlideIndex = 0;
    this.currentFragmentIndex = -1;

    // Interlude Video Player Elements
    this.interludeStage = document.getElementById('interlude-stage');
    this.interludeVideo = document.getElementById('interlude-video');
    this.interludeControls = document.getElementById('interlude-controls');
    this.vidBtnPrev = document.getElementById('vid-btn-prev');
    this.vidBtnPlay = document.getElementById('vid-btn-play');
    this.vidIconPlay = document.getElementById('vid-icon-play');
    this.vidIconPause = document.getElementById('vid-icon-pause');
    this.vidProgress = document.getElementById('vid-progress');
    this.vidProgressFill = document.getElementById('vid-progress-fill');
    this.vidTime = document.getElementById('vid-time');
    this.vidBtnMute = document.getElementById('vid-btn-mute');
    this.vidIconVolOn = document.getElementById('vid-icon-vol-on');
    this.vidIconVolOff = document.getElementById('vid-icon-vol-off');
    this.vidBtnNext = document.getElementById('vid-btn-next');
    this.interludeBadge = document.getElementById('interlude-badge');

    this.activeInterlude = null;
    this.interludesBySlideIndex = new Map();
    INTERLUDE_VIDEOS.forEach((v) => {
      const idx = this.slides.findIndex((s) => s.dataset.slideId === v.afterSlideId);
      if (idx >= 0) {
        this.interludesBySlideIndex.set(idx, { ...v, afterSlideIndex: idx });
      }
    });

    // Rehearsal Presenter HUD Elements
    this.hud = document.getElementById('presenter-hud');
    this.hudSlideNum = document.getElementById('hud-slide-num');
    this.hudTotalSlides = document.getElementById('hud-total-slides');
    this.hudSpeaker = document.getElementById('hud-speaker');
    this.hudElapsed = document.getElementById('hud-elapsed');
    this.hudSlideTimer = document.getElementById('hud-slide-timer');
    this.hudBudget = document.getElementById('hud-budget');
    this.hudScene = document.getElementById('hud-scene');

    // Minimal Floating Deck Status HUD (65" TV Minimalist Indicator)
    this.deckLogos = document.getElementById('deck-logos');
    this.deckStatus = document.getElementById('deck-status');
    this.speakerBadge = document.getElementById('speaker-badge');
    this.slideCounter = document.getElementById('slide-counter');
    this.slideNumInput = document.getElementById('slide-num-input');
    this.slideTotal = document.getElementById('slide-total');

    // Timer & Telemetry State
    this.slideSecondsRemaining = 90;
    this.slideTimeBudget = 90;
    this.timerInterval = null;
    this.isTimerPaused = false;
    this.presentationElapsedSeconds = 0;
    this.presentationInterval = null;

    // Cursor Inactivity Timer
    this.cursorTimer = null;

    // Video Cache
    this.videoPreloadCache = new Map();

    // Initialize Engine
    this.init();
  }

  /**
   * Initializes all stage subsystems.
   */
  init() {
    console.log(`[SRS Engine] 3Blue1Brown Fullscreen Stage initialized: ${this.totalSlides} slides loaded.`);
    if (this.hudTotalSlides) {
      this.hudTotalSlides.textContent = String(this.totalSlides).padStart(2, '0');
    }

    this.initVideos();
    this.initInterludePlayer();
    this.bindEvents();
    this.initCursorHiding();
    this.initKaTeX();
    this.startPresentationClock();
    this.initCompanionSocket();

    // Activate initial slide
    this.goToSlide(0, false);
  }

  /**
   * Set up video event listeners across all slides with frame-hold protection.
   */
  initVideos() {
    this.slides.forEach((slide) => {
      const videos = slide.querySelectorAll('video');
      videos.forEach((video) => {
        // Stash original source URL in data-src attribute for dynamic decoder pooling
        const source = video.querySelector('source');
        if (source && !source.dataset.src) {
          source.dataset.src = source.getAttribute('src');
        } else if (!video.dataset.src && video.getAttribute('src')) {
          video.dataset.src = video.getAttribute('src');
        }

        video.addEventListener('canplay', () => {
          video.classList.add('loaded', 'ready');
        });
        video.addEventListener('playing', () => {
          video.classList.add('playing', 'loaded', 'ready');
        });

        // Frame hold protection: pause just before ended state without forcing a redundant seek
        video.addEventListener('timeupdate', () => {
          if (video.duration && !isNaN(video.duration) && video.duration > 0) {
            if (video.currentTime >= video.duration - 0.06 && !video.paused) {
              video.pause();
            }
          }
        });

        video.addEventListener('ended', () => {
          if (video.duration && !isNaN(video.duration) && video.duration > 0) {
            video.currentTime = Math.max(0, video.duration - 0.08);
          }
          video.pause();
        });

        video.addEventListener('error', (err) => {
          console.warn(`[SRS Engine] Video error on ${slide.id}:`, err);
          video.classList.remove('playing');
        });
      });
    });
  }

  /**
   * Bind keyboard, mouse, and presentation controls.
   */
  bindEvents() {
    // Keyboard navigation
    window.addEventListener('keydown', (e) => this.handleKeyDown(e));

    // Mouse click to advance
    document.addEventListener('click', (e) => {
      if (this.activeInterlude) return;
      if (e.target.closest('button, a, input, textarea, select, #interlude-stage')) return;
      this.next();
    });

    // Inline slide-number jump input ("01 / 26" -> type number + Enter)
    if (this.slideNumInput) {
      if (this.stage && !this.stage.hasAttribute('tabindex')) {
        this.stage.tabIndex = -1;
      }

      const syncInputToCurrent = () => {
        this.slideNumInput.value = String(this.currentSlideIndex + 1).padStart(2, '0');
      };

      const releaseInputFocus = () => {
        try {
          const len = this.slideNumInput.value.length;
          this.slideNumInput.setSelectionRange(len, len);
        } catch (err) {}
        this.slideNumInput.blur();
        if (this.stage) this.stage.focus({ preventScroll: true });
      };

      this.slideNumInput.addEventListener('click', (e) => {
        e.stopPropagation();
        this.slideNumInput.select();
      });

      this.slideNumInput.addEventListener('focus', () => {
        this.slideNumInput.select();
      });

      this.slideNumInput.addEventListener('keydown', (e) => {
        e.stopPropagation();
        if (e.key === 'Enter') {
          e.preventDefault();
          const parsed = parseInt(this.slideNumInput.value.trim(), 10);
          if (!Number.isNaN(parsed) && parsed >= 1 && parsed <= this.totalSlides) {
            this.goToSlide(parsed - 1);
          } else {
            syncInputToCurrent();
          }
          releaseInputFocus();
        } else if (e.key === 'Escape') {
          e.preventDefault();
          syncInputToCurrent();
          releaseInputFocus();
        }
      });

      this.slideNumInput.addEventListener('blur', () => {
        syncInputToCurrent();
        try {
          window.getSelection()?.removeAllRanges();
        } catch (err) {}
      });
    }
  }

  /**
   * Auto-hide mouse cursor after 2 seconds of inactivity.
   */
  initCursorHiding() {
    const showCursor = () => {
      document.body.classList.remove('cursor-hidden');
      clearTimeout(this.cursorTimer);
      this.cursorTimer = setTimeout(() => {
        document.body.classList.add('cursor-hidden');
      }, 2000);
    };

    window.addEventListener('mousemove', showCursor);
    window.addEventListener('mousedown', showCursor);
    window.addEventListener('keydown', showCursor);
    showCursor();
  }

  /**
   * Safe KaTeX auto-rendering for any TeX expressions.
   */
  initKaTeX() {
    const renderMath = () => {
      if (window.renderMathInElement) {
        try {
          window.renderMathInElement(document.body, {
            delimiters: [
              { left: '$$', right: '$$', display: true },
              { left: '$', right: '$', display: false },
              { left: '\\[', right: '\\]', display: true },
              { left: '\\(', right: '\\)', display: false }
            ],
            throwOnError: false
          });
          console.log('[SRS Engine] KaTeX formulas rendered.');
        } catch (err) {
          console.warn('[SRS Engine] KaTeX render error:', err);
        }
      } else {
        setTimeout(renderMath, 300);
      }
    };
    renderMath();
  }

  /**
   * Minimal pure-black video interlude controls (presenter-only clips).
   */
  initInterludePlayer() {
    const video = this.interludeVideo;
    if (!this.interludeStage || !video) return;

    const fmtTime = (sec) => {
      if (!Number.isFinite(sec) || sec < 0) return '0:00';
      const total = Math.floor(sec);
      const m = Math.floor(total / 60);
      const s = total % 60;
      return `${m}:${String(s).padStart(2, '0')}`;
    };

    const syncControlsUI = () => {
      const dur = Number.isFinite(video.duration) && video.duration > 0 ? video.duration : 0;
      const cur = Number.isFinite(video.currentTime) ? video.currentTime : 0;
      const pct = dur > 0 ? Math.min(100, Math.max(0, (cur / dur) * 100)) : 0;

      if (this.vidProgressFill) this.vidProgressFill.style.width = `${pct.toFixed(2)}%`;
      if (this.vidProgress) this.vidProgress.setAttribute('aria-valuenow', String(Math.round(pct)));
      if (this.vidTime) this.vidTime.textContent = `${fmtTime(cur)} / ${fmtTime(dur)}`;

      const isPlaying = !video.paused && !video.ended;
      this.interludeStage.classList.toggle('is-playing', isPlaying);
      if (this.vidIconPlay && this.vidIconPause) {
        this.vidIconPlay.classList.toggle('is-hidden', isPlaying);
        this.vidIconPause.classList.toggle('is-hidden', !isPlaying);
      }

      const isMuted = Boolean(video.muted || video.volume === 0);
      if (this.vidIconVolOn && this.vidIconVolOff) {
        this.vidIconVolOn.classList.toggle('is-hidden', isMuted);
        this.vidIconVolOff.classList.toggle('is-hidden', !isMuted);
      }
      if (this.vidBtnMute && !isMuted) {
        this.vidBtnMute.classList.remove('is-muted-alert');
      }
    };

    this._syncInterludeUI = syncControlsUI;

    video.addEventListener('loadedmetadata', syncControlsUI);
    video.addEventListener('timeupdate', syncControlsUI);
    video.addEventListener('volumechange', syncControlsUI);
    video.addEventListener('play', () => {
      syncControlsUI();
      if (this.activeInterlude) this.sendVideoState();
    });
    video.addEventListener('pause', () => {
      syncControlsUI();
      if (this.activeInterlude) this.sendVideoState();
    });
    video.addEventListener('ended', () => {
      syncControlsUI();
      if (this.activeInterlude) this.sendVideoState();
    });

    this.interludeStage.addEventListener('click', (e) => {
      e.stopPropagation();
      if (e.target.closest('#interlude-controls')) return;
      this.toggleInterludePlay();
    });

    if (this.vidBtnPlay) {
      this.vidBtnPlay.addEventListener('click', (e) => {
        e.stopPropagation();
        this.toggleInterludePlay();
      });
    }
    if (this.vidBtnMute) {
      this.vidBtnMute.addEventListener('click', (e) => {
        e.stopPropagation();
        this.toggleInterludeMute();
      });
    }
    if (this.vidBtnPrev) {
      this.vidBtnPrev.addEventListener('click', (e) => {
        e.stopPropagation();
        this.prev();
      });
    }
    if (this.vidBtnNext) {
      this.vidBtnNext.addEventListener('click', (e) => {
        e.stopPropagation();
        this.next();
      });
    }

    if (this.vidProgress) {
      let dragging = false;
      const seekAtClientX = (clientX) => {
        const rect = this.vidProgress.getBoundingClientRect();
        if (!rect.width || !Number.isFinite(video.duration) || video.duration <= 0) return;
        const frac = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
        video.currentTime = frac * video.duration;
        syncControlsUI();
      };
      this.vidProgress.addEventListener('pointerdown', (e) => {
        e.stopPropagation();
        dragging = true;
        try { this.vidProgress.setPointerCapture(e.pointerId); } catch {}
        seekAtClientX(e.clientX);
      });
      this.vidProgress.addEventListener('pointermove', (e) => {
        if (!dragging) return;
        e.stopPropagation();
        seekAtClientX(e.clientX);
      });
      this.vidProgress.addEventListener('pointerup', (e) => {
        if (!dragging) return;
        e.stopPropagation();
        dragging = false;
        try { this.vidProgress.releasePointerCapture(e.pointerId); } catch {}
      });
    }
  }

  toggleInterludePlay() {
    const video = this.interludeVideo;
    if (!this.activeInterlude || !video) return;
    if (video.paused || video.ended) {
      if (video.ended) video.currentTime = 0;
      const p = video.play();
      if (p !== undefined) {
        p.catch(() => {
          video.muted = true;
          if (this.vidBtnMute) this.vidBtnMute.classList.add('is-muted-alert');
          video.play().catch(() => {});
        });
      }
    } else {
      video.pause();
    }
  }

  toggleInterludeMute() {
    const video = this.interludeVideo;
    if (!video) return;
    video.muted = !video.muted;
    if (this.vidBtnMute) this.vidBtnMute.classList.remove('is-muted-alert');
    if (this._syncInterludeUI) this._syncInterludeUI();
  }

  restartInterlude() {
    const video = this.interludeVideo;
    if (!this.activeInterlude || !video) return;
    video.currentTime = 0;
    video.play().catch(() => {});
  }

  /**
   * Handles keyboard navigation events.
   */
  handleKeyDown(e) {
    if (['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) return;

    if (this.activeInterlude) {
      if (e.code === 'KeyK' || e.code === 'KeyP' || e.code === 'Enter') {
        e.preventDefault();
        this.toggleInterludePlay();
        return;
      }
      if (e.code === 'KeyM') {
        e.preventDefault();
        this.toggleInterludeMute();
        return;
      }
      if (e.code === 'KeyR') {
        e.preventDefault();
        this.restartInterlude();
        return;
      }
    }

    switch (e.code) {
      case 'ArrowRight':
      case 'Space':
      case 'PageDown':
        e.preventDefault();
        this.next();
        break;

      case 'ArrowLeft':
      case 'PageUp':
        e.preventDefault();
        this.prev();
        break;

      case 'Home':
        e.preventDefault();
        this.goToSlide(0);
        break;

      case 'End':
        e.preventDefault();
        this.goToSlide(this.totalSlides - 1);
        break;

      case 'KeyF':
        e.preventDefault();
        this.toggleFullscreen();
        break;

      case 'KeyH':
        e.preventDefault();
        this.togglePresenterHud();
        break;
    }
  }

  /**
   * Toggles the secret rehearsal presenter HUD.
   */
  togglePresenterHud() {
    if (!this.hud) return;
    const isVisible = this.hud.classList.toggle('visible');
    this.hud.style.display = isVisible ? 'block' : 'none';
    this.hud.setAttribute('aria-hidden', isVisible ? 'false' : 'true');
    console.log(`[SRS Engine] Rehearsal HUD: ${isVisible ? 'VISIBLE' : 'HIDDEN'}`);
  }

  /**
   * Advances forward: reveals next fragment/step, enters interlude video, or advances slide.
   */
  next() {
    if (this.activeInterlude) {
      const nextIdx = this.activeInterlude.afterSlideIndex + 1;
      this.exitInterlude({ silent: true });
      if (nextIdx < this.totalSlides) {
        this.goToSlide(nextIdx, false);
      }
      return;
    }

    const currentSlide = this.slides[this.currentSlideIndex];
    const steps = Array.from(currentSlide.querySelectorAll('.fragment, .step'));

    if (this.currentFragmentIndex < steps.length - 1) {
      this.currentFragmentIndex++;
      this.revealFragment(steps, this.currentFragmentIndex);
    } else {
      const interlude = this.interludesBySlideIndex.get(this.currentSlideIndex);
      if (interlude) {
        this.enterInterlude(interlude);
      } else if (this.currentSlideIndex < this.totalSlides - 1) {
        this.goToSlide(this.currentSlideIndex + 1);
      }
    }
  }

  /**
   * Reverses backward: hides previous fragment/step, enters previous interlude, or jumps to previous slide.
   */
  prev() {
    if (this.activeInterlude) {
      const backIdx = this.activeInterlude.afterSlideIndex;
      this.exitInterlude({ silent: true });
      this.goToSlide(backIdx, true);
      return;
    }

    const currentSlide = this.slides[this.currentSlideIndex];
    const steps = Array.from(currentSlide.querySelectorAll('.fragment, .step'));

    if (this.currentFragmentIndex >= 0) {
      this.hideFragment(steps, this.currentFragmentIndex);
      this.currentFragmentIndex--;
    } else {
      if (this.currentSlideIndex > 0) {
        const prevInterlude = this.interludesBySlideIndex.get(this.currentSlideIndex - 1);
        if (prevInterlude) {
          this.enterInterlude(prevInterlude);
        } else {
          this.goToSlide(this.currentSlideIndex - 1, true);
        }
      }
    }
  }

  /**
   * Reveals a specific fragment or controllable step.
   */
  revealFragment(steps, index) {
    const step = steps[index];
    if (!step) return;

    step.classList.add('visible');
    const slide = this.slides[this.currentSlideIndex];

    // Cuepoint video stepping
    if (slide.dataset.cuepoints) {
      const cuepoints = slide.dataset.cuepoints.split(',').map(s => parseFloat(s.trim()));
      const targetTime = cuepoints[index + 1];
      const video = slide.querySelector('video.stage-video') || slide.querySelector('video');
      if (video && targetTime !== undefined) {
        this.playVideoToCuepoint(video, targetTime);
      }
    }

    if (step.dataset.videoAction === 'next-segment') {
      const seg1 = slide.querySelector('.stage-video-seg1');
      const seg2 = slide.querySelector('.stage-video-seg2');
      if (seg1 && seg2) {
        seg1.pause();
        seg1.style.opacity = '0';
        seg1.style.pointerEvents = 'none';
        seg2.style.opacity = '1';
        seg2.style.pointerEvents = 'auto';
        seg2.currentTime = 0;
        seg2.play().catch(() => {});
      }
    } else if (step.dataset.videoAction === 'resume') {
      const video = slide.querySelector('video.stage-video') || slide.querySelector('video');
      if (video) video.play();
    }

    this.syncFooterVisibility(slide);
    this.dispatchSlideChangeEvent(slide, steps.length);
  }

  /**
   * Hides a specific fragment or controllable step.
   */
  hideFragment(steps, index) {
    const step = steps[index];
    if (!step) return;

    step.classList.remove('visible');
    const slide = this.slides[this.currentSlideIndex];

    // Cuepoint video reversing
    if (slide.dataset.cuepoints) {
      const cuepoints = slide.dataset.cuepoints.split(',').map(s => parseFloat(s.trim()));
      const targetTime = cuepoints[index];
      const video = slide.querySelector('video.stage-video') || slide.querySelector('video');
      if (video && targetTime !== undefined) {
        this.seekVideoTo(video, targetTime);
      }
    }

    if (step.dataset.videoAction === 'next-segment') {
      const seg1 = slide.querySelector('.stage-video-seg1');
      const seg2 = slide.querySelector('.stage-video-seg2');
      if (seg1 && seg2) {
        seg2.pause();
        seg2.currentTime = 0;
        seg2.style.opacity = '0';
        seg2.style.pointerEvents = 'none';
        seg1.style.opacity = '1';
        seg1.style.pointerEvents = 'auto';
      }
    } else if (step.dataset.videoAction === 'resume') {
      const video = slide.querySelector('video.stage-video') || slide.querySelector('video');
      if (video) {
        video.currentTime = 0;
        video.pause();
      }
    }

    this.syncFooterVisibility(slide);
    this.dispatchSlideChangeEvent(slide, steps.length);
  }

  /**
   * Hardware Video Decoder Pool Manager (Max 3-4 concurrent Direct3D 11 decoders).
   * Prevents Windows Media Foundation Direct3D 11 video decoder exhaustion (hard cap of 16).
   */
  manageVideoDecoders(targetIndex) {
    const activeRange = [targetIndex - 1, targetIndex, targetIndex + 1];
    if (targetIndex === 0) activeRange.push(2);

    this.slides.forEach((slide, idx) => {
      const videos = slide.querySelectorAll('video');
      if (activeRange.includes(idx)) {
        videos.forEach(video => this.mountVideo(video));
      } else {
        videos.forEach(video => this.unmountVideo(video));
      }
    });
  }

  mountVideo(video) {
    if (!video) return;
    const source = video.querySelector('source');
    if (source) {
      const desired = source.dataset.src;
      if (desired && !source.getAttribute('src')) {
        source.setAttribute('src', desired);
        video.load();
      }
    } else if (video.dataset.src) {
      const desired = video.dataset.src;
      if (desired && !video.getAttribute('src')) {
        video.setAttribute('src', desired);
        video.load();
      }
    }
  }

  unmountVideo(video) {
    if (!video) return;
    if (video._rafId) {
      if ('cancelVideoFrameCallback' in video) {
        video.cancelVideoFrameCallback(video._rafId);
      } else {
        cancelAnimationFrame(video._rafId);
      }
      video._rafId = null;
    }
    video.pause();
    const source = video.querySelector('source');
    let needsLoad = false;
    if (source && source.getAttribute('src')) {
      source.removeAttribute('src');
      needsLoad = true;
    }
    if (video.getAttribute('src')) {
      video.removeAttribute('src');
      needsLoad = true;
    }
    if (needsLoad) {
      video.load(); // Immediately releases hardware decoder & GPU texture memory
      video.classList.remove('playing', 'loaded', 'ready');
    }
  }

  /**
   * Enters a presenter-only video interlude right after its anchor slide.
   */
  enterInterlude(interlude) {
    if (!interlude || !this.interludeStage || !this.interludeVideo) return;

    const anchorIdx = interlude.afterSlideIndex;
    const anchorSlide = this.slides[anchorIdx];
    if (!anchorSlide) return;

    // Pause outgoing slides and keep anchor slide synced cleanly underneath
    this.slides.forEach((s, idx) => {
      if (idx !== anchorIdx) s.classList.remove('active');
      this.handleVideoExit(s);
    });
    this.manageVideoDecoders(anchorIdx);

    this.currentSlideIndex = anchorIdx;
    anchorSlide.classList.add('active');
    const steps = Array.from(anchorSlide.querySelectorAll('.fragment, .step'));
    steps.forEach((f) => f.classList.add('visible'));
    this.currentFragmentIndex = steps.length - 1;

    this.activeInterlude = interlude;
    this.isTimerPaused = true;

    this.updateHUD(anchorSlide);
    if (this.interludeBadge) this.interludeBadge.classList.remove('is-hidden');
    if (this.hudScene) this.hudScene.textContent = `Video: ${interlude.title}`;

    const video = this.interludeVideo;
    video.pause();
    video.muted = Boolean(interlude.mutedByDefault);
    video.src = interlude.src;
    video.currentTime = 0;
    video.load();

    if (this.stage) this.stage.classList.add('interlude-active');
    document.body.classList.add('interlude-open');
    this.interludeStage.classList.add('is-visible');
    this.interludeStage.setAttribute('aria-hidden', 'false');
    if (this._syncInterludeUI) this._syncInterludeUI();

    const playPromise = video.play();
    if (playPromise !== undefined) {
      playPromise.catch((err) => {
        console.warn('[SRS Engine] Interlude autoplay fallback:', err);
        video.muted = true;
        if (!interlude.mutedByDefault && this.vidBtnMute) {
          this.vidBtnMute.classList.add('is-muted-alert');
        }
        video.play().catch(() => {});
      });
    }

    this.dispatchSlideChangeEvent(anchorSlide, steps.length);
  }

  /**
   * Closes any active interlude video and immediately frees its hardware decoder.
   */
  exitInterlude({ silent = false } = {}) {
    if (!this.activeInterlude) return;
    const anchorSlide = this.slides[this.currentSlideIndex];
    this.activeInterlude = null;
    this.isTimerPaused = false;

    if (this.stage) this.stage.classList.remove('interlude-active');
    document.body.classList.remove('interlude-open');
    if (this.interludeStage) {
      this.interludeStage.classList.remove('is-visible', 'is-playing');
      this.interludeStage.setAttribute('aria-hidden', 'true');
    }
    if (this.interludeBadge) this.interludeBadge.classList.add('is-hidden');
    if (this.vidBtnMute) this.vidBtnMute.classList.remove('is-muted-alert');

    if (this.interludeVideo) {
      this.interludeVideo.pause();
      if (this.interludeVideo.getAttribute('src')) {
        this.interludeVideo.removeAttribute('src');
        this.interludeVideo.load();
      }
    }
    if (this.vidProgressFill) this.vidProgressFill.style.width = '0%';
    if (this.vidTime) this.vidTime.textContent = '0:00 / 0:00';

    if (!silent && anchorSlide) {
      const steps = anchorSlide.querySelectorAll('.fragment, .step');
      this.dispatchSlideChangeEvent(anchorSlide, steps.length);
    }
  }

  /**
   * Transitions to target slide index.
   */
  goToSlide(targetIndex, showAllFragments = false) {
    if (targetIndex < 0 || targetIndex >= this.totalSlides) return;

    this.exitInterlude({ silent: true });

    // Dynamically manage hardware decoder pool (never exceeds 4 active decoders)
    this.manageVideoDecoders(targetIndex);

    // Pause outgoing slide video
    const currentSlide = this.slides[this.currentSlideIndex];
    if (currentSlide) {
      currentSlide.classList.remove('active');
      this.handleVideoExit(currentSlide);
    }

    // Set new slide active
    this.currentSlideIndex = targetIndex;
    const newSlide = this.slides[targetIndex];
    newSlide.classList.add('active');

    // Manage fragments and steps
    const steps = Array.from(newSlide.querySelectorAll('.fragment, .step'));
    if (showAllFragments) {
      steps.forEach(f => f.classList.add('visible'));
      this.currentFragmentIndex = steps.length - 1;
    } else {
      steps.forEach(f => f.classList.remove('visible'));
      this.currentFragmentIndex = -1;
    }

    // Update telemetry, timers, and HUD
    this.updateHUD(newSlide);
    this.resetSlideTimer(newSlide);
    this.handleVideoEnter(newSlide, showAllFragments);
    this.preloadNextVideo(targetIndex + 1);

    // Dispatch Phase 4 Companion Hook
    this.dispatchSlideChangeEvent(newSlide, steps.length);
  }

  /**
   * Hides both bottom corner overlays (#deck-logos, #deck-status) when a slide step
   * requests a clean closing view (data-hide-footer="true").
   */
  syncFooterVisibility(slide) {
    const hideFooter = Boolean(slide) && Array.from(slide.querySelectorAll('.step.visible, .fragment.visible'))
      .some((el) => el.dataset.hideFooter === 'true');
    if (this.deckLogos) {
      this.deckLogos.classList.toggle('is-hidden', this.currentSlideIndex === 0);
      this.deckLogos.classList.toggle('footer-faded', hideFooter);
    }
    if (this.deckStatus) {
      this.deckStatus.classList.toggle('footer-faded', hideFooter);
    }
  }

  /**
   * Updates hidden presenter rehearsal HUD metrics and minimalist on-screen indicator.
   */
  updateHUD(slide) {
    // 0. Show monochrome University & Faculty logos on bottom-left after Slide 01,
    //    and fade out footer overlays on closing steps marked data-hide-footer="true".
    this.syncFooterVisibility(slide);

    // 1. Update Minimal Floating Deck Status Indicator (65" TV / 6-Meter Readability)
    if (this.speakerBadge || this.slideCounter || this.slideNumInput) {
      const speakerAttr = (slide.dataset.speaker || '').toLowerCase();
      let presenterName = 'A. Navidi';
      if (speakerAttr.includes('person2') || (this.currentSlideIndex >= 10 && this.currentSlideIndex <= 16)) {
        presenterName = 'S. Asadi';
      } else if (speakerAttr.includes('person3') || this.currentSlideIndex >= 17) {
        presenterName = 'S. Sharifi';
      } else {
        presenterName = 'A. Navidi';
      }

      const currentNum = String(this.currentSlideIndex + 1).padStart(2, '0');
      const totalNum = String(this.totalSlides).padStart(2, '0');

      if (this.speakerBadge) this.speakerBadge.textContent = presenterName;
      if (this.slideNumInput) {
        if (document.activeElement !== this.slideNumInput) {
          this.slideNumInput.value = currentNum;
        }
        if (this.slideTotal) this.slideTotal.textContent = totalNum;
      } else if (this.slideCounter) {
        this.slideCounter.textContent = `${currentNum} / ${totalNum}`;
      }
    }

    // 2. Update Hidden Rehearsal HUD (Toggled via 'H')
    if (!this.hud) return;

    const slideNum = slide.dataset.slideNum || String(this.currentSlideIndex + 1);
    const speaker = slide.dataset.speaker || 'person1';
    const speakerName = slide.dataset.speakerName || 'Speaker';
    const budget = parseInt(slide.dataset.timeBudget, 10) || 90;
    const scene = slide.dataset.manimScene || 'Scene';

    if (this.hudSlideNum) this.hudSlideNum.textContent = String(slideNum).padStart(2, '0');
    if (this.hudTotalSlides) this.hudTotalSlides.textContent = String(this.totalSlides).padStart(2, '0');
    if (this.hudSpeaker) {
      this.hudSpeaker.textContent = speakerName;
      this.hudSpeaker.className = `hud-val ${speaker.toLowerCase().includes('person1') ? 'p1' : speaker.toLowerCase().includes('person2') ? 'p2' : 'p3'}`;
    }
    if (this.hudBudget) this.hudBudget.textContent = budget;
    if (this.hudScene) this.hudScene.textContent = scene;
  }

  /**
   * Resets and restarts the countdown timer for the active slide.
   */
  resetSlideTimer(slide) {
    if (this.timerInterval) clearInterval(this.timerInterval);

    this.slideTimeBudget = parseInt(slide.dataset.timeBudget, 10) || 120;
    this.slideSecondsRemaining = this.slideTimeBudget;
    this.isTimerPaused = false;
    this.updateSlideTimerDisplay();

    this.timerInterval = setInterval(() => {
      if (!this.isTimerPaused) {
        this.slideSecondsRemaining--;
        this.updateSlideTimerDisplay();
      }
    }, 1000);
  }

  /**
   * Formats and updates slide timer display in MM:SS.
   */
  updateSlideTimerDisplay() {
    if (!this.hudSlideTimer) return;

    const isOvertime = this.slideSecondsRemaining < 0;
    const absSeconds = Math.abs(this.slideSecondsRemaining);
    const mins = Math.floor(absSeconds / 60);
    const secs = absSeconds % 60;
    const formatted = `${isOvertime ? '-' : ''}${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;

    this.hudSlideTimer.textContent = formatted;
    if (isOvertime) {
      this.hudSlideTimer.classList.add('overtime');
    } else {
      this.hudSlideTimer.classList.remove('overtime');
    }
  }

  /**
   * Master 45-minute cumulative presentation clock.
   */
  startPresentationClock() {
    if (this.presentationInterval) clearInterval(this.presentationInterval);

    this.presentationInterval = setInterval(() => {
      this.presentationElapsedSeconds++;
      if (this.hudElapsed) {
        const mins = Math.floor(this.presentationElapsedSeconds / 60);
        const secs = this.presentationElapsedSeconds % 60;
        this.hudElapsed.textContent = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
      }
    }, 1000);
  }

  /**
   * Video Playback Manager: smooth playback on slide entry.
   */
  handleVideoEnter(slide, isBackward = false) {
    // Multi-segment video slide (e.g. Slide 1: Seg 1 then Seg 2)
    if (slide.dataset.multiSegment === 'true') {
      const seg1 = slide.querySelector('.stage-video-seg1');
      const seg2 = slide.querySelector('.stage-video-seg2');
      if (seg1 && seg2) {
        this.mountVideo(seg1);
        this.mountVideo(seg2);
        if (this.currentFragmentIndex < 0) {
          seg2.pause();
          seg2.currentTime = 0;
          seg2.style.opacity = '0';
          seg2.style.pointerEvents = 'none';
          seg1.style.opacity = '1';
          seg1.style.pointerEvents = 'auto';
          seg1.currentTime = 0;
          const playPromise = seg1.play();
          if (playPromise !== undefined) {
            playPromise.then(() => seg1.classList.add('playing', 'loaded', 'ready')).catch(() => {});
          }
        } else {
          seg1.pause();
          seg1.style.opacity = '0';
          seg1.style.pointerEvents = 'none';
          seg2.style.opacity = '1';
          seg2.style.pointerEvents = 'auto';
          const playPromise = seg2.play();
          if (playPromise !== undefined) {
            playPromise.then(() => seg2.classList.add('playing', 'loaded', 'ready')).catch(() => {});
          }
        }
      }
      return;
    }

    const video = slide.querySelector('video.stage-video') || slide.querySelector('video');
    if (!video) return;

    this.mountVideo(video);

    const enterToken = (video._enterToken || 0) + 1;
    video._enterToken = enterToken;
    let started = false;

    const onReadyToPlay = () => {
      if (started || video._enterToken !== enterToken) return;
      started = true;

      // Slide with frame-accurate cuepoints
      if (slide.dataset.cuepoints) {
        const cuepoints = slide.dataset.cuepoints.split(',').map(s => parseFloat(s.trim()));
        if (isBackward) {
          const lastCue = cuepoints[cuepoints.length - 1];
          this.seekVideoTo(video, lastCue);
          video.classList.add('loaded', 'playing', 'ready');
        } else {
          if (video.currentTime > 0.05) {
            video.currentTime = 0;
          }
          video.classList.add('loaded', 'playing', 'ready');
          this.playVideoToCuepoint(video, cuepoints[0]);
        }
        return;
      }

      if (video.currentTime > 0.05) {
        video.currentTime = 0;
      }

      // Support slides that start in a paused initial state
      if (slide.dataset.pauseOnEntry === 'true' && this.currentFragmentIndex < 0) {
        video.pause();
        video.classList.add('loaded', 'playing', 'ready');
        return;
      }

      const playPromise = video.play();
      if (playPromise !== undefined) {
        playPromise
          .then(() => {
            video.classList.add('playing', 'loaded', 'ready');
          })
          .catch((err) => {
            console.warn('[SRS Engine] Autoplay failed:', err);
            video.classList.remove('playing');
          });
      }
    };

    if (video.readyState >= 1) {
      onReadyToPlay();
    } else {
      video.addEventListener('loadedmetadata', onReadyToPlay, { once: true });
      setTimeout(() => {
        if (!started && video._enterToken === enterToken && video.readyState >= 1) {
          onReadyToPlay();
        }
      }, 200);
    }
  }

  /**
   * Play video up to a target cuepoint time and pause cleanly on the rendered frame.
   */
  playVideoToCuepoint(video, targetTime) {
    if (!video) return;

    if (video._rafId) {
      if ('cancelVideoFrameCallback' in video) {
        video.cancelVideoFrameCallback(video._rafId);
      } else {
        cancelAnimationFrame(video._rafId);
      }
      video._rafId = null;
    }

    const calcSafeTarget = () => {
      const dur = video.duration;
      if (dur && !isNaN(dur) && dur > 0) {
        return Math.min(targetTime, Math.max(0, dur - 0.08));
      }
      return targetTime;
    };

    const checkTime = () => {
      if (video.paused) return;
      const safeTarget = calcSafeTarget();
      if (video.currentTime >= safeTarget - 0.03) {
        video.pause();
        // Avoid redundant video.currentTime assignment on normal forward arrival,
        // which triggers a range-seek frame flush (black screen) on static servers.
        if (video.currentTime - safeTarget > 0.35) {
          video.currentTime = safeTarget;
        }
        video._rafId = null;
        return;
      }
      if ('requestVideoFrameCallback' in video) {
        video._rafId = video.requestVideoFrameCallback(checkTime);
      } else {
        video._rafId = requestAnimationFrame(checkTime);
      }
    };

    const playPromise = video.play();
    if (playPromise !== undefined) {
      playPromise
        .then(() => {
          video.classList.add('playing', 'loaded', 'ready');
          if ('requestVideoFrameCallback' in video) {
            video._rafId = video.requestVideoFrameCallback(checkTime);
          } else {
            video._rafId = requestAnimationFrame(checkTime);
          }
        })
        .catch((err) => {
          console.warn('[SRS Engine] Play to cuepoint warning:', err);
          try {
            video.currentTime = calcSafeTarget();
            video.classList.add('loaded', 'ready');
          } catch (e) {}
        });
    }
  }

  /**
   * Seek video immediately to a specific timestamp and pause.
   */
  seekVideoTo(video, targetTime) {
    if (!video) return;
    if (video._rafId) {
      if ('cancelVideoFrameCallback' in video) {
        video.cancelVideoFrameCallback(video._rafId);
      } else {
        cancelAnimationFrame(video._rafId);
      }
      video._rafId = null;
    }
    video.pause();
    const dur = video.duration;
    let safeTarget = targetTime;
    if (dur && !isNaN(dur) && dur > 0) {
      safeTarget = Math.min(targetTime, Math.max(0, dur - 0.08));
    }
    try {
      video.currentTime = safeTarget;
      video.classList.add('loaded', 'ready');
    } catch(e) {}
  }

  /**
   * Video Pause on slide exit.
   */
  handleVideoExit(slide) {
    const videos = slide.querySelectorAll('video');
    videos.forEach(v => {
      if (v._rafId) {
        if ('cancelVideoFrameCallback' in v) {
          v.cancelVideoFrameCallback(v._rafId);
        } else {
          cancelAnimationFrame(v._rafId);
        }
        v._rafId = null;
      }
      v.pause();
    });
  }

  /**
   * Asynchronous Preload Manager: mounts and buffers next slide's video.
   */
  preloadNextVideo(nextIndex) {
    if (nextIndex >= this.totalSlides) return;
    const nextSlide = this.slides[nextIndex];
    const nextVideo = nextSlide.querySelector('video.stage-video') || nextSlide.querySelector('video');
    if (!nextVideo) return;
    this.mountVideo(nextVideo);
  }

  /**
   * Dispatches custom event for Phase 4 WebSocket Companion.
   */
  dispatchSlideChangeEvent(slide, totalFragments = 0) {
    const payload = {
      slideIndex: this.currentSlideIndex,
      slideId: slide.dataset.slideId,
      slideNum: parseInt(slide.dataset.slideNum, 10),
      speaker: slide.dataset.speaker,
      speakerName: slide.dataset.speakerName,
      timeBudget: parseInt(slide.dataset.timeBudget, 10),
      quizTrigger: slide.dataset.quizTrigger || null,
      mobileSummary: slide.dataset.mobileSummary || '',
      manimScene: slide.dataset.manimScene || '',
      fragmentIndex: this.currentFragmentIndex,
      totalFragments: totalFragments,
      activeVideoId: this.activeInterlude ? this.activeInterlude.id : null,
      videoPlaying: Boolean(this.activeInterlude && this.interludeVideo && !this.interludeVideo.paused && !this.interludeVideo.ended),
      timestamp: new Date().toISOString()
    };

    const event = new CustomEvent('slidechange', { detail: payload });
    window.dispatchEvent(event);

    console.log(`[SRS Engine] -> Slide ${payload.slideNum} (${payload.slideId}) | ${payload.manimScene} | Speaker: ${payload.speaker}`);

    if (window.SRS_SOCKET && window.SRS_SOCKET.readyState === WebSocket.OPEN) {
      window.SRS_SOCKET.send(JSON.stringify({ type: 'SLIDE_CHANGE', data: payload }));
    } else if (this.companionKey && this.companionHttpBase) {
      fetch(`${this.companionHttpBase}/api/presenter/state?key=${encodeURIComponent(this.companionKey)}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      }).catch(() => {});
    }
  }

  sendVideoState() {
    if (!this.activeInterlude) return;
    const activeVideoId = this.activeInterlude.id;
    const videoPlaying = Boolean(this.interludeVideo && !this.interludeVideo.paused && !this.interludeVideo.ended);
    if (window.SRS_SOCKET && window.SRS_SOCKET.readyState === WebSocket.OPEN) {
      window.SRS_SOCKET.send(JSON.stringify({ type: 'VIDEO_STATE', activeVideoId, videoPlaying }));
    } else if (this.companionKey && this.companionHttpBase) {
      const slide = this.slides[this.currentSlideIndex];
      if (slide) {
        const steps = slide.querySelectorAll('.fragment, .step');
        this.dispatchSlideChangeEvent(slide, steps.length);
      }
    }
  }

  /**
   * Optional Presenter WebSocket Bridge (?presenter=KEY [&remote=https://domain]).
   * Stays completely inactive during normal local playback.
   */
  initCompanionSocket() {
    const params = new URLSearchParams(window.location.search);
    const paramKey = params.get('presenter');
    const paramRemote = params.get('remote');

    if (paramKey) {
      try { sessionStorage.setItem('srs_presenter_key', paramKey); } catch {}
      try { localStorage.setItem('srs_presenter_key', paramKey); } catch {}
    }
    if (paramRemote) {
      try { sessionStorage.setItem('srs_companion_remote', paramRemote); } catch {}
      try { localStorage.setItem('srs_companion_remote', paramRemote); } catch {}
    }

    const key = paramKey || (() => {
      try { return sessionStorage.getItem('srs_presenter_key') || localStorage.getItem('srs_presenter_key'); } catch { return null; }
    })();
    if (!key) return;

    // Strip secret presenter token from address bar immediately
    if (paramKey && window.history && window.history.replaceState) {
      params.delete('presenter');
      const cleanQuery = params.toString();
      const cleanUrl = window.location.pathname + (cleanQuery ? `?${cleanQuery}` : '') + window.location.hash;
      window.history.replaceState({}, '', cleanUrl);
    }

    const remoteOrigin = (paramRemote || (() => {
      try { return sessionStorage.getItem('srs_companion_remote') || localStorage.getItem('srs_companion_remote'); } catch { return null; }
    })() || window.location.origin).replace(/\/+$/, '');
    this.companionKey = key;
    this.companionHttpBase = remoteOrigin;

    const wsBase = remoteOrigin.replace(/^http/i, 'ws');
    const wsUrl = `${wsBase}/ws?role=presenter&key=${encodeURIComponent(key)}`;

    const connect = () => {
      try {
        const ws = new WebSocket(wsUrl);
        window.SRS_SOCKET = ws;

        ws.addEventListener('open', () => {
          console.log('[SRS Engine] Companion WebSocket connected.');
          ws.send(JSON.stringify({ type: 'PRESENTER_HELLO', remoteCapable: true }));
          const activeSlide = this.slides[this.currentSlideIndex];
          if (activeSlide) {
            const steps = activeSlide.querySelectorAll('.fragment, .step');
            this.dispatchSlideChangeEvent(activeSlide, steps.length);
          }
          clearInterval(this._wsPingTimer);
          this._wsPingTimer = setInterval(() => {
            if (ws.readyState === WebSocket.OPEN) {
              ws.send(JSON.stringify({ type: 'PING' }));
            }
          }, 20000);
        });

        ws.addEventListener('message', (evt) => {
          try {
            const msg = JSON.parse(evt.data);
            if (typeof msg.audienceCount === 'number' && this.hud) {
              this.hud.dataset.audienceCount = String(msg.audienceCount);
            }
            if (msg.type === 'REMOTE_CMD') {
              const cmd = msg.cmd;
              if (cmd === 'next') this.next();
              else if (cmd === 'prev') this.prev();
              else if (cmd === 'goto' && typeof msg.slideIndex === 'number') this.goToSlide(msg.slideIndex);
              else if (cmd === 'hud') this.togglePresenterHud();
              else if (cmd === 'fullscreen') this.toggleFullscreen();
              else if (cmd === 'video_toggle') this.toggleInterludePlay();
              else if (cmd === 'video_mute') this.toggleInterludeMute();
              else if (cmd === 'video_restart') this.restartInterlude();
            }
          } catch {}
        });

        ws.addEventListener('close', () => {
          clearInterval(this._wsPingTimer);
          setTimeout(connect, 3000);
        });
      } catch (err) {
        console.warn('[SRS Engine] Companion socket unavailable:', err);
      }
    };

    connect();
  }

  /**
   * Toggles fullscreen presentation mode.
   */
  toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch((err) => {
        console.warn(`Fullscreen request failed: ${err.message}`);
      });
    } else {
      if (document.exitFullscreen) {
        document.exitFullscreen();
      }
    }
  }
}

// Global initialization on DOM ready
document.addEventListener('DOMContentLoaded', () => {
  window.srsPresentation = new PresentationController();
});
