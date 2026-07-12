/**
 * ui.js — All DOM rendering and UI update functions.
 *
 * Responsible for:
 *  - renderAll(data)             — top-level render after a simulation
 *  - renderPriceResult(data)     — pricing callout
 *  - renderScenarios(data)       — scenario pane
 *  - setView / switchTab         — chart view and tab switching
 *  - showErr / setStatus         — error display
 *  - onCountryChange             — country note logic
 *  - maybeAutoRun (exported ref) — debounced auto-run trigger
 */

import { state, COUNTRIES_WITH_ENGINE, COUNTRIES_WITH_CURVES, COUNTRY_NAMES } from './state.js';
import { fmtK, fmtEuro, fmtScore } from './format.js';
import { drawChart, drawScenarioChart } from './chart.js';

/* ─────────────────────────────────────────────────────────────
   STATUS & ERROR
───────────────────────────────────────────────────────────── */

/** Status indicator removed — kept as no-op for compatibility. */
export function setStatus(_s) {}

/** Show or clear the error box. */
export function showErr(msg) {
  const b = document.getElementById('errBox');
  b.style.display = msg ? 'block' : 'none';
  b.textContent   = msg || '';
}

/* ─────────────────────────────────────────────────────────────
   COUNTRY NOTE
───────────────────────────────────────────────────────────── */

export function onCountryChange(code) {
  const note = document.getElementById('countryProxyNote');
  if (!note) return;
  if (!code || code === 'BE') {
    note.style.display = 'none';
    note.textContent   = '';
    return;
  }
  const name      = COUNTRY_NAMES[code] || code;
  const hasEngine = COUNTRIES_WITH_ENGINE.has(code);
  const hasCurves = COUNTRIES_WITH_CURVES.has(code);
  let msg;
  if (hasEngine && hasCurves) {
    msg = `${name} — dedicated tax engine active · country-specific parameters loaded.`;
  } else if (hasEngine) {
    msg = `${name} — dedicated tax engine active · shared profession parameters still in use.`;
  } else {
    msg = `${name} — Belgian tax engine used as proxy · shared profession parameters still in use.`;
  }
  note.style.display = 'block';
  note.textContent   = msg;
}

/* ─────────────────────────────────────────────────────────────
   CHART VIEW TOGGLE
───────────────────────────────────────────────────────────── */

export function setView(v, btn) {
  state.view = v;
  document.querySelectorAll('.ctrl-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  if (state.result) drawChart(state.result);
}

/* ─────────────────────────────────────────────────────────────
   TAB SWITCHING
───────────────────────────────────────────────────────────── */

export function switchTab(name, el) {
  document.querySelectorAll('.tab').forEach(t => {
    t.classList.remove('active');
    t.setAttribute('aria-selected', 'false');
    t.setAttribute('tabindex', '-1');
  });
  el.classList.add('active');
  el.setAttribute('aria-selected', 'true');
  el.setAttribute('tabindex', '0');
  document.querySelectorAll('.table-pane').forEach(p => {
    p.style.display = 'none';
    p.classList.remove('active');
  });
  const pane = document.getElementById('pane-' + name);
  if (pane) { pane.style.display = 'block'; pane.classList.add('active'); }
}

/* ─────────────────────────────────────────────────────────────
   AUTO-RUN (debounced)
───────────────────────────────────────────────────────────── */

/**
 * Trigger a debounced simulation run.
 * The actual runSim function is passed in from main.js to avoid circular deps.
 */
let _runSimRef = null;
export function setRunSimRef(fn) { _runSimRef = fn; }

export function maybeAutoRun() {
  clearTimeout(state.debounce);
  state.debounce = setTimeout(() => { if (_runSimRef) _runSimRef(); }, 750);
}

/* ─────────────────────────────────────────────────────────────
   SCENARIO VIEW TOGGLE
───────────────────────────────────────────────────────────── */

export function setScenView(v, el) {
  state.scenView = v;
  document.querySelectorAll('.scenario-toggle-btn').forEach(b => b.classList.remove('active'));
  el.classList.add('active');
  if (state.scenarioResult) requestAnimationFrame(() => drawScenarioChart(state.scenarioResult));
}

/* ─────────────────────────────────────────────────────────────
   LABEL / MILESTONE HELPERS
───────────────────────────────────────────────────────────── */

/** Parse a snapshot label into a human-readable milestone name. */
export function labelToMilestone(label) {
  return label
    .replace(/^(Before|After)/, '')
    .replace('AtAge', 'Age ')
    .replace('AtEventRetirement', 'Retirement')
    .replace('AtEventDeath', 'Death')
    .replace('AtEvent', '')
    .replace(/AtMonthsFromNow(\d+)/, '+$1 months')
    .trim() || 'Final';
}

/** Parse a timeline entry label into { main, tag } parts. */
export function parseLabelParts(label) {
  const main = label
    .replace(/^(Before|After|Acquired)/, '')
    .replace('AtAge', 'Age ')
    .replace('AtEvent', '')
    .replace('AtMonthsFromNow', '+')
    .trim() || label;
  return { main, tag: '' };
}

/**
 * Build a merged list of milestone rows aligning wealthBefore and wealthAfter
 * by their label suffix.
 */
export function buildMilestoneRows(wb, wa) {
  const bMap = {};
  wb.forEach(e => {
    const key = (e.label || '').replace(/^Before/, '');
    if (!(key in bMap)) bMap[key] = e.net;
  });

  // Deduplicate wealthAfter by key suffix, keeping the FIRST entry per key.
  // Multiple After snapshots with the same label suffix can appear (e.g. from
  // bisection iterations or duplicate retirement-month events). The first entry
  // is the one that corresponds to the actual event month.
  const aMap = {};
  wa.forEach(e => {
    const key = (e.label || '').replace(/^After/, '');
    if (!(key in aMap)) aMap[key] = e.net;
  });

  const rows = [];
  wb.forEach(e => {
    const key = (e.label || '').replace(/^Before/, '');
    if (key in aMap) {
      rows.push({
        key,
        milestone: labelToMilestone('Before' + key),
        netBefore: bMap[key],
        netAfter:  aMap[key],
        diff:      (aMap[key] || 0) - (bMap[key] || 0),
      });
    }
  });
  return rows;
}

/* ─────────────────────────────────────────────────────────────
   RENDER ALL
───────────────────────────────────────────────────────────── */

export function renderAll(data) {
  const b  = data.before   || {};
  const af = data.after    || {};
  const tl = data.timeline || [];
  const wb = data.wealthBefore || [];
  const wa = data.wealthAfter  || [];

  /* Show main panels */
  document.getElementById('emptyState').style.display    = 'none';
  document.getElementById('tabsRow').style.display       = 'flex';
  document.getElementById('pane-wealth').style.display   = 'block';
  document.getElementById('pane-timeline').style.display = 'none';
  document.getElementById('pane-breakdown').style.display= 'none';
  document.getElementById('pane-scenarios').style.display= 'none';

  /* ── Net Worth Today (header) ── */
  // "Today" must mean the client's DECLARED position — the balances the user
  // just typed — so the header instantly reconciles with the form.
  // Neither API summary block qualifies: data.before is the END-OF-LIFE
  // discounted summary (the CLV terminal state; it showed a debt-free client
  // with €7.5k as "−€201K" whenever lifetime consumption exceeded income),
  // and the Acquired snapshot is the model's back-cast of accumulated wealth,
  // which excludes declared liabilities. Declared assets minus declared
  // credit balances is the one number that means what the label says.
  const _bal = id => {
    const v = parseFloat(document.getElementById(id)?.value);
    return isNaN(v) ? 0 : v;
  };
  const netWorth =
      _bal('primaryCurrentBal') + _bal('primarySavingsBal') + _bal('primaryInvestBal')
    + _bal('elsSavingsBal')     + _bal('elsInvestmentBal')
    - _bal('primaryCreditBal')  - _bal('elsCreditBal');
  const nwEl = v => {
    if (!v) return;
    v.textContent = (netWorth < 0 ? '−' : '') + '€\u202f' + fmtK(Math.abs(netWorth));
    v.className   = v.className.replace(/\s*neg/, '') + (netWorth < 0 ? ' neg' : '');
  };
  nwEl(document.getElementById('hNetWorth'));

  /* ── Wealth at Retirement helpers ── */
  const findRetirement = arr => {
    const r = arr.find(e => (e.label || '').includes('EventRetirement'));
    return r ? r.net : null;
  };
  const wRetBefore = findRetirement(wb);
  const wRetAfter  = findRetirement(wa);

  const hRetB = document.getElementById('hWealthRetBefore');
  const hRetA = document.getElementById('hWealthRetAfter');
  if (hRetB) hRetB.textContent = wRetBefore != null ? fmtEuro(wRetBefore) : '—';
  if (hRetA) hRetA.textContent = wRetAfter  != null ? fmtEuro(wRetAfter)  : '—';

  /* Lifetime wealth impact */
  const delta  = data.wealthDelta;
  const hDelta = document.getElementById('hWealthDelta');
  if (hDelta) {
    if (delta != null) {
      hDelta.textContent = (delta >= 0 ? '+' : '−') + '€\u202f' + fmtK(Math.abs(delta));
      hDelta.className   = hDelta.className.replace(/\s*(pos-delta|neg-delta)/g, '')
        + (delta >= 0 ? ' pos-delta' : ' neg-delta');
    } else {
      hDelta.textContent = '—';
    }
  }

  /* ── Stat strip ── */
  const sRetB = document.getElementById('sWealthRetBefore');
  const sRetA = document.getElementById('sWealthRetAfter');
  if (sRetB) sRetB.textContent = wRetBefore != null ? fmtEuro(wRetBefore) : '—';
  if (sRetA) sRetA.textContent = wRetAfter  != null ? fmtEuro(wRetAfter)  : '—';

  const retDelta = document.getElementById('retirementDelta');
  if (retDelta && wRetBefore != null && wRetAfter != null) {
    const rd = wRetAfter - wRetBefore;
    retDelta.textContent = (rd >= 0 ? ' +' : ' ') + fmtK(rd);
    retDelta.className   = 'delta ' + (rd >= 0 ? 'up' : 'dn');
  } else if (retDelta) {
    retDelta.textContent = '';
  }

  const sDelta = document.getElementById('sWealthDelta');
  if (sDelta) {
    if (delta != null) {
      sDelta.textContent = (delta >= 0 ? '+' : '−') + '€\u202f' + fmtK(Math.abs(delta));
      sDelta.className   = sDelta.className.replace(/\s*(pos-delta|neg-delta)/g, '')
        + (delta >= 0 ? ' pos-delta' : ' neg-delta');
    } else {
      sDelta.textContent = '—';
    }
  }

  const scoreB = document.getElementById('sScoreBefore');
  if (scoreB) {
    scoreB.textContent = fmtScore(b.clvScore);
    const diff = (af.clvScore || 0) - (b.clvScore || 0);
    const dEl  = document.getElementById('scoreDelta');
    if (dEl && state.projOn && af.clvScore != null) {
      dEl.textContent = (diff >= 0 ? ' +' : ' ') + diff.toFixed(2);
      dEl.className   = 'delta ' + (diff >= 0 ? 'up' : 'dn');
    } else if (dEl) {
      dEl.textContent = '';
    }
  }

  /* ── Chart ── */
  drawChart(data);

  /* ── Wealth pane ── */
  renderWealthPane(data, b, af, wb, wa);

  /* ── Timeline table ── */
  const tbody = document.getElementById('timelineBody');
  tbody.innerHTML = '';
  tl.forEach((t, idx) => {
    const net     = (t.assets || 0) + (t.liabilities || 0);
    const lbl     = parseLabelParts(t.label || '');
    const isBefore = (t.label || '').startsWith('Before') || (t.label || '').startsWith('Acquired');
    const series  = (t.label || '').startsWith('Acquired') ? 'ACQ' : isBefore ? 'BEF' : 'AFT';
    const tr      = document.createElement('tr');
    tr.className  = 'fin';
    tr.style.animationDelay = (idx * 0.02) + 's';
    tr.innerHTML = `
      <td>${lbl.main}<span class="event-tag">${series}</span></td>
      <td class="num ${(t.assets||0)>=0?'pos':'neg'}">${fmtEuro(t.assets)}</td>
      <td class="num">${fmtEuro(t.current)}</td>
      <td class="num">${fmtEuro(t.savings)}</td>
      <td class="num">${fmtEuro(t.investments)}</td>
      <td class="num ${(t.liabilities||0)<0?'neg':'pos'}">${fmtEuro(t.liabilities)}</td>
      <td class="num ${net>=0?'pos':'neg'}">${fmtEuro(net)}</td>
      <td class="num">${fmtScore(t.score)}</td>
    `;
    tbody.appendChild(tr);
  });

  /* ── Breakdown pane ── */
  renderBreakdown(b, af);

  /* Accessible chart summary */
  const cs = document.getElementById('chartSummary');
  if (cs) {
    cs.textContent = wRetBefore != null
      ? `Retirement wealth without project: ${fmtEuro(wRetBefore)}. With project: ${fmtEuro(wRetAfter)}. Net lifetime impact: ${fmtEuro(delta)}.`
      : 'Simulation complete. See table tabs for detailed results.';
  }
}

/* ─────────────────────────────────────────────────────────────
   WEALTH PANE
───────────────────────────────────────────────────────────── */

export function renderWealthPane(data, b, af, wb, wa) {
  const findNet = (arr, keyFragment) => {
    const e = arr.find(x => (x.label || '').includes(keyFragment));
    return e ? e.net : null;
  };

  const wRetB = findNet(wb, 'EventRetirement');
  const wRetA = findNet(wa, 'EventRetirement');
  const delta = data.wealthDelta;

  const wmRetB = document.getElementById('wmRetBefore');
  if (wmRetB) wmRetB.textContent = wRetB != null ? fmtEuro(wRetB) : '—';

  const wmRetA = document.getElementById('wmRetAfter');
  if (wmRetA) wmRetA.textContent = wRetA != null ? fmtEuro(wRetA) : '—';

  const wmD    = document.getElementById('wmDelta');
  const wmDSub = document.getElementById('wmDeltaSub');
  if (wmD) {
    if (delta != null) {
      wmD.textContent = (delta >= 0 ? '+' : '−') + '€\u202f' + fmtK(Math.abs(delta));
      wmD.className   = wmD.className.replace(/\s*(pos|neg)/g, '') + (delta >= 0 ? ' pos' : ' neg');
      if (wmDSub) {
        wmDSub.textContent = delta >= 0
          ? 'project increases lifetime wealth'
          : 'project reduces lifetime wealth (net cost)';
      }
    } else {
      wmD.textContent = '—';
    }
  }

  /* Milestone comparison table */
  const tbody = document.getElementById('wealthMilestoneBody');
  if (!tbody) return;
  const rows = buildMilestoneRows(wb, wa);
  if (!rows.length) {
    tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:var(--text-sub);padding:20px">No matched milestones found</td></tr>';
    return;
  }
  tbody.innerHTML = rows.map(r => {
    const diffCls = r.diff >= 0 ? 'pos' : 'neg';
    const bCls    = (r.netBefore || 0) >= 0 ? '' : 'neg';
    const aCls    = (r.netAfter  || 0) >= 0 ? '' : 'neg';
    const rowBg   = (r.key.includes('Age50') && (r.netAfter || 0) < 0)
      ? ' style="background:rgba(184,80,80,0.04)"' : '';
    return `<tr${rowBg}>
      <td>${r.milestone}</td>
      <td class="num ${bCls}">${fmtEuro(r.netBefore)}</td>
      <td class="num ${aCls}">${fmtEuro(r.netAfter)}</td>
      <td class="num ${diffCls}">${r.diff >= 0 ? '+' : ''}${fmtEuro(r.diff)}</td>
    </tr>`;
  }).join('');

  /* CLV score / summary table */
  const set = (id, val, fmtFn) => {
    const el = document.getElementById(id);
    if (el) el.textContent = fmtFn ? fmtFn(val) : (val ?? '—');
  };
  set('wBScoreBef',  b.clvScore,    fmtScore);
  set('wBAssetsBef', b.assets,      fmtEuro);
  set('wBLiabsBef',  b.liabilities, fmtEuro);
  set('wBNetBef',    (b.assets||0)+(b.liabilities||0), fmtEuro);
  set('wBScoreAft',  af.clvScore,   fmtScore);
  set('wBAssetsAft', af.assets,     fmtEuro);
  set('wBLiabsAft',  af.liabilities,fmtEuro);
  set('wBNetAft',    (af.assets||0)+(af.liabilities||0), fmtEuro);
}

/* ─────────────────────────────────────────────────────────────
   BREAKDOWN PANE
───────────────────────────────────────────────────────────── */

export function renderBreakdown(b, af) {
  const cont = document.getElementById('breakdownContent');
  const rows = [
    ['Current Accounts', b.current,      af.current     ],
    ['Savings Accounts', b.savings,      af.savings     ],
    ['Investments',      b.investments,  af.investments ],
    ['Group Insurance',  b.groupIns,     af.groupIns    ],
    ['Liabilities',      b.liabilities,  af.liabilities ],
  ];
  const totalB = b.assets  || 0;
  const totalA = af.assets || 0;
  cont.innerHTML = `
    <table>
      <thead><tr>
        <th>Category</th>
        <th class="num">No Project (€)</th>
        <th class="num">With Project (€)</th>
        <th class="num">Δ</th>
      </tr></thead>
      <tbody>
        ${rows.map(([name, bv, av]) => {
          const diff = (av||0) - (bv||0);
          return `<tr>
            <td>${name}</td>
            <td class="num">${fmtEuro(bv)}</td>
            <td class="num">${fmtEuro(av)}</td>
            <td class="num ${diff>=0?'pos':'neg'}">${fmtEuro(diff)}</td>
          </tr>`;
        }).join('')}
        <tr style="border-top:1px solid var(--border)">
          <td style="color:var(--gold)">Total Assets</td>
          <td class="num pos">${fmtEuro(totalB)}</td>
          <td class="num pos">${fmtEuro(totalA)}</td>
          <td class="num ${totalA-totalB>=0?'pos':'neg'}">${fmtEuro(totalA-totalB)}</td>
        </tr>
      </tbody>
    </table>
  `;
}

/* ─────────────────────────────────────────────────────────────
   PRICING CALLOUT
───────────────────────────────────────────────────────────── */

export function renderPriceResult(data) {
  const callout = document.getElementById('priceCallout');
  const inner   = document.getElementById('priceCalloutInner');

  const rate  = data.optimal_rate_per_year;
  const roe   = data.roe_at_optimal_rate;
  const iters = data.iterations;
  const conv  = data.converged;
  const sim   = data.simulation_after || {};

  const RATE_SANITY = 0.5;
  const infeasible  = !conv && rate > RATE_SANITY;

  const rateDisp = infeasible
    ? 'No feasible rate'
    : (data.optimal_rate_display || `${(rate * 100).toFixed(4)} %`);

  const fmtRoe = v => {
    if (v == null) return '—';
    const pct = v * 100;
    if (!isFinite(pct) || Math.abs(pct) > 99999) return infeasible ? 'N/A' : '> 99999 %';
    return pct.toFixed(2) + ' %';
  };

  document.getElementById('hOptRate').textContent = rateDisp;

  const badgeCls = conv ? 'ok' : 'warn';
  const badgeTxt = conv ? 'CONVERGED' : (infeasible ? 'NO FEASIBLE RATE' : 'MAX ITER');

  const net    = (!infeasible && sim.net        != null) ? fmtEuro(sim.net)        : '—';
  const assets = (!infeasible && sim.assets     != null) ? fmtEuro(sim.assets)     : '—';
  const liabs  = (!infeasible && sim.liabilities!= null) ? fmtEuro(sim.liabilities): '—';
  // sim.score is net-worth rescaled; sim.clvScore is the bank's SumOfPotentialProfit
  // rescaled. The UI label below reads "CLV Score", so we must display clvScore —
  // not score, which would show a net-worth figure under a CLV heading.
  // Fall back to sim.score for backwards compatibility with older server builds
  // that did not yet expose clvScore on /price.
  const clvRaw = (sim.clvScore != null) ? sim.clvScore : sim.score;
  const score  = (!infeasible && clvRaw != null) ? clvRaw.toFixed(2) : '—';

  const alwaysProfitable = infeasible && (roe != null && roe <= (data.roe_target || 0.14));
  const roeTarget        = ((data.roe_target || 0.14) * 100).toFixed(0);

  /**
   * S48 fix: all server-controlled strings (rateDisp, roeTarget, iters, score, fmtRoe values,
   * fmtEuro values) are set via textContent so that a compromised server or malicious
   * institution file cannot inject HTML into the DOM via optimal_rate_display or any
   * numeric field.
   *
   * Only static, developer-authored strings appear in innerHTML/template literals below.
   */
  const mk = (tag, cls, style) => {
    const el = document.createElement(tag);
    if (cls)   el.className = cls;
    if (style) el.style.cssText = style;
    return el;
  };
  const setText = (tag, cls, style, text) => {
    const el = mk(tag, cls, style);
    el.textContent = text;
    return el;
  };

  inner.innerHTML = '';

  // Badge
  const badge = mk('span', `convergence-badge ${badgeCls}`);
  const dot   = mk('span', 'dot');
  badge.appendChild(dot);
  badge.appendChild(document.createTextNode(badgeTxt));
  inner.appendChild(badge);

  // Rate
  inner.appendChild(setText('div', 'price-rate-main', null, rateDisp));
  inner.appendChild(setText('div', 'price-rate-label', null,
    `Optimal mortgage rate · ROE ≤ ${roeTarget}%`));
  inner.appendChild(mk('div', 'price-divider'));

  // Infeasible note (entirely static strings — no server data)
  if (infeasible) {
    const noteRow  = mk('div', 'price-meta-row');
    const noteMeta = mk('div', 'price-meta', 'grid-column:1/-1;padding:8px 0');
    if (alwaysProfitable) {
      noteMeta.appendChild(setText('div', null, 'color:var(--green);font-size:9px;font-weight:bold;margin-bottom:4px',
        '✓ Exceptionally attractive client profile.'));
      noteMeta.appendChild(setText('div', null, 'color:var(--text-sub);font-size:9px;line-height:1.6',
        'The bank achieves its ROE target at every feasible mortgage rate for this client — ' +
        'their projected lifetime value is high enough that the relationship is unconditionally profitable. ' +
        'The algorithm could not find an upper bound because none exists below 50 %. ' +
        'To get a specific rate: raise the ROE target, reduce the credit amount, or run again with different parameters. ' +
        'This is a client the bank should actively want to retain.'));
    } else {
      noteMeta.appendChild(setText('div', null, 'color:var(--red);font-size:9px;font-weight:bold;margin-bottom:4px',
        '✗ Project not viable at current parameters.'));
      noteMeta.appendChild(setText('div', null, 'color:var(--text-sub);font-size:9px;line-height:1.6',
        `The bank cannot meet its ${roeTarget} % ROE target at any feasible mortgage rate for this client profile. ` +
        'The project should not be granted as specified. ' +
        'Consider: reducing the credit amount, requiring a higher own-funds contribution, ' +
        'or lowering the ROE target before re-running the pricing.'));
    }
    noteRow.appendChild(noteMeta);
    inner.appendChild(noteRow);
    inner.appendChild(mk('div', 'price-divider'));
  }

  // Helper: build a price-meta cell with label + value
  const metaCell = (lbl, val, valStyle) => {
    const cell = mk('div', 'price-meta');
    cell.appendChild(setText('div', 'price-meta-lbl', null, lbl));
    cell.appendChild(setText('div', 'price-meta-val', valStyle || null, val));
    return cell;
  };

  const row1 = mk('div', 'price-meta-row');
  row1.appendChild(metaCell('ROE at Rate',  fmtRoe(roe), null));
  row1.appendChild(metaCell('Iterations',   String(iters), null));
  row1.appendChild(metaCell('CLV Score',    score, null));
  inner.appendChild(row1);

  inner.appendChild(mk('div', 'price-divider'));

  const netColor = (!infeasible && (sim.net || 0) >= 0) ? 'var(--green)' : 'var(--red)';
  const row2     = mk('div', 'price-meta-row');
  row2.appendChild(metaCell('Final Assets',      assets, null));
  row2.appendChild(metaCell('Final Liabilities', liabs,  'color:var(--red)'));
  row2.appendChild(metaCell('Net Worth',         net,    `color:${netColor}`));
  inner.appendChild(row2);

  callout.classList.remove('err');
  callout.classList.add('visible');
}

/* ─────────────────────────────────────────────────────────────
   SCENARIO PANE
───────────────────────────────────────────────────────────── */

/** Extract the final net worth from a simulation result for the chosen view. */
function _scenFinalNet(simResult, view) {
  const arr = view === 'after' ? (simResult.wealthAfter || []) : (simResult.wealthBefore || []);
  if (!arr.length) return null;
  return arr[arr.length - 1].net;
}

export function renderScenarios(data) {
  const opt  = data.optimistic  || {};
  const base = data.base        || {};
  const pess = data.pessimistic || {};

  const fmtOrDash = v => v != null ? fmtEuro(v) : '—';
  const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = fmtOrDash(val); };
  set('scenOptVal',  _scenFinalNet(opt,  'before'));
  set('scenBaseVal', _scenFinalNet(base, 'before'));
  set('scenPessVal', _scenFinalNet(pess, 'before'));

  renderScenMilestoneTable(opt, base, pess);
}

export function renderScenMilestoneTable(opt, base, pess) {
  const tbody = document.getElementById('scenMilestoneBody');
  if (!tbody) return;
  tbody.innerHTML = '';

  const baseArr = (base.wealthBefore || []);
  if (!baseArr.length) {
    tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--text-sub);padding:18px">No data</td></tr>';
    return;
  }

  const getNet = (simRes, labelKey, view) => {
    const arr = view === 'after' ? (simRes.wealthAfter || []) : (simRes.wealthBefore || []);
    const e   = arr.find(x => (x.label || '') === labelKey);
    return e ? e.net : null;
  };

  baseArr.forEach(entry => {
    const lbl      = entry.label || '';
    const key      = lbl.replace(/^Before/, '');
    const afterLbl = 'After' + key;
    const milestone = labelToMilestone(lbl);

    const view     = state.scenView;
    const queryLbl = view === 'after' ? afterLbl : lbl;

    const optNet  = getNet(opt,  queryLbl, view);
    const baseNet = getNet(base, queryLbl, view);
    const pessNet = getNet(pess, queryLbl, view);
    const range   = (optNet != null && pessNet != null) ? fmtEuro(optNet - pessNet) : '—';

    const cls = v => v == null ? '' : v >= 0 ? 'pos' : 'neg';
    const tr  = document.createElement('tr');
    tr.className = 'fin';
    tr.innerHTML = `
      <td>${milestone}</td>
      <td class="num ${cls(optNet)}">${optNet  != null ? fmtEuro(optNet)  : '—'}</td>
      <td class="num ${cls(baseNet)}">${baseNet != null ? fmtEuro(baseNet) : '—'}</td>
      <td class="num ${cls(pessNet)}">${pessNet != null ? fmtEuro(pessNet) : '—'}</td>
      <td class="num" style="color:var(--text-dim)">${range}</td>
    `;
    tbody.appendChild(tr);
  });
}