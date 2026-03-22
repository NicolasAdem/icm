/**
 * docs.js — All scripts for the ICM documentation page.
 *
 * Contains:
 *   closeTab()        — close tab / navigate back to simulator
 *   ICMSelect         — branded custom select (simplified docs variant, no search)
 *   Nav tracking      — IntersectionObserver highlights active sidebar link
 *   Smooth scroll     — for sidebar nav links
 *   Media players     — shared video + audio transport logic
 *   Audio waveform    — decorative animated waveform bars
 */

/* ── Close tab helper ── */
function closeTab() {
  window.close();
  // If window.close() was blocked by the browser, navigate back to the simulator
  setTimeout(() => { window.location.href = '/'; }, 150);
}

/* ═══════════════════════════════════════════════════════════
   ICMSelect — branded custom select (docs variant)
   Simplified version: no search box, no optgroup support.
   Consistent visual style with the main frontend widget.
═══════════════════════════════════════════════════════════ */
class ICMSelect {
  constructor(selectEl) {
    this.select = selectEl;
    this.wrap   = selectEl.closest('.custom-select-wrap');
    if (!this.wrap || this.wrap.dataset.icmReady) return;
    this.wrap.dataset.icmReady = '1';
    this._build();
  }

  _build() {
    const trigger = document.createElement('button');
    trigger.className = 'cs-trigger';
    trigger.type      = 'button';
    trigger.setAttribute('role', 'combobox');
    trigger.setAttribute('aria-haspopup', 'listbox');
    trigger.setAttribute('aria-expanded', 'false');
    trigger.setAttribute('aria-autocomplete', 'none');

    const labelEl = this.wrap.closest('.fg')?.querySelector('label');
    if (labelEl) {
      const labelId = labelEl.getAttribute('for') || labelEl.id;
      if (labelId) trigger.setAttribute('aria-labelledby', labelId);
    }

    const valueEl = document.createElement('span');
    valueEl.className = 'cs-value';
    trigger.appendChild(valueEl);

    const arrow = document.createElement('span');
    arrow.className = 'cs-arrow';
    arrow.setAttribute('aria-hidden', 'true');
    trigger.appendChild(arrow);

    const dropdown = document.createElement('ul');
    dropdown.className = 'cs-dropdown';
    dropdown.setAttribute('role', 'listbox');
    const uid = 'icm-cs-' + Math.random().toString(36).slice(2);
    dropdown.id = uid;
    trigger.setAttribute('aria-controls', uid);

    this.trigger  = trigger;
    this.valueEl  = valueEl;
    this.dropdown = dropdown;

    this.wrap.appendChild(trigger);
    this.wrap.appendChild(dropdown);

    this._syncDisplay();
    this._buildOptions();
    this._bindEvents();
  }

  _syncDisplay() {
    const opt = this.select.options[this.select.selectedIndex];
    this.valueEl.textContent = opt ? opt.text : '';
  }

  _buildOptions() {
    this.dropdown.innerHTML = '';
    Array.from(this.select.options).forEach((opt, idx) => {
      const item = document.createElement('li');
      item.className = 'cs-option' + (this.select.selectedIndex === idx ? ' selected' : '');
      item.setAttribute('role', 'option');
      item.setAttribute('aria-selected', String(this.select.selectedIndex === idx));
      item.id = this.dropdown.id + '-opt-' + idx;
      item.textContent   = opt.text;
      item.dataset.value = opt.value;
      item.addEventListener('mousedown', (e) => {
        e.preventDefault();
        this.select.value = opt.value;
        this.select.dispatchEvent(new Event('change', { bubbles: true }));
        this._syncDisplay();
        this._buildOptions();
        this.close();
      });
      this.dropdown.appendChild(item);
    });
  }

  open() {
    document.querySelectorAll('.cs-dropdown.open').forEach(d => {
      d.classList.remove('open');
      const prev = d.previousElementSibling;
      if (prev) { prev.classList.remove('open'); prev.setAttribute('aria-expanded', 'false'); }
    });
    this.dropdown.classList.add('open');
    this.trigger.classList.add('open');
    this.trigger.setAttribute('aria-expanded', 'true');
  }

  close() {
    this.dropdown.classList.remove('open');
    this.trigger.classList.remove('open');
    this.trigger.setAttribute('aria-expanded', 'false');
  }

  toggle() {
    this.dropdown.classList.contains('open') ? this.close() : this.open();
  }

  _bindEvents() {
    this.trigger.addEventListener('click', (e) => { e.stopPropagation(); this.toggle(); });
    this.trigger.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); this.toggle(); }
      if (e.key === 'Escape') this.close();
    });
    const mo = new MutationObserver(() => { this._buildOptions(); this._syncDisplay(); });
    mo.observe(this.select, { childList: true });
    this.select.addEventListener('change', () => { this._syncDisplay(); this._buildOptions(); });
  }
}

/* Auto-init all branded selects on the page */
document.querySelectorAll('.custom-select-wrap select').forEach(sel => new ICMSelect(sel));

/* Close all open dropdowns on outside click */
document.addEventListener('click', () => {
  document.querySelectorAll('.cs-dropdown.open').forEach(d => {
    d.classList.remove('open');
    const prev = d.previousElementSibling;
    if (prev) { prev.classList.remove('open'); prev.setAttribute('aria-expanded', 'false'); }
  });
});

/* ═══════════════════════════════════════════════════════════
   ACTIVE NAV LINK TRACKING
   Uses IntersectionObserver to highlight the sidebar link that
   corresponds to whichever section is currently in view.
═══════════════════════════════════════════════════════════ */
const sections = document.querySelectorAll('section[id]');
const navLinks  = document.querySelectorAll('.nav-link[href^="#"]');

const sectionObserver = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      navLinks.forEach(l => l.classList.remove('active'));
      const link = document.querySelector(`.nav-link[href="#${e.target.id}"]`);
      if (link) link.classList.add('active');
    }
  });
}, { rootMargin: '-20% 0px -70% 0px', threshold: 0 });

sections.forEach(s => sectionObserver.observe(s));

/* ── Smooth scroll for nav links ── */
navLinks.forEach(link => {
  link.addEventListener('click', e => {
    e.preventDefault();
    const target = document.querySelector(link.getAttribute('href'));
    if (target) target.scrollIntoView({ behavior: 'smooth' });
  });
});

/* ═══════════════════════════════════════════════════════════
   ICM MEDIA PLAYERS
   Shared transport logic for both the video player (#icmVideo)
   and the audio player (#icmAudio).
═══════════════════════════════════════════════════════════ */
(function () {
  const PLAY_SVG  = '<polygon points="4,2 14,8 4,14"/>';
  const PAUSE_SVG = '<rect x="3" y="2" width="3.5" height="12"/><rect x="9.5" y="2" width="3.5" height="12"/>';
  const VOL_SVG   = '<path d="M9.5 2.3L5.7 6H2v4h3.7l3.8 3.7V2.3zM12 8c0-1.1-.5-2.1-1.2-2.8l-.7.7C10.6 6.5 11 7.2 11 8s-.4 1.5-.9 2.1l.7.7C11.5 10.1 12 9.1 12 8z"/>';
  const MUTE_SVG  = '<path d="M9.5 2.3L5.7 6H2v4h3.7l3.8 3.7V2.3zM12.3 5.9l-.7.7L13 8l-1.4 1.4.7.7L13.7 8.7l1.4 1.4.7-.7L14.4 8l1.4-1.4-.7-.7L13.7 7.3z"/>';

  function fmt(s) {
    if (!s || !isFinite(s)) return '0:00';
    const m = Math.floor(s / 60), sec = Math.floor(s % 60);
    return m + ':' + (sec < 10 ? '0' : '') + sec;
  }

  function bindPlayer(cfg) {
    const el       = document.getElementById(cfg.mediaId);
    if (!el) return;
    const fill     = document.getElementById(cfg.fillId);
    const timeLbl  = document.getElementById(cfg.timeId);
    const ppBtn    = document.getElementById(cfg.ppBtnId);
    const ppIcon   = document.getElementById(cfg.ppIconId);
    const progWrap = document.getElementById(cfg.progWrapId);
    const muteBtn  = document.getElementById(cfg.muteBtnId);
    const volTrack = document.getElementById(cfg.volTrackId);
    const volFill  = document.getElementById(cfg.volFillId);

    el.volume = 0.8;

    function updateIcon() {
      ppIcon.innerHTML = el.paused ? PLAY_SVG : PAUSE_SVG;
      ppBtn.setAttribute('aria-label', el.paused ? 'Play' : 'Pause');
    }

    function updateProgress() {
      if (!el.duration) return;
      const pct = (el.currentTime / el.duration) * 100;
      fill.style.width = pct + '%';
      timeLbl.textContent = fmt(el.currentTime) + ' / ' + fmt(el.duration);
      progWrap.setAttribute('aria-valuenow', Math.round(pct));
    }

    ppBtn.addEventListener('click', () => { el.paused ? el.play() : el.pause(); });
    el.addEventListener('play',  updateIcon);
    el.addEventListener('pause', updateIcon);
    el.addEventListener('timeupdate',     updateProgress);
    el.addEventListener('loadedmetadata', updateProgress);

    /* Click-to-seek on progress bar */
    progWrap.addEventListener('click', (e) => {
      if (!el.duration) return;
      const rect = progWrap.getBoundingClientRect();
      el.currentTime = ((e.clientX - rect.left) / rect.width) * el.duration;
    });

    /* Keyboard seek (±5 s) */
    progWrap.addEventListener('keydown', (e) => {
      if (!el.duration) return;
      if (e.key === 'ArrowRight') { e.preventDefault(); el.currentTime = Math.min(el.duration, el.currentTime + 5); }
      if (e.key === 'ArrowLeft')  { e.preventDefault(); el.currentTime = Math.max(0, el.currentTime - 5); }
    });

    /* Mute toggle */
    muteBtn.addEventListener('click', () => {
      el.muted = !el.muted;
      muteBtn.querySelector('svg').innerHTML = el.muted ? MUTE_SVG : VOL_SVG;
      muteBtn.setAttribute('aria-label', el.muted ? 'Unmute' : 'Mute');
      volFill.style.width = el.muted ? '0%' : (el.volume * 100) + '%';
    });

    /* Volume click */
    volTrack.addEventListener('click', (e) => {
      const rect = volTrack.getBoundingClientRect();
      const v    = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
      el.volume  = v;
      el.muted   = false;
      volFill.style.width = (v * 100) + '%';
      volTrack.setAttribute('aria-valuenow', Math.round(v * 100));
      muteBtn.querySelector('svg').innerHTML = VOL_SVG;
    });

    /* Extra hooks for video (click-to-play overlay) */
    if (cfg.overlayId) {
      const wrap    = document.getElementById(cfg.wrapId);
      const overlay = document.getElementById(cfg.overlayId);  // eslint-disable-line no-unused-vars
      wrap.addEventListener('click', (e) => {
        if (e.target.closest('.icm-transport')) return;
        el.paused ? el.play() : el.pause();
      });
      el.addEventListener('play',  () => wrap.classList.add('playing'));
      el.addEventListener('pause', () => wrap.classList.remove('playing'));
    }
  }

  /* Bind video player */
  bindPlayer({
    mediaId:    'icmVideo',
    fillId:     'videoFill',
    timeId:     'videoTime',
    ppBtnId:    'videoPPBtn',
    ppIconId:   'videoPPIcon',
    progWrapId: 'videoProgressWrap',
    muteBtnId:  'videoMuteBtn',
    volTrackId: 'videoVolTrack',
    volFillId:  'videoVolFill',
    wrapId:     'videoWrap',
    overlayId:  'videoOverlay',
  });

  /* Bind audio player */
  bindPlayer({
    mediaId:    'icmAudio',
    fillId:     'audioFill',
    timeId:     'audioTime',
    ppBtnId:    'audioPPBtn',
    ppIconId:   'audioPPIcon',
    progWrapId: 'audioProgressWrap',
    muteBtnId:  'audioMuteBtn',
    volTrackId: 'audioVolTrack',
    volFillId:  'audioVolFill',
  });

  /* ── Audio waveform visualisation (decorative) ── */
  (function buildWave() {
    const vis   = document.getElementById('audioVisual');
    if (!vis) return;
    const audio = document.getElementById('icmAudio');
    const COUNT = 60;
    const bars  = [];

    for (let i = 0; i < COUNT; i++) {
      const bar = document.createElement('div');
      bar.className = 'icm-wave-bar';
      /* Deterministic "waveform" heights from a simple seed */
      const h = 12 + Math.abs(Math.sin(i * 0.4) * 38 + Math.cos(i * 0.7) * 22);
      bar.style.height = h + '%';
      vis.appendChild(bar);
      bars.push(bar);
    }

    if (audio) {
      audio.addEventListener('timeupdate', () => {
        if (!audio.duration) return;
        const pct       = audio.currentTime / audio.duration;
        const activeIdx = Math.floor(pct * COUNT);
        bars.forEach((b, i) => b.classList.toggle('active', i <= activeIdx));
      });
    }
  })();
})();