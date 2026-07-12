/**
 * main.js — Application entry point.
 *
 * Imports all modules, wires up event listeners, and boots the app.
 * This is the only <script type="module"> tag the HTML needs.
 */

import { state, COUNTRY_NAMES } from './state.js';
import { payload }            from './payload.js';
import * as api               from './api.js';
import { drawChart, drawScenarioChart, initChartTooltip } from './chart.js';
import { addIncomeRow, rebuildAllIncomeRowDropdowns }     from './income.js';
import {
  ICMSelect,
  initAllCustomSelects,
  observeNewCustomSelects,
  bindGlobalSelectClose,
  initCalendar,
  calShiftMonth,
  calGoToday,
  calSetDate,
  toggleCal,
  stepDep,
  stepField,
  nudge,
} from './widgets.js';
import {
  setStatus,
  showErr,
  onCountryChange,
  setView,
  switchTab,
  setScenView,
  setRunSimRef,
  maybeAutoRun,
  renderAll,
  renderPriceResult,
  renderScenarios,
  renderScenMilestoneTable,
} from './ui.js';

/* ─────────────────────────────────────────────────────────────
   EXPOSE GLOBALS
   The HTML uses inline onclick="…" handlers that reference global
   functions. We attach them to window here so ES modules stay clean
   while the HTML remains unchanged.
───────────────────────────────────────────────────────────── */

window.setView        = (v, btn)  => setView(v, btn);
window.switchTab      = (n, el)   => switchTab(n, el);
window.setScenView    = (v, el)   => setScenView(v, el);
window.toggleCal      = ()        => toggleCal();
window.calShiftMonth  = d         => calShiftMonth(d);
window.calGoToday     = ()        => calGoToday();
window.stepDep        = d         => stepDep(d, maybeAutoRun);
window.stepField      = (id, d, min, max) => stepField(id, d, min, max, maybeAutoRun);
window.nudge          = (id, d)   => nudge(id, d, maybeAutoRun);

/**
 * Sync the country <select> with the server's supportedCountries list.
 *
 * The static HTML ships a conservative 6-country fallback (BE…DK) for the
 * no-server case, but the backend supports more fully-calibrated countries
 * (dedicated tax engine + dedicated profession curves). Rebuilding from
 * /parameters keeps the dropdown automatically in sync as countries are
 * promoted, instead of the HTML silently lagging the backend (as it did
 * when GB/SE/NO/AT/CH became fully supported).
 *
 * The ICMSelect wrapper watches the native select via MutationObserver,
 * so rewriting the options re-renders the branded dropdown too.
 */
function syncCountryOptions(params) {
  const sel  = document.getElementById('country');
  const list = params && Array.isArray(params.supportedCountries) ? params.supportedCountries : null;
  if (!sel || !list || !list.length) return;
  const current = [...sel.options].map(o => o.value);
  if (current.length === list.length && current.every((v, i) => v === list[i])) return;
  const prev = sel.value;
  sel.innerHTML = list
    .map(c => `<option value="${c}"${c === prev ? ' selected' : ''}>${COUNTRY_NAMES[c] || c}</option>`)
    .join('');
  if (!list.includes(prev)) sel.value = list[0];
}

async function loadParametersForCountry(countryCode) {
  try {
    const params = await api.parameters(countryCode);
    state.params = params;
    syncCountryOptions(params);
    rebuildAllIncomeRowDropdowns({ refreshSuggestedAmount: true });
    console.log('[ICM] Parameters loaded:', params);
  } catch (e) {
    console.warn('[ICM] Could not load /parameters for country', countryCode, '— using existing dropdown state');
    rebuildAllIncomeRowDropdowns();
  }
}

window.onCountryChange = async (code) => {
  onCountryChange(code);
  await loadParametersForCountry(code);
  maybeAutoRun();
};

/* ─────────────────────────────────────────────────────────────
   DEPENDANT EVENTS
───────────────────────────────────────────────────────────── */

let _depEventCounter = 0;

function addDependantEvent(opts = {}) {
  _depEventCounter++;
  const depId        = _depEventCounter;
  const container    = document.getElementById('depEventsContainer');
  const defaultAge   = opts.age   != null ? opts.age   : 30;
  const defaultCount = opts.count != null ? opts.count : 1;

  const row = document.createElement('div');
  row.className = 'dep-event-row';
  row.innerHTML = `
    <div>
      <label class="sub-label" for="dep-age-${depId}"
             data-tip="Your age (years) when this change occurs">At Client Age</label>
      <input type="number" class="dep-age-inp" id="dep-age-${depId}"
             value="${defaultAge}" min="0" max="120" step="1" />
    </div>
    <div>
      <label class="sub-label" for="dep-count-${depId}"
             data-tip="New total count of financial dependants&#10;(overrides all previous counts)">Total Dependants</label>
      <input type="number" class="dep-count-inp" id="dep-count-${depId}"
             value="${defaultCount}" min="0" max="20" step="1" />
    </div>
    <button class="dep-event-remove" type="button"
            title="Remove event" aria-label="Remove dependant event">✕</button>
  `;

  row.querySelector('.dep-age-inp').addEventListener('input', maybeAutoRun);
  row.querySelector('.dep-count-inp').addEventListener('input', maybeAutoRun);
  row.querySelector('.dep-event-remove').addEventListener('click', () => {
    row.remove();
    maybeAutoRun();
  });

  container.appendChild(row);
}

/* ─────────────────────────────────────────────────────────────
   EXAMPLE-CLIENT PRESETS
   One click fills the whole form with a story-ready profile and
   runs the simulation. Profiles, numbers, and narratives are
   documented in docs/FRONTEND_GUIDE.md §4 — keep them in sync.
   Rate fields are in PERCENT (form units), not fractions.
───────────────────────────────────────────────────────────── */

const PRESETS = {
  default: {
    // Neutral baseline (2026-07-12): 41, average private-sector employee,
    // debt-free, modest diversified savings. Trajectory rises to ~€281k at
    // retirement then draws down to roughly zero at death — deliberately
    // undramatic so the first thing anyone sees is a life that simply works.
    // Must stay in sync with the value="" defaults in icm_frontend.html.
    birthDate: '1985-07-01', gender: 'Male', dependants: 0,
    income: { type: 'EmployeeSalary', profession: 'Employee Private Sector (aggregate)', amount: 3200, fractionOfTime: 1.0 },
    fields: {
      primaryCurrentBal: 5000, primarySavingsBal: 35000, primaryInvestBal: 60000,
      primaryCreditBal: 0, primaryCreditRate: 3.0, primaryCreditHolders: 1, primaryCreditMonths: 240,
      elsSavingsBal: 0, elsInvestmentBal: 0, elsCreditBal: 0, elsCreditRate: 5.0, elsCreditMonths: 99999,
      projectCredit: 200000, projectOwnFunds: 30000, projectRate: 3.1, projectMonths: 240,
      projectRentFuture: 0, currentMonthlyRent: 0,
    },
    borrowerType: '', projectOn: false,
  },
  john: {
    // 26, Mechanical Engineer, FTB renting €800 — steep curve, sharp rate.
    birthDate: '2000-02-10', gender: 'Male', dependants: 0,
    income: { type: 'EmployeeSalary', profession: 'Mechanical Engineer', amount: 3100, fractionOfTime: 1.0 },
    fields: {
      primaryCurrentBal: 4000, primarySavingsBal: 15000, primaryInvestBal: 0,
      primaryCreditBal: 0, primaryCreditRate: 3.0, primaryCreditHolders: 1, primaryCreditMonths: 87,
      elsSavingsBal: 0, elsInvestmentBal: 0, elsCreditBal: 0, elsCreditRate: 5.0, elsCreditMonths: 99999,
      projectCredit: 250000, projectOwnFunds: 25000, projectRate: 3.1, projectMonths: 300,
      projectRentFuture: 0, currentMonthlyRent: 800,
    },
    borrowerType: 'FTB', projectOn: true,
  },
  patrick: {
    // 58, Warehouse Worker, small buffer — the After curve dives at retirement.
    birthDate: '1968-05-20', gender: 'Male', dependants: 0,
    income: { type: 'EmployeeSalary', profession: 'Warehouse Worker', amount: 2100, fractionOfTime: 1.0 },
    fields: {
      primaryCurrentBal: 1500, primarySavingsBal: 6000, primaryInvestBal: 0,
      primaryCreditBal: 0, primaryCreditRate: 3.0, primaryCreditHolders: 1, primaryCreditMonths: 87,
      elsSavingsBal: 0, elsInvestmentBal: 0, elsCreditBal: 0, elsCreditRate: 5.0, elsCreditMonths: 99999,
      projectCredit: 180000, projectOwnFunds: 15000, projectRate: 3.1, projectMonths: 240,
      projectRentFuture: 0, currentMonthlyRent: 650,
    },
    borrowerType: 'FTB', projectOn: true,
  },
  marie: {
    // 34, Specialist Doctor, 2 dependants, renting €1,200 — whole-relationship client.
    birthDate: '1992-01-15', gender: 'Female', dependants: 2,
    income: { type: 'EmployeeSalary', profession: 'Specialist Doctor', amount: 6800, fractionOfTime: 1.0 },
    fields: {
      primaryCurrentBal: 9000, primarySavingsBal: 40000, primaryInvestBal: 25000,
      primaryCreditBal: 0, primaryCreditRate: 3.0, primaryCreditHolders: 1, primaryCreditMonths: 87,
      elsSavingsBal: 0, elsInvestmentBal: 0, elsCreditBal: 0, elsCreditRate: 5.0, elsCreditMonths: 99999,
      projectCredit: 400000, projectOwnFunds: 80000, projectRate: 3.1, projectMonths: 300,
      projectRentFuture: 0, currentMonthlyRent: 1200,
    },
    borrowerType: 'FTB', projectOn: true,
  },
  karim: {
    // 45, self-employed Accountant, buy-to-let — good for the bank ≠ good for the client.
    birthDate: '1981-03-08', gender: 'Male', dependants: 0,
    income: { type: 'SelfEmployedIncome', profession: 'Accountant', amount: 4200, fractionOfTime: 1.0 },
    fields: {
      primaryCurrentBal: 8000, primarySavingsBal: 30000, primaryInvestBal: 50000,
      primaryCreditBal: 120000, primaryCreditRate: 2.1, primaryCreditHolders: 2, primaryCreditMonths: 120,
      elsSavingsBal: 0, elsInvestmentBal: 0, elsCreditBal: 0, elsCreditRate: 5.0, elsCreditMonths: 99999,
      projectCredit: 220000, projectOwnFunds: 60000, projectRate: 3.4, projectMonths: 240,
      projectRentFuture: 1100, currentMonthlyRent: 0,
    },
    borrowerType: 'BTL', projectOn: true,
  },
};

function applyPreset(p) {
  if (!p) return;

  /* Date of birth — keeps calendar widget state in sync */
  calSetDate(p.birthDate);

  const setVal = (id, v) => {
    const el = document.getElementById(id);
    if (el && v != null) el.value = v;
  };
  /* Selects need a change event so the branded ICMSelect re-syncs its display */
  const setSel = (id, v) => {
    const el = document.getElementById(id);
    if (!el || el.value === (v ?? '')) return;
    el.value = v ?? '';
    el.dispatchEvent(new Event('change', { bubbles: true }));
  };

  setSel('gender', p.gender);
  setVal('dependants', p.dependants);

  /* Clear dependant life events — presets define a flat dependant count */
  document.querySelectorAll('#depEventsContainer .dep-event-row').forEach(r => r.remove());

  /* Income: single stream per preset */
  document.querySelectorAll('#incomeRowsContainer .income-row').forEach(r => r.remove());
  const row = addIncomeRow(p.income, maybeAutoRun);
  const amt = row.querySelector('.income-amount-inp');
  if (amt) {
    amt.value = p.income.amount;
    amt.dataset.userEdited = '1';  // protect from suggested-amount overwrite
  }

  /* Balances, rates (percent), project fields, rent */
  Object.entries(p.fields).forEach(([id, v]) => setVal(id, v));

  setSel('borrowerType', p.borrowerType ?? '');
  setProjectOn(p.projectOn);

  /* Cancel any pending debounced run kicked off by the change events above,
   * then run immediately — presets should feel instant at a demo. */
  clearTimeout(state.debounce);
  runSim();
}

function bindPresetButtons() {
  document.querySelectorAll('.preset-btn').forEach(btn => {
    btn.addEventListener('click', () => applyPreset(PRESETS[btn.dataset.preset]));
  });
}

/* ─────────────────────────────────────────────────────────────
   SIMULATION
───────────────────────────────────────────────────────────── */

async function runSim() {
  showErr('');
  setStatus('run');
  document.getElementById('runBtn').disabled = true;

  try {
    const data = await api.simulate(payload());
    state.result = data;
    renderAll(data);
    setStatus('live');
    document.getElementById('scenarioBtn').disabled = false;
  } catch (e) {
    showErr(
      e.message.includes('fetch') || e.message.includes('connect')
        ? 'Cannot reach server on port 5000. Run: python app.py'
        : e.message
    );
    setStatus('err');
  } finally {
    document.getElementById('runBtn').disabled = false;
  }
}

/* ─────────────────────────────────────────────────────────────
   PRICING
───────────────────────────────────────────────────────────── */

async function runPrice() {
  if (!state.projOn) return;

  const btn     = document.getElementById('priceBtn');
  const callout = document.getElementById('priceCallout');
  btn.disabled  = true;
  btn.classList.add('running');
  btn.textContent = '⬡  COMPUTING…';
  callout.classList.remove('visible', 'err');
  showErr('');
  setStatus('run');

  try {
    const p       = payload();
    p.roe_target  = 0.14;
    const data    = await api.price(p);
    state.priceResult = data;
    renderPriceResult(data);
    setStatus('live');
  } catch (e) {
    document.getElementById('priceCalloutInner').innerHTML =
      `<span style="color:var(--red);font-size:10px">⚠ ${e.message}</span>`;
    callout.classList.add('visible', 'err');
    setStatus('err');
  } finally {
    btn.disabled    = false;
    btn.classList.remove('running');
    btn.textContent = '⬡  FIND OPTIMAL RATE';
    document.getElementById('runBtn').disabled = false;
  }
}

/* ─────────────────────────────────────────────────────────────
   SCENARIOS
───────────────────────────────────────────────────────────── */

async function runScenarios() {
  const btn = document.getElementById('scenarioBtn');
  btn.disabled    = true;
  btn.classList.add('running');
  btn.textContent = '◈  COMPUTING SCENARIOS…';
  showErr('');
  setStatus('run');

  try {
    const data = await api.scenarios(payload());
    state.scenarioResult = data;

    const tabEl = document.getElementById('tab-scenarios');
    if (tabEl) tabEl.style.display = 'inline-block';

    renderScenarios(data);
    setStatus('live');

    if (tabEl) switchTab('scenarios', tabEl);
    requestAnimationFrame(() => {
      if (state.scenarioResult) requestAnimationFrame(() => drawScenarioChart(state.scenarioResult));
    });
  } catch (e) {
    showErr('Scenario analysis failed: ' + e.message);
    setStatus('err');
  } finally {
    btn.disabled    = false;
    btn.classList.remove('running');
    btn.textContent = '◈  SCENARIO ANALYSIS';
  }
}

/* ─────────────────────────────────────────────────────────────
   PROJECT TOGGLE
───────────────────────────────────────────────────────────── */

/** Set the project toggle to a definite state (used by clicks AND presets). */
function setProjectOn(on) {
  state.projOn = !!on;
  document.getElementById('projToggleRow').setAttribute('aria-checked', String(state.projOn));
  document.getElementById('projSw').classList.toggle('on', state.projOn);
  document.getElementById('projCollapse').classList.toggle('open', state.projOn);
  document.getElementById('pricingWrap').style.display = state.projOn ? 'block' : 'none';
  if (!state.projOn) {
    document.getElementById('priceCallout').classList.remove('visible', 'err');
    document.getElementById('hOptRate').textContent = '—';
    state.priceResult = null;
  }
}

function initProjectToggle() {
  document.getElementById('projToggleRow').addEventListener('click', () => {
    setProjectOn(!state.projOn);
    maybeAutoRun();
  });
}

/* ─────────────────────────────────────────────────────────────
   AUTO-RUN BINDINGS
───────────────────────────────────────────────────────────── */

function bindAutoRun() {
  /* Static inputs / selects (dynamic income rows self-register) */
  document.querySelectorAll(
    'input:not(.income-amount-inp):not(.income-frac-inp),' +
    'select:not(.income-type-sel):not(.income-prof-sel)'
  ).forEach(el => {
    el.addEventListener('input',  maybeAutoRun);
    el.addEventListener('change', maybeAutoRun);
  });

  document.getElementById('runBtn').addEventListener('click', runSim);
  document.getElementById('priceBtn').addEventListener('click', runPrice);
  document.getElementById('scenarioBtn').addEventListener('click', runScenarios);
}

/* ─────────────────────────────────────────────────────────────
   TAB KEYBOARD NAVIGATION
───────────────────────────────────────────────────────────── */

function bindTabKeyNav() {
  document.getElementById('tabsRow').addEventListener('keydown', e => {
    const tabs = [...document.getElementById('tabsRow')
      .querySelectorAll('[role=tab]:not([style*="display: none"])')];
    const idx = tabs.indexOf(document.activeElement);
    if (idx < 0) return;
    let newIdx = idx;
    if      (e.key === 'ArrowRight') newIdx = (idx + 1) % tabs.length;
    else if (e.key === 'ArrowLeft')  newIdx = (idx - 1 + tabs.length) % tabs.length;
    else if (e.key === 'Home')       newIdx = 0;
    else if (e.key === 'End')        newIdx = tabs.length - 1;
    else return;
    e.preventDefault();
    tabs[newIdx].focus();
    tabs[newIdx].click();
  });
}

/* ─────────────────────────────────────────────────────────────
   RESIZE
───────────────────────────────────────────────────────────── */

window.addEventListener('resize', () => {
  if (state.result)         drawChart(state.result);
  if (state.scenarioResult) requestAnimationFrame(() => drawScenarioChart(state.scenarioResult));
});

/* ─────────────────────────────────────────────────────────────
   BOOT
───────────────────────────────────────────────────────────── */

(async () => {
  /* Register the runSim reference so maybeAutoRun can call it */
  setRunSimRef(runSim);

  /* Custom select widgets */
  initAllCustomSelects();
  observeNewCustomSelects();
  bindGlobalSelectClose();

  /* Calendar */
  initCalendar(maybeAutoRun);

  /* Chart tooltip */
  initChartTooltip();

  /* Income rows */
  addIncomeRow(
    { type: 'EmployeeSalary', profession: 'Employee Private Sector (aggregate)', amount: 3200, fractionOfTime: 1.0 },
    maybeAutoRun
  );
  document.getElementById('incomeAddBtn').addEventListener('click', () => {
    addIncomeRow({}, maybeAutoRun);
    maybeAutoRun();
  });

  /* Dependant events */
  document.getElementById('depAddBtn').addEventListener('click', () => {
    addDependantEvent();
    maybeAutoRun();
  });

  /* Project toggle */
  initProjectToggle();

  /* Example-client preset buttons */
  bindPresetButtons();

  /* Button / input listeners */
  bindAutoRun();
  bindTabKeyNav();

  /* Load server parameters, then fire the initial simulation */
  try {
    const initialCountry = document.getElementById('country')?.value || 'BE';
    onCountryChange(initialCountry);
    await loadParametersForCountry(initialCountry);
  } catch (e) {
    console.warn('[ICM] Could not load /parameters — using static dropdowns');
    rebuildAllIncomeRowDropdowns();
  }

  setTimeout(runSim, 300);
})();
