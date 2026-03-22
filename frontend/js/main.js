/**
 * main.js — Application entry point.
 *
 * Imports all modules, wires up event listeners, and boots the app.
 * This is the only <script type="module"> tag the HTML needs.
 */

import { state }              from './state.js';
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
window.onCountryChange= (code)    => { onCountryChange(code); maybeAutoRun(); };
window.toggleCal      = ()        => toggleCal();
window.calShiftMonth  = d         => calShiftMonth(d);
window.calGoToday     = ()        => calGoToday();
window.stepDep        = d         => stepDep(d, maybeAutoRun);
window.stepField      = (id, d, min, max) => stepField(id, d, min, max, maybeAutoRun);
window.nudge          = (id, d)   => nudge(id, d, maybeAutoRun);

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
    document.getElementById('reportBtn').disabled   = false;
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
   PDF REPORT DOWNLOAD
───────────────────────────────────────────────────────────── */

async function downloadReport() {
  const btn = document.getElementById('reportBtn');
  if (btn.disabled) return;

  if (!state.result) {
    showErr('Run the simulation first before downloading the report.');
    return;
  }

  btn.disabled    = true;
  btn.classList.add('running');
  btn.textContent = '⏳  GENERATING REPORT…';

  try {
    const blob  = await api.report(payload());
    const url   = URL.createObjectURL(blob);
    const a     = document.createElement('a');
    const today = new Date().toISOString().slice(0, 10);
    a.href      = url;
    a.download  = `ICM_Report_${today}.pdf`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    showErr('');
  } catch (e) {
    const msg = (e.message || '').includes('fetch') || (e.message || '').includes('connect')
      ? 'Cannot reach server on port 5000. Run: python app.py'
      : (e.message || 'Report generation failed');
    showErr(msg);
  } finally {
    btn.disabled    = false;
    btn.classList.remove('running');
    btn.textContent = '⬇  DOWNLOAD PDF REPORT';
  }
}

/* ─────────────────────────────────────────────────────────────
   PROJECT TOGGLE
───────────────────────────────────────────────────────────── */

function initProjectToggle() {
  document.getElementById('projToggleRow').addEventListener('click', () => {
    state.projOn = !state.projOn;
    document.getElementById('projToggleRow').setAttribute('aria-checked', String(state.projOn));
    document.getElementById('projSw').classList.toggle('on', state.projOn);
    document.getElementById('projCollapse').classList.toggle('open', state.projOn);
    document.getElementById('pricingWrap').style.display = state.projOn ? 'block' : 'none';
    if (!state.projOn) {
      document.getElementById('priceCallout').classList.remove('visible', 'err');
      document.getElementById('hOptRate').textContent = '—';
      state.priceResult = null;
    }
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
  document.getElementById('reportBtn').addEventListener('click', downloadReport);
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
    { type: 'EmployeeSalary', profession: 'EMPLOYEE PRIVATE SECTOR', amount: 2500, fractionOfTime: 1.0 },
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

  /* Button / input listeners */
  bindAutoRun();
  bindTabKeyNav();

  /* Load server parameters, then fire the initial simulation */
  try {
    const params = await api.parameters();
    state.params = params;
    rebuildAllIncomeRowDropdowns();
    console.log('[ICM] Parameters loaded:', params);
  } catch (e) {
    console.warn('[ICM] Could not load /parameters — using static dropdowns');
    rebuildAllIncomeRowDropdowns();
  }

  setTimeout(runSim, 300);
})();