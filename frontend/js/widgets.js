/**
 * widgets.js — Custom UI widget components.
 *
 * Contains:
 *   ICMSelect     — fully branded replacement for native <select>
 *   Calendar      — custom date picker widget
 *   Stepper       — branded number stepper helpers
 */

/* ═══════════════════════════════════════════════════════════
   CUSTOM BRANDED SELECT WIDGET
   Replaces all native <select> elements inside .custom-select-wrap
   with a fully ICM-branded dropdown — no browser-native blue.
═══════════════════════════════════════════════════════════ */

export class ICMSelect {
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

    /* Link to associated label if available */
    const labelEl = this.wrap.closest('.fg')?.querySelector('label') ||
                    this.wrap.closest('[class]')?.querySelector('.sub-label');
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

    /* Dropdown list */
    const dropdown = document.createElement('ul');
    dropdown.className = 'cs-dropdown';
    dropdown.setAttribute('role', 'listbox');
    const uid = 'icm-cs-' + Math.random().toString(36).slice(2);
    dropdown.id = uid;
    trigger.setAttribute('aria-controls', uid);

    this.trigger   = trigger;
    this.valueEl   = valueEl;
    this.dropdown  = dropdown;
    this.searchInp = null;

    this.wrap.appendChild(trigger);
    this.wrap.appendChild(dropdown);

    /* Inject search box for searchable selects */
    if (this.select.dataset.searchable) {
      const searchWrap = document.createElement('li');
      searchWrap.className = 'cs-search-wrap';
      searchWrap.setAttribute('role', 'presentation');

      const inp = document.createElement('input');
      inp.type = 'text';
      inp.className = 'cs-search-inp';
      inp.placeholder = 'Filter professions…';
      inp.setAttribute('aria-label', 'Filter options');
      inp.setAttribute('autocomplete', 'off');
      inp.addEventListener('mousedown', e => e.stopPropagation());
      inp.addEventListener('keydown',   e => e.stopPropagation());
      inp.addEventListener('input', () => this._filterOptions(inp.value));

      searchWrap.appendChild(inp);
      dropdown.appendChild(searchWrap);
      this.searchInp = inp;

      const noRes = document.createElement('li');
      noRes.className  = 'cs-no-results';
      noRes.textContent = 'No matching professions';
      noRes.setAttribute('role', 'presentation');
      dropdown.appendChild(noRes);
      this.noResults = noRes;
    }

    this._syncDisplay();
    this._buildOptions();
    this._bindEvents();
  }

  _filterOptions(query) {
    const q = query.trim().toLowerCase();
    let visible = 0;
    this.dropdown.querySelectorAll('.cs-option').forEach(opt => {
      const match = !q || opt.textContent.toLowerCase().includes(q);
      opt.classList.toggle('cs-hidden', !match);
      if (match) visible++;
    });
    this.dropdown.querySelectorAll('.cs-optgroup-label').forEach(lbl => {
      let next = lbl.nextElementSibling;
      let anyVisible = false;
      while (next && !next.classList.contains('cs-optgroup-label') && !next.classList.contains('cs-no-results')) {
        if (!next.classList.contains('cs-hidden')) anyVisible = true;
        next = next.nextElementSibling;
      }
      lbl.classList.toggle('cs-hidden', !anyVisible);
    });
    if (this.noResults) this.noResults.classList.toggle('visible', visible === 0);
  }

  _syncDisplay() {
    const sel = this.select;
    const opt = sel.options[sel.selectedIndex];
    this.valueEl.textContent = opt ? opt.text : '';
  }

  _buildOptions() {
    this.dropdown.innerHTML = '';
    /* Re-inject search/noResults elements if searchable */
    if (this.searchInp) {
      const sw = document.createElement('li');
      sw.className = 'cs-search-wrap';
      sw.setAttribute('role', 'presentation');
      this.searchInp.value = '';
      sw.appendChild(this.searchInp);
      this.dropdown.appendChild(sw);
      this.dropdown.appendChild(this.noResults);
    }

    const sel = this.select;
    let idx = 0;

    const makeOption = (opt) => {
      const currentIdx = idx++;
      const item = document.createElement('li');
      item.className = 'cs-option' + (sel.selectedIndex === currentIdx ? ' selected' : '');
      item.setAttribute('role', 'option');
      item.setAttribute('aria-selected', String(sel.selectedIndex === currentIdx));
      item.id = this.dropdown.id + '-opt-' + currentIdx;
      item.textContent = opt.text;
      item.dataset.value = opt.value;
      item.addEventListener('mousedown', (e) => {
        e.preventDefault();
        sel.value = opt.value;
        sel.dispatchEvent(new Event('change', { bubbles: true }));
        this._syncDisplay();
        this._buildOptions();
        this.close();
      });
      return item;
    };

    Array.from(sel.children).forEach(child => {
      if (child.tagName === 'OPTGROUP') {
        const header = document.createElement('li');
        header.className = 'cs-optgroup-label';
        header.setAttribute('role', 'presentation');
        header.setAttribute('aria-hidden', 'true');
        header.textContent = child.label;
        this.dropdown.appendChild(header);
        Array.from(child.children).forEach(opt => this.dropdown.appendChild(makeOption(opt)));
      } else if (child.tagName === 'OPTION') {
        this.dropdown.appendChild(makeOption(child));
      }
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
    if (this.searchInp) {
      this.searchInp.value = '';
      this._filterOptions('');
      setTimeout(() => this.searchInp.focus(), 30);
    }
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

    /* Mirror external changes to the native select */
    const mo = new MutationObserver(() => {
      this._buildOptions();
      this._syncDisplay();
    });
    mo.observe(this.select, { childList: true });

    this.select.addEventListener('change', () => {
      this._syncDisplay();
      this._buildOptions();
    });
  }
}

/**
 * Upgrade every .custom-select-wrap > select that exists right now.
 */
export function initAllCustomSelects() {
  document.querySelectorAll('.custom-select-wrap select').forEach(sel => new ICMSelect(sel));
}

/**
 * Watch for dynamically added .custom-select-wrap elements (income rows)
 * and auto-upgrade them.
 */
export function observeNewCustomSelects() {
  const obs = new MutationObserver((mutations) => {
    mutations.forEach(m => {
      m.addedNodes.forEach(node => {
        if (node.nodeType !== 1) return;
        node.querySelectorAll('.custom-select-wrap select').forEach(sel => new ICMSelect(sel));
      });
    });
  });
  obs.observe(document.body, { childList: true, subtree: true });
}

/**
 * Close all open custom dropdowns when clicking outside.
 */
export function bindGlobalSelectClose() {
  document.addEventListener('click', () => {
    document.querySelectorAll('.cs-dropdown.open').forEach(d => {
      d.classList.remove('open');
      const prev = d.previousElementSibling;
      if (prev) { prev.classList.remove('open'); prev.setAttribute('aria-expanded', 'false'); }
    });
  });
}

/* ═══════════════════════════════════════════════════════════
   CUSTOM CALENDAR WIDGET
═══════════════════════════════════════════════════════════ */

const MONTHS = [
  'January','February','March','April','May','June',
  'July','August','September','October','November','December',
];

let _calDate     = new Date(1985, 6, 1);
let _calOpen     = false;
let _calSelected = new Date(1985, 6, 1);

/** Format a Date as ISO string "YYYY-MM-DD". */
function _isoStr(d) {
  const y   = d.getFullYear();
  const m   = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

/** Format a Date as "DD Mon YYYY". */
function _displayStr(d) {
  return `${String(d.getDate()).padStart(2, '0')} ${MONTHS[d.getMonth()].slice(0, 3)} ${d.getFullYear()}`;
}

/** (Re)render the calendar grid. */
export function renderCal() {
  const label   = document.getElementById('calMonthLabel');
  const daysEl  = document.getElementById('calDays');
  const yearInp = document.getElementById('calYearInp');
  if (!label || !daysEl) return;
  label.textContent = `${MONTHS[_calDate.getMonth()]} ${_calDate.getFullYear()}`;
  yearInp.value = _calDate.getFullYear();

  const y = _calDate.getFullYear(), m = _calDate.getMonth();
  const first = new Date(y, m, 1);
  let startDow = first.getDay();
  startDow = (startDow === 0) ? 6 : startDow - 1; // Monday-first
  const daysInMonth = new Date(y, m + 1, 0).getDate();
  const daysInPrev  = new Date(y, m, 0).getDate();
  const today       = new Date();
  const MIN_YEAR    = 1940;
  // M39 fix: compute max birth year dynamically from the birthDate input's data-max-age
  // so the calendar automatically stays correct each year without hardcoded constants.
  const ageOfStart  = parseInt(document.getElementById('birthDate')?.dataset?.maxAge ?? '25', 10);
  const MAX_YEAR    = today.getFullYear() - ageOfStart;

  let html = '';
  for (let d = startDow; d > 0; d--) {
    const day = daysInPrev - d + 1;
    html += `<div class="cal-day other-month disabled">${day}</div>`;
  }
  for (let d = 1; d <= daysInMonth; d++) {
    const date = new Date(y, m, d);
    let cls = 'cal-day';
    if (date.toDateString() === today.toDateString()) cls += ' today';
    if (_calSelected && date.toDateString() === _calSelected.toDateString()) cls += ' selected';
    if (y < MIN_YEAR || y > MAX_YEAR) cls += ' disabled';
    html += `<div class="${cls}" role="button" tabindex="0"
      onclick="window._calSelectDay(${y},${m},${d})"
      onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();window._calSelectDay(${y},${m},${d})}"
      aria-label="${d} ${MONTHS[m]} ${y}">${d}</div>`;
  }
  const total    = startDow + daysInMonth;
  const nextDays = total % 7 === 0 ? 0 : 7 - (total % 7);
  for (let d = 1; d <= nextDays; d++) {
    html += `<div class="cal-day other-month disabled">${d}</div>`;
  }
  daysEl.innerHTML = html;
}

/**
 * Select a day in the calendar.
 * @param {number}   y         Year
 * @param {number}   m         Month (0-based)
 * @param {number}   d         Day
 * @param {Function} onChangeCb  Called after selection (for auto-run)
 */
export function calSelectDay(y, m, d, onChangeCb = () => {}) {
  _calSelected = new Date(y, m, d);
  const iso    = _isoStr(_calSelected);
  const inp    = document.getElementById('birthDate');
  inp.value    = iso;
  inp.dispatchEvent(new Event('change', { bubbles: true }));
  document.getElementById('calDisplayText').textContent = _displayStr(_calSelected);
  document.getElementById('calDisplay').classList.add('focused');
  renderCal();
  closeCal();
  onChangeCb();
}

export function toggleCal() { _calOpen ? closeCal() : openCal(); }

function openCal() {
  _calOpen = true;
  document.getElementById('calPopup').classList.add('open');
  document.getElementById('calDisplay').classList.add('focused');
  _calDate = new Date(_calSelected.getFullYear(), _calSelected.getMonth(), 1);
  renderCal();
}

function closeCal() {
  _calOpen = false;
  document.getElementById('calPopup').classList.remove('open');
  document.getElementById('calDisplay').classList.remove('focused');
}

export function calShiftMonth(delta) {
  _calDate.setMonth(_calDate.getMonth() + delta);
  renderCal();
}

export function calGoToday() {
  const t  = new Date();
  _calDate = new Date(t.getFullYear(), t.getMonth(), 1);
  renderCal();
}

/**
 * Programmatically set the selected date from an ISO "YYYY-MM-DD" string.
 * Keeps the calendar's internal state, the hidden #birthDate input, and the
 * visible display text in sync. Used by the example-client presets.
 * Dispatches no events — callers decide when to trigger a run.
 */
export function calSetDate(iso) {
  const parts = (iso || '').split('-').map(Number);
  if (parts.length !== 3 || parts.some(isNaN)) return;
  _calSelected = new Date(parts[0], parts[1] - 1, parts[2]);
  _calDate     = new Date(parts[0], parts[1] - 1, 1);
  const inp = document.getElementById('birthDate');
  if (inp) inp.value = iso;
  const txt = document.getElementById('calDisplayText');
  if (txt) txt.textContent = _displayStr(_calSelected);
  renderCal();
}

/**
 * Initialise the calendar widget.
 * @param {Function} onChangeCb  Called after a date is selected (for auto-run)
 */
export function initCalendar(onChangeCb = () => {}) {
  /* Expose calSelectDay to onclick attributes in dynamically rendered grid */
  window._calSelectDay = (y, m, d) => calSelectDay(y, m, d, onChangeCb);

  // M39 fix: set the <input type="date"> max and the year-number-input max
  // dynamically so they stay correct each year without hardcoded dates.
  const birthDateInp = document.getElementById('birthDate');
  const ageOfStart   = parseInt(birthDateInp?.dataset?.maxAge ?? '25', 10);
  const maxBirthDate = new Date();
  maxBirthDate.setFullYear(maxBirthDate.getFullYear() - ageOfStart);
  const maxISO       = maxBirthDate.toISOString().slice(0, 10);
  const maxYear      = maxBirthDate.getFullYear();
  if (birthDateInp) birthDateInp.setAttribute('max', maxISO);

  const yi = document.getElementById('calYearInp');
  if (yi) {
    yi.max = String(maxYear);
    yi.addEventListener('change', () => {
      const y = parseInt(yi.value, 10);
      if (y >= 1940 && y <= maxYear) { _calDate.setFullYear(y); renderCal(); }
    });
  }

  const displayText = document.getElementById('calDisplayText');
  if (displayText) displayText.textContent = _displayStr(_calSelected);
  renderCal();

  /* Close on outside click */
  document.addEventListener('click', e => {
    const wrap = document.getElementById('calWrap');
    if (wrap && !wrap.contains(e.target)) closeCal();
  });
}

/* ═══════════════════════════════════════════════════════════
   STEPPER HELPERS
═══════════════════════════════════════════════════════════ */

/**
 * Step the dependants field by delta, clamped to 0–10.
 * @param {number}   delta       +1 or -1
 * @param {Function} onChangeCb  Called after change
 */
export function stepDep(delta, onChangeCb = () => {}) {
  const inp = document.getElementById('dependants');
  const val = Math.max(0, Math.min(10, (parseInt(inp.value, 10) || 0) + delta));
  inp.value  = val;
  onChangeCb();
}

/**
 * Step any named field by delta, clamped to [min, max].
 * @param {string}   id          Input element id
 * @param {number}   delta       Step amount
 * @param {number}   min
 * @param {number}   max
 * @param {Function} onChangeCb  Called after change
 */
export function stepField(id, delta, min, max, onChangeCb = () => {}) {
  const inp = document.getElementById(id);
  if (!inp) return;
  const val  = Math.max(min, Math.min(max, (parseInt(inp.value, 10) || min) + delta));
  inp.value  = val;
  onChangeCb();
}

/**
 * Nudge a named global input by delta, respecting its step / min / max.
 * @param {string}   id          Input element id
 * @param {number}   delta       Amount to add
 * @param {Function} onChangeCb  Called after change
 */
export function nudge(id, delta, onChangeCb = () => {}) {
  const inp = document.getElementById(id);
  if (!inp) return;
  const step   = parseFloat(inp.step)  || 1;
  const min    = inp.min !== '' ? parseFloat(inp.min)  : -Infinity;
  const max    = inp.max !== '' ? parseFloat(inp.max)  :  Infinity;
  const cur    = parseFloat(inp.value) || 0;
  const places = (step.toString().split('.')[1] || '').length;
  const next   = Math.max(min, Math.min(max, parseFloat((cur + delta).toFixed(places))));
  inp.value    = next;
  inp.dispatchEvent(new Event('input', { bubbles: true }));
  onChangeCb();
}