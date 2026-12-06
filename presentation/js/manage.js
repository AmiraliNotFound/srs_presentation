/**
 * ============================================================================
 * SRS SECRET AUDIENCE MANAGER CLIENT
 * ============================================================================
 */

class AudienceManager {
  constructor() {
    this.data = null;
    this.socket = null;
    this.pingTimer = null;
    this.searchTerm = '';
    this.filterMode = 'all';

    this.els = {
      wsBadge: document.getElementById('ws-badge'),
      kpiOnline: document.getElementById('kpi-online'),
      kpiTotal: document.getElementById('kpi-total'),
      kpiSlide: document.getElementById('kpi-slide'),
      kpiVotes: document.getElementById('kpi-votes'),
      quizGrid: document.getElementById('quiz-grid'),
      rosterBody: document.getElementById('roster-body'),
      eventFeed: document.getElementById('event-feed'),
      searchInput: document.getElementById('search-input'),
      filterSelect: document.getElementById('filter-select'),
    };

    this.init();
  }

  async init() {
    this.els.searchInput.addEventListener('input', (e) => {
      this.searchTerm = (e.target.value || '').trim().toLowerCase();
      this.renderRoster();
    });
    this.els.filterSelect.addEventListener('change', (e) => {
      this.filterMode = e.target.value;
      this.renderRoster();
    });

    await this.fetchOverview();
    this.connectSocket();
    setInterval(() => {
      if (!this.socket || this.socket.readyState !== WebSocket.OPEN) {
        this.fetchOverview();
      }
    }, 4000);
  }

  async fetchOverview() {
    try {
      const res = await fetch('/api/manage/overview', { cache: 'no-store' });
      if (!res.ok) return;
      this.data = await res.json();
      this.renderAll();
    } catch {}
  }

  connectSocket() {
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${proto}//${window.location.host}/ws?role=manager`;
    try {
      const ws = new WebSocket(wsUrl);
      this.socket = ws;

      ws.addEventListener('open', () => {
        this.setBadge('live', 'Live Connected');
        clearInterval(this.pingTimer);
        this.pingTimer = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ type: 'PING' }));
        }, 20000);
      });

      ws.addEventListener('message', (evt) => {
        try {
          const msg = JSON.parse(evt.data);
          if (msg.type === 'MANAGER_SYNC') {
            this.data = msg;
            this.renderAll();
          }
        } catch {}
      });

      ws.addEventListener('close', () => {
        clearInterval(this.pingTimer);
        this.setBadge('offline', 'Reconnecting…');
        setTimeout(() => this.connectSocket(), 2500);
      });
    } catch {
      this.setBadge('offline', 'Offline');
    }
  }

  setBadge(cls, text) {
    this.els.wsBadge.className = `ws-badge ${cls}`;
    this.els.wsBadge.textContent = text;
  }

  escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  formatTime(iso) {
    if (!iso) return '—';
    try {
      const d = new Date(iso);
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    } catch {
      return iso;
    }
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

  renderAll() {
    if (!this.data) return;
    const state = this.data.state || {};
    const quizzes = this.data.quizzes || {};
    const roster = this.data.roster || [];

    this.els.kpiOnline.textContent = String(this.data.audienceCount || 0);
    this.els.kpiTotal.textContent = String(this.data.totalRegistered || roster.length || 0);
    this.els.kpiSlide.textContent = state.slideId || 'SLIDE-01';

    const totalVotes = Object.values(quizzes).reduce((acc, q) => acc + (q.total || 0), 0);
    this.els.kpiVotes.textContent = String(totalVotes);

    this.renderQuizzes();
    this.renderRoster();
    this.renderEvents();
  }

  renderQuizzes() {
    const quizzes = Object.values((this.data && this.data.quizzes) || {});
    this.els.quizGrid.innerHTML = quizzes
      .map((q) => {
        const total = q.total || 0;
        const bars = q.options
          .map((opt) => {
            const count = (q.counts && q.counts[opt.id]) || 0;
            const pct = total > 0 ? Math.round((count / total) * 100) : 0;
            const isCorrect = q.correct === opt.id;
            return `
              <div class="bar-row ${isCorrect ? 'is-correct' : ''}">
                <span class="bar-fill" style="width:${pct}%"></span>
                <span class="bar-label"><strong>${opt.id}.</strong> ${this.escapeHtml(opt.label)}</span>
                <span class="bar-stat">${count} (${pct}%)</span>
              </div>
            `;
          })
          .join('');

        return `
          <div class="quiz-card ${q.pushed ? 'pushed' : ''}">
            <div class="quiz-card-top">
              <span class="quiz-id">${q.id} · ${this.escapeHtml(q.title)}</span>
              <div class="quiz-state-tags">
                ${q.pushed ? '<span class="tag amber">PUSHED LIVE</span>' : ''}
                <span class="tag ${q.revealed ? 'green' : ''}">${q.revealed ? 'REVEALED' : 'OPEN'}</span>
              </div>
            </div>
            <div class="quiz-q">${this.escapeHtml(q.question)}</div>
            <div class="quiz-bars">${bars}</div>
            <div class="quiz-actions">
              <button type="button" class="btn ${q.pushed ? 'active' : ''}" data-action="push" data-qid="${q.id}" data-pushed="${q.pushed ? '1' : '0'}">
                ${q.pushed ? 'Clear Live Push' : 'Push to All Phones'}
              </button>
              <button type="button" class="btn green" data-action="reveal" data-qid="${q.id}">
                ${q.revealed ? 'Hide Answer' : 'Reveal Answer'}
              </button>
              <button type="button" class="btn danger" data-action="reset" data-qid="${q.id}">
                Reset Votes
              </button>
            </div>
          </div>
        `;
      })
      .join('');

    this.els.quizGrid.querySelectorAll('button[data-action]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const action = btn.dataset.action;
        const qid = btn.dataset.qid;
        if (action === 'push') {
          const isPushed = btn.dataset.pushed === '1';
          this.pushQuiz(isPushed ? null : qid);
        } else if (action === 'reveal') {
          this.revealQuiz(qid);
        } else if (action === 'reset') {
          if (confirm(`Reset all recorded votes for ${qid}?`)) {
            this.resetQuiz(qid);
          }
        }
      });
    });

    this.renderKaTeX(this.els.quizGrid);
  }

  renderRoster() {
    const roster = (this.data && this.data.roster) || [];
    const filtered = roster.filter((r) => {
      const role = r.role || 'student';
      if (this.filterMode === 'students' && role !== 'student') return false;
      if (this.filterMode === 'guests' && role === 'student') return false;
      if (this.filterMode === 'online' && !r.online) return false;
      if (this.filterMode === 'answered' && Object.keys(r.votes || {}).length === 0) return false;
      if (this.searchTerm) {
        const hay = `${r.studentId} ${r.fullName} ${r.rosterName || ''} ${role}`.toLowerCase();
        if (!hay.includes(this.searchTerm)) return false;
      }
      return true;
    });

    if (!filtered.length) {
      this.els.rosterBody.innerHTML = '<tr><td colspan="8" class="empty-cell">No matching entries found.</td></tr>';
      return;
    }

    const fmtVote = (v) => {
      if (!v) return '<span class="vote-chip none">—</span>';
      return `<span class="vote-chip ${v.correct ? 'ok' : 'bad'}">${v.option} ${v.correct ? '✓' : '✗'}</span>`;
    };

    this.els.rosterBody.innerHTML = filtered
      .map((r) => {
        const q1 = r.votes && r.votes['QUIZ-01'];
        const q2 = r.votes && r.votes['QUIZ-02'];
        const modeLabel = r.followLive ? 'Live' : 'Browsing';
        const role = r.role || 'student';
        const roleBadge = role !== 'student' ? `<span class="role-tag">[${this.escapeHtml(role.toUpperCase())}]</span>` : '';
        const rosterSub = r.rosterName ? `<div class="student-cell-roster">${this.escapeHtml(r.rosterName)}</div>` : '';
        return `
          <tr>
            <td>
              <div class="student-cell-name">${this.escapeHtml(r.fullName)}${roleBadge}</div>
              ${rosterSub}
              <div class="student-cell-id">${this.escapeHtml(r.studentId)}</div>
            </td>
            <td>
              <span class="status-pill">
                <span class="status-dot ${r.online ? 'online' : ''}"></span>
                ${r.online ? 'Online' : this.formatTime(r.lastSeen)}
              </span>
            </td>
            <td>
              <span class="student-cell-id">${this.escapeHtml(r.lastSlideId || '—')}</span>
              <span style="color:var(--muted);font-size:0.75rem;"> (${modeLabel})</span>
            </td>
            <td>
              <span>${r.slidesVisitedCount || 0} slides</span>
              <span style="color:var(--muted);"> · ${r.linksClickedCount || 0} links</span>
            </td>
            <td>${fmtVote(q1)}</td>
            <td>${fmtVote(q2)}</td>
            <td><strong>${r.score}</strong> / ${r.totalQuizzes}</td>
            <td>
              <div class="row-actions">
                <button type="button" class="mini-btn" data-kick="${this.escapeHtml(r.studentId)}">Kick</button>
                <button type="button" class="mini-btn del" data-del="${this.escapeHtml(r.studentId)}">Remove</button>
              </div>
            </td>
          </tr>
        `;
      })
      .join('');

    this.els.rosterBody.querySelectorAll('button[data-kick]').forEach((btn) => {
      btn.addEventListener('click', () => this.kickStudent(btn.dataset.kick));
    });
    this.els.rosterBody.querySelectorAll('button[data-del]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const sid = btn.dataset.del;
        if (confirm(`Remove student ${sid} and their quiz votes?`)) {
          this.deleteStudent(sid);
        }
      });
    });
  }

  renderEvents() {
    const events = (this.data && this.data.events) || [];
    if (!events.length) {
      this.els.eventFeed.innerHTML = '<div class="empty-cell">No activity logged yet.</div>';
      return;
    }
    this.els.eventFeed.innerHTML = events
      .slice(0, 35)
      .map(
        (ev) => `
          <div class="event-item">
            <div class="event-left">
              <span class="event-type">${this.escapeHtml(ev.eventType)}</span>
              <span><strong>${this.escapeHtml(ev.fullName || ev.studentId)}</strong> (${this.escapeHtml(ev.studentId)}) — ${this.escapeHtml(ev.detail)}</span>
            </div>
            <span class="event-time">${this.formatTime(ev.createdAt)}</span>
          </div>
        `
      )
      .join('');
  }

  async pushQuiz(quizId) {
    await fetch('/api/manage/quiz/push', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ quizId }),
    });
    this.fetchOverview();
  }

  async revealQuiz(quizId) {
    await fetch(`/api/manage/quiz/${encodeURIComponent(quizId)}/reveal`, { method: 'POST' });
    this.fetchOverview();
  }

  async resetQuiz(quizId) {
    await fetch(`/api/manage/quiz/${encodeURIComponent(quizId)}/reset`, { method: 'POST' });
    this.fetchOverview();
  }

  async kickStudent(studentId) {
    await fetch(`/api/manage/student/${encodeURIComponent(studentId)}/kick`, { method: 'POST' });
    this.fetchOverview();
  }

  async deleteStudent(studentId) {
    await fetch(`/api/manage/student/${encodeURIComponent(studentId)}`, { method: 'DELETE' });
    this.fetchOverview();
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.srsManager = new AudienceManager();
});
