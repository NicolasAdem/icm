/**
 * income.js — Dynamic multi-stream income row management.
 *
 * Responsible for:
 *  - Adding / removing income rows
 *  - Building dropdown option HTML from server parameters or static fallback
 *  - Wiring up typeahead, change listeners, and remove buttons
 *  - Renumbering rows after add/remove
 */

import {
  state,
  PROFESSIONAL_TYPES,
  INCOME_TYPE_LABELS,
  INCOME_TYPES_ORDER,
  STATIC_PROFESSIONS,
} from './state.js';

/* ─────────────────────────────────────────────────────────────
   HELPERS
───────────────────────────────────────────────────────────── */

let _incomeRowCounter = 0;
const _CURVE_TYPE_KEYS = new Set(['EMPLOYEESALARY', 'SELFEMPLOYEDINCOME', 'CIVILSERVANT']);

/**
 * Convert ALL CAPS profession names to Title Case for display.
 * e.g. "EMPLOYEE PRIVATE SECTOR" → "Employee Private Sector"
 */
function _toTitleCase(str) {
  return str.toLowerCase().replace(/(?:^|\s)\S/g, c => c.toUpperCase());
}

function _normaliseIncomeType(type) {
  return (type || '').toString().toUpperCase().replace(/\s+/g, '');
}

function _availableProfessions(typeName = null) {
  const all = (state.params && state.params.professions && state.params.professions.length)
    ? state.params.professions
    : STATIC_PROFESSIONS.map(name => ({ name, incomeAtStart: null, employmentType: null }));

  const typeKey = _normaliseIncomeType(typeName);
  if (!_CURVE_TYPE_KEYS.has(typeKey)) return all;

  const filtered = all.filter(prof => _normaliseIncomeType(prof.employmentType) === typeKey);
  return filtered.length ? filtered : all;
}

function _findProfession(name) {
  return _availableProfessions().find(prof => prof.name === name) || null;
}

function _defaultProfessionName(typeName = null) {
  return _availableProfessions(typeName)[0]?.name || 'EMPLOYEE PRIVATE SECTOR';
}

function _shouldRefreshSuggestedAmount(input) {
  return input && input.dataset.userEdited !== '1';
}

function _syncSuggestedAmount(row, professionName) {
  const amtInput = row.querySelector('.income-amount-inp');
  const prof = _findProfession(professionName);
  if (!amtInput || !prof || prof.incomeAtStart == null || !_shouldRefreshSuggestedAmount(amtInput)) {
    return;
  }
  amtInput.value = prof.incomeAtStart;
  amtInput.dataset.userEdited = '0';
}

function _ensureValidProfessionSelection(row, { refreshSuggestedAmount = false } = {}) {
  const typeSel = row.querySelector('.income-type-sel');
  const profSel = row.querySelector('.income-prof-sel');
  const profInp = row.querySelector('.income-prof-ta');
  if (!typeSel || !profSel || !profInp) return;

  if (!PROFESSIONAL_TYPES.has(typeSel.value)) {
    profInp.value = _toTitleCase(profSel.value || _defaultProfessionName(typeSel.value));
    return;
  }

  const professionNames = _availableProfessions(typeSel.value).map(prof => prof.name);
  const previousProfession = profSel.value;
  const nextProfession = professionNames.includes(previousProfession)
    ? previousProfession
    : _defaultProfessionName(typeSel.value);

  profSel.value = nextProfession;
  profInp.value = _toTitleCase(nextProfession);

  if (refreshSuggestedAmount || nextProfession !== previousProfession) {
    _syncSuggestedAmount(row, nextProfession);
  }
}

/**
 * Build the innerHTML for an income-type <select>.
 * Available types come from server parameters, falling back to hard-coded order.
 */
function _incomeTypeOptionsHTML(selectedType) {
  let types = INCOME_TYPES_ORDER;
  if (state.params && state.params.incomeTypes && state.params.incomeTypes.length) {
    const serverNames = state.params.incomeTypes.map(i => i.name).filter(n => n !== 'RentFuture');
    const ordered = INCOME_TYPES_ORDER.filter(n => serverNames.includes(n));
    const extras  = serverNames.filter(n => !INCOME_TYPES_ORDER.includes(n));
    types = [...ordered, ...extras];
  }
  const sel = selectedType || 'EmployeeSalary';
  return types.map(name => {
    const label = INCOME_TYPE_LABELS[name] || name;
    return `<option value="${name}"${name === sel ? ' selected' : ''}>${label}</option>`;
  }).join('');
}

/**
 * Rebuild all income row dropdowns — called after /parameters loads.
 */
export function rebuildAllIncomeRowDropdowns(options = {}) {
  document.querySelectorAll('.income-row').forEach(row => {
    const typeSel = row.querySelector('.income-type-sel');
    const profSel = row.querySelector('.income-prof-sel');
    if (!typeSel || !profSel) return;
    const curType = typeSel.value;
    typeSel.innerHTML = _incomeTypeOptionsHTML(curType);
    _ensureValidProfessionSelection(row, options);
    _buildTypeaheadList(row);
    _updateRowProfVisibility(row);
  });
}

/**
 * Build the <ul> option items inside a profession typeahead.
 */
function _buildTypeaheadList(row) {
  const list   = row.querySelector('.prof-ta-list');
  const hidden = row.querySelector('.income-prof-sel');
  const typeSel = row.querySelector('.income-type-sel');
  if (!list || !hidden) return;
  const profs = _availableProfessions(typeSel?.value).map(prof => prof.name);
  list.querySelectorAll('.prof-ta-item').forEach(li => li.remove());
  profs.forEach(name => {
    const li = document.createElement('li');
    li.className  = 'prof-ta-item' + (name === hidden.value ? ' ta-selected' : '');
    li.setAttribute('role', 'option');
    li.dataset.val = name;
    li.textContent = _toTitleCase(name);
    list.insertBefore(li, list.querySelector('.prof-ta-none') || null);
  });
}

/**
 * Wire up the profession typeahead inside an income row.
 */
function _initProfTypeahead(row) {
  const inp    = row.querySelector('.income-prof-ta');
  const hidden = row.querySelector('.income-prof-sel');
  const list   = row.querySelector('.prof-ta-list');
  const wrap   = row.querySelector('.prof-typeahead');
  if (!inp || !hidden || !list || !wrap) return;

  _buildTypeaheadList(row);

  let focusIdx = -1;

  function openList(filterVal) {
    const q = (filterVal || '').trim().toLowerCase();
    let visible = 0;
    list.querySelectorAll('.prof-ta-item').forEach(li => {
      const show = !q || li.textContent.toLowerCase().includes(q);
      li.style.display = show ? '' : 'none';
      if (show) visible++;
    });
    let none = list.querySelector('.prof-ta-none');
    if (visible === 0) {
      if (!none) {
        none = document.createElement('li');
        none.className  = 'prof-ta-none';
        none.textContent = 'No matching professions';
        list.appendChild(none);
      }
      none.style.display = '';
    } else if (none) { none.style.display = 'none'; }
    focusIdx = -1;
    list.classList.add('open');
  }

  function closeList(restore) {
    list.classList.remove('open');
    if (restore) inp.value = _toTitleCase(hidden.value);
    focusIdx = -1;
  }

  function selectItem(val, text) {
    hidden.value = val;
    inp.value    = text;
    list.querySelectorAll('.prof-ta-item').forEach(li => {
      li.classList.toggle('ta-selected', li.dataset.val === val);
    });
    closeList(false);
    hidden.dispatchEvent(new Event('change'));
  }

  function moveFocus(delta) {
    const items = [...list.querySelectorAll('.prof-ta-item:not([style*="none"])')];
    if (!items.length) return;
    focusIdx = Math.max(0, Math.min(items.length - 1, focusIdx + delta));
    items.forEach((li, i) => li.classList.toggle('ta-focused', i === focusIdx));
    items[focusIdx]?.scrollIntoView({ block: 'nearest' });
  }

  inp.addEventListener('focus', () => openList(null));
  inp.addEventListener('click', () => {
    const q = inp.value === _toTitleCase(hidden.value) ? '' : inp.value;
    openList(q);
  });
  inp.addEventListener('input', () => { openList(inp.value); focusIdx = -1; });
  inp.addEventListener('keydown', e => {
    if (!list.classList.contains('open')) {
      if (e.key === 'ArrowDown' || e.key === 'Enter') openList(null);
      return;
    }
    if      (e.key === 'ArrowDown')  { e.preventDefault(); moveFocus(1); }
    else if (e.key === 'ArrowUp')    { e.preventDefault(); moveFocus(-1); }
    else if (e.key === 'Enter') {
      e.preventDefault();
      const items = [...list.querySelectorAll('.prof-ta-item:not([style*="none"])')];
      const target = focusIdx >= 0 ? items[focusIdx] : items[0];
      if (target) selectItem(target.dataset.val, target.textContent);
    }
    else if (e.key === 'Escape') closeList(true);
    else if (e.key === 'Tab')    closeList(true);
  });
  list.addEventListener('mousedown', e => {
    const li = e.target.closest('.prof-ta-item');
    if (li) { e.preventDefault(); selectItem(li.dataset.val, li.textContent); }
  });
  document.addEventListener('click', e => {
    if (!wrap.contains(e.target)) closeList(true);
  }, true);
}

/**
 * Show / hide profession selector depending on whether the current income
 * type is in the PROFESSIONAL_TYPES set.
 */
function _updateRowProfVisibility(row) {
  const typeSel = row.querySelector('.income-type-sel');
  if (!typeSel) return;
  const isPro = PROFESSIONAL_TYPES.has(typeSel.value);
  row.classList.toggle('no-prof', !isPro);
}

function _syncTypeFromProfession(row, professionName) {
  const typeSel = row.querySelector('.income-type-sel');
  const prof = _findProfession(professionName);
  const targetType = prof?.employmentType;
  if (!typeSel || !_CURVE_TYPE_KEYS.has(_normaliseIncomeType(targetType))) return;
  if (_normaliseIncomeType(typeSel.value) === _normaliseIncomeType(targetType)) return;
  typeSel.value = targetType === 'EMPLOYEESALARY'
    ? 'EmployeeSalary'
    : targetType === 'SELFEMPLOYEDINCOME'
      ? 'SelfEmployedIncome'
      : 'CivilServant';
}

/**
 * Suggest a default income amount when profession changes within a row.
 */
function _onProfessionChange(row) {
  const profSel  = row.querySelector('.income-prof-sel');
  if (!profSel) return;
  _syncTypeFromProfession(row, profSel.value);
  _buildTypeaheadList(row);
  _updateRowProfVisibility(row);
  _syncSuggestedAmount(row, profSel.value);
}

/**
 * Renumber the "Stream #N" labels after add / remove.
 */
function _renumberIncomeRows() {
  document.querySelectorAll('.income-row').forEach((row, idx) => {
    const lbl = row.querySelector('.income-row-idx');
    if (lbl) lbl.textContent = `Stream #${idx + 1}`;
  });
}

/* ─────────────────────────────────────────────────────────────
   PUBLIC API
───────────────────────────────────────────────────────────── */

/**
 * Add one income row to the dynamic list.
 *
 * @param {Object}   opts              Optional defaults
 * @param {string}   opts.type         Income type key
 * @param {string}   opts.profession   Profession name
 * @param {number}   opts.amount       Monthly amount in euros
 * @param {number}   opts.fractionOfTime  Part-time factor (0–1)
 * @param {Function} onChangeCb        Callback fired on any change (for auto-run)
 * @returns {HTMLElement}  The created row element
 */
export function addIncomeRow(opts = {}, onChangeCb = () => {}) {
  _incomeRowCounter++;
  const id = _incomeRowCounter;

  const container     = document.getElementById('incomeRowsContainer');
  const defaultType   = opts.type            || 'EmployeeSalary';
  const defaultProf   = opts.profession      || 'EMPLOYEE PRIVATE SECTOR';
  const defaultAmount = opts.amount     != null ? opts.amount          : 2500;
  const defaultFrac   = opts.fractionOfTime != null ? opts.fractionOfTime : 1.0;

  const row = document.createElement('div');
  row.className    = 'income-row';
  row.dataset.rowId = id;

  const spinSvgUp = `<svg aria-hidden="true" focusable="false" viewBox="0 0 7 7"><path d="M3.5 1.5L6 5H1z" fill="currentColor"/></svg>`;
  const spinSvgDn = `<svg aria-hidden="true" focusable="false" viewBox="0 0 7 7"><path d="M3.5 5.5L1 2H6z" fill="currentColor"/></svg>`;

  row.innerHTML = `
    <div class="income-row-head">
      <span class="income-row-idx">Stream #${document.querySelectorAll('.income-row').length + 1}</span>
      <button class="income-remove-btn" type="button" title="Remove this income stream"
              aria-label="Remove income stream ${document.querySelectorAll('.income-row').length + 1}">✕ Remove</button>
    </div>
    <div class="income-type-prof">
      <div>
        <label class="sub-label" for="income-type-${id}">Type</label>
        <div class="custom-select-wrap">
          <select class="income-type-sel" id="income-type-${id}">${_incomeTypeOptionsHTML(defaultType)}</select>
        </div>
      </div>
      <div class="prof-wrap">
        <label class="sub-label" for="income-ta-${id}">Profession</label>
        <div class="prof-typeahead">
          <input type="text" class="prof-ta-input income-prof-ta" id="income-ta-${id}"
                 autocomplete="off" spellcheck="false" placeholder="Type to search…"
                 value="${_toTitleCase(defaultProf)}" />
          <span class="prof-ta-arrow" aria-hidden="true">▾</span>
          <ul class="prof-ta-list" role="listbox" aria-label="Professions"></ul>
          <input type="hidden" class="income-prof-sel" id="income-prof-${id}" value="${defaultProf}" />
        </div>
      </div>
    </div>
    <div class="income-amt-frac">
      <div>
        <label class="sub-label" for="income-amt-${id}" data-tip="Professional income curves scale from the declared career-start income.&#10;Enter today's amount only for non-curve or non-professional income streams.">Monthly at career start</label>
        <div class="num-wrap">
          <input type="number" class="income-amount-inp" id="income-amt-${id}"
                 value="${defaultAmount}" min="0" step="50" />
          <div class="num-spin" role="group" aria-label="Adjust monthly income">
            <button class="num-spin-up" type="button" aria-label="Increase by 50"
                    data-nudge-row="50">${spinSvgUp}</button>
            <button class="num-spin-dn" type="button" aria-label="Decrease by 50"
                    data-nudge-row="-50">${spinSvgDn}</button>
          </div>
        </div>
      </div>
      <div>
        <label class="sub-label" for="income-frac-${id}"
               data-tip="Part-time factor: 1.0 = full-time&#10;0.8 = 4 days/week, 0.5 = half-time">Part-time ×</label>
        <div class="num-wrap">
          <input type="number" class="income-frac-inp" id="income-frac-${id}"
                 value="${defaultFrac}" min="0.1" max="1.0" step="0.1" />
          <div class="num-spin" role="group" aria-label="Adjust part-time factor">
            <button class="num-spin-up" type="button" aria-label="Increase by 0.1"
                    data-nudge-row="0.1">${spinSvgUp}</button>
            <button class="num-spin-dn" type="button" aria-label="Decrease by 0.1"
                    data-nudge-row="-0.1">${spinSvgDn}</button>
          </div>
        </div>
      </div>
    </div>
  `;

  container.appendChild(row);
  _initProfTypeahead(row);

  /* ── Wire inline num-spin buttons ── */
  row.querySelectorAll('[data-nudge-row]').forEach(btn => {
    btn.addEventListener('click', () => {
      const delta = parseFloat(btn.dataset.nudgeRow);
      const wrap  = btn.closest('.num-wrap');
      if (!wrap) return;
      const inp   = wrap.querySelector('input[type=number]');
      if (!inp) return;
      const step   = parseFloat(inp.step)  || 1;
      const min    = inp.min !== '' ? parseFloat(inp.min) : -Infinity;
      const max    = inp.max !== '' ? parseFloat(inp.max) :  Infinity;
      const cur    = parseFloat(inp.value) || 0;
      const places = (step.toString().split('.')[1] || '').length;
      const next   = Math.max(min, Math.min(max, parseFloat((cur + delta).toFixed(places))));
      inp.value    = next;
      inp.dispatchEvent(new Event('input', { bubbles: true }));
      onChangeCb();
    });
  });

  /* ── Type change: show/hide profession, auto-run ── */
  row.querySelector('.income-type-sel').addEventListener('change', () => {
    _ensureValidProfessionSelection(row);
    _buildTypeaheadList(row);
    _updateRowProfVisibility(row);
    onChangeCb();
  });

  /* ── Profession change: suggest amount ── */
  row.querySelector('.income-prof-sel').addEventListener('change', () => {
    _onProfessionChange(row);
    onChangeCb();
  });

  /* ── Amount / fraction changes: auto-run ── */
  row.querySelector('.income-amount-inp').addEventListener('input', e => {
    e.target.dataset.userEdited = '1';
    onChangeCb();
  });
  row.querySelector('.income-frac-inp').addEventListener('input', onChangeCb);

  /* ── Remove button ── */
  row.querySelector('.income-remove-btn').addEventListener('click', () => {
    if (document.querySelectorAll('.income-row').length <= 1) {
      row.style.boxShadow = '0 0 0 1px var(--red) inset';
      setTimeout(() => { row.style.boxShadow = ''; }, 800);
      return;
    }
    row.remove();
    _renumberIncomeRows();
    onChangeCb();
  });

  _updateRowProfVisibility(row);
  _renumberIncomeRows();
  return row;
}

