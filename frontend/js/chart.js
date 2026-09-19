/**
 * chart.js — Canvas chart rendering for the wealth trajectory and scenario charts.
 *
 * Exports two public drawing functions:
 *   drawChart(data)          — animated dual-series lifetime wealth chart
 *   drawScenarioChart(data)  — three-band scenario analysis chart
 */

import { state }   from './state.js';
import { compact } from './format.js';

/* Milestone key = the timeline label with its world prefix removed, so the
 * Before and After worlds can be aligned on one shared axis. */
const _keyOf = lbl => (lbl || '').replace(/^(Before|After)/, '');

/* One axis-label formatter for every chart in this module, so the draw paths
 * cannot drift apart again. 'Acquired' is the back-cast anchor (today); the
 * terminal summary point's label strips to '' and must stay blank — printing
 * the array index there is what put a stray "22" at the end of the axis.
 * Month offsets read as years so they sit legibly next to ages. */
const _axisLabel = lbl => {
  const k = _keyOf(lbl);
  if (k === 'Acquired') return 'Today';
  if (k === '') return '';
  const m = k.match(/^AtMonthsFromNow(\d+)$/);
  if (m) return '+' + (Number(m[1]) / 12) + 'y';
  return k.replace('AtAge', '')
          .replace('AtEventRetirement', 'Retirement')
          .replace('AtEvent', '')
          .trim();
};

/* ── Brand colour palette for canvas drawing ── */
const C = {
  gold:   '#c9a84c',
  blue:   '#4a83b4',
  orange: '#e8903a',
  red:    '#b85050',
  green:  '#5a9e72',
  grid:   '#1d2229',
  axis:   '#8a8580',
  bg:     '#0c0e11',
};

/* Hover model for the chart tooltip.
 * renderFrame() rebuilds this on every draw so the tooltip always reflects
 * what is actually plotted. Before this existed, the tooltip mapped the
 * mouse x linearly onto the FULL timeline regardless of view — correct for
 * the Assets/Score views (which plot the timeline sequentially) but wrong
 * for the default Net Worth view, which plots wealthBefore/wealthAfter on
 * an overlaid milestone axis. Hovering there surfaced values from
 * unrelated timeline entries.
 * Each entry: { x, label, series, assets, liabilities, net, score } —
 * fields not meaningful for the active view are null and rendered as "—". */
let _hoverPts = [];

/* ─────────────────────────────────────────────────────────────
   MAIN WEALTH CHART
───────────────────────────────────────────────────────────── */

/**
 * Return the y-value for a timeline point given the current view mode.
 *
 * When the view is "score", `t.score` is the server-computed CLV score
 * pre-divided by the institution's ScoreRescaleDivisor (exposed in
 * data.modelMeta.scoreRescaleDivisor). To plot in absolute-euro units we
 * must multiply back by the same divisor. Hardcoding a multiplier (the
 * previous `* 100000`) silently produced wrong vertical scales for any
 * institution whose divisor was not exactly 100,000, which made the
 * "Score" view chart incomparable across institutions.
 *
 * The 100000 fallback matches Utils.SCORE_RESCALE_DIVISOR in model/utils.py
 * and is only used when modelMeta is absent (e.g. unit-tested in isolation).
 */
function getVal(t, scoreRescaleDivisor) {
  if (state.view === 'score')  return (t.score || 0) * (scoreRescaleDivisor || 100000);
  if (state.view === 'net')    return (t.assets || 0) + (t.liabilities || 0);
  return t.assets || 0;
}

/**
 * Start an animated draw of the main wealth chart.
 * Cancels any previous animation first.
 */
export function drawChart(data) {
  if (state.animReq) cancelAnimationFrame(state.animReq);
  state.animPrg = 0;
  (function anim() {
    state.animPrg = Math.min(state.animPrg + 0.045, 1);
    const ease = 1 - Math.pow(1 - state.animPrg, 3);
    renderFrame(data, ease);
    if (state.animPrg < 1) state.animReq = requestAnimationFrame(anim);
  })();
}

/**
 * Render a single animation frame.
 */
function renderFrame(data, progress) {
  const canvas = document.getElementById('chart');
  if (!canvas) return;
  const dpr = window.devicePixelRatio || 1;
  const CW  = canvas.parentElement.clientWidth - 56;
  const CH  = parseInt(getComputedStyle(document.documentElement).getPropertyValue('--chart-h')) || 300;
  canvas.width  = CW * dpr;
  canvas.height = CH * dpr;
  canvas.style.width  = CW + 'px';
  canvas.style.height = CH + 'px';
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  const tl = data.timeline || [];
  if (tl.length < 2) return;

  // Pull the institution-configured divisor off modelMeta so the "Score" view
  // scales correctly for every institution. The 100000 fallback matches
  // Utils.SCORE_RESCALE_DIVISOR when modelMeta is unavailable (defensive only —
  // the server always emits modelMeta on /simulate).
  const scoreRescaleDivisor = (data.modelMeta && data.modelMeta.scoreRescaleDivisor) || 100000;

  const P = { t: 18, r: 14, b: 36, l: 72 };
  const W = CW - P.l - P.r;
  const H = CH - P.t - P.b;

  /* ── In "Net Worth" view use wealthBefore/wealthAfter for dual-series ── */
  let before, after, usingSeparateSeries = false;
  /* Milestone-key x-axis for the dual-series view.
   * wealthBefore has one extra leading point (Acquired) that wealthAfter
   * lacks, so stretching each series independently across the full width
   * horizontally misaligned every shared milestone (Retirement, Death, …).
   * Instead: the before-series' label suffixes define the axis, and each
   * after point is positioned at the axis index of its own suffix, so
   * identical milestones sit at identical x and the vertical gap between
   * the two curves is the true before/after delta at that milestone.    */
  let axisKeys = null, afterAxisIdx = null;
  if (state.view === 'net' && data.wealthBefore && data.wealthBefore.length) {
    before = (data.wealthBefore || []).map(e => ({ label: e.label, assets: e.net, liabilities: 0, score: 0 }));
    after  = (data.wealthAfter  || []).map(e => ({ label: e.label, assets: e.net, liabilities: 0, score: 0 }));
    usingSeparateSeries = true;
    axisKeys     = before.map(e => _keyOf(e.label));
    afterAxisIdx = after.map(e => {
      const idx = axisKeys.indexOf(_keyOf(e.label));
      return idx >= 0 ? idx : null;                 // unknown milestone → skip
    });
  } else {
    before = tl.filter(t => (t.label || '').startsWith('Before') || (t.label || '').startsWith('Acquired'));
    after  = tl.filter(t => (t.label || '').startsWith('After'));
    /* The Assets and CLV Score views used to position every point by its index
     * in the CONCATENATED timeline, so the Before world occupied the left half
     * of the chart and the After world the right half — two worlds shown side
     * by side rather than overlaid, with an axis that ran
     * "... Retirement | Death | 35 | 45 ...". Reuse the milestone-key axis the
     * Net Worth view already had: identical milestones sit at identical x, so
     * the vertical gap between the curves is the true before/after delta. */
    axisKeys     = before.map(e => _keyOf(e.label));
    afterAxisIdx = after.map(e => {
      const idx = axisKeys.indexOf(_keyOf(e.label));
      return idx >= 0 ? idx : null;               // unknown milestone -> skip
    });
  }

  const allPts  = [...before, ...after];
  const allVals = usingSeparateSeries ? allPts.map(t => t.assets) : allPts.map(t => getVal(t, scoreRescaleDivisor));
  const minV    = Math.min(0, ...allVals);
  // Include 0 in the max as well: when every value is negative,
  // max*1.12 would sit BELOW the data and clip the whole chart above
  // the top edge. Anchoring the top at >= 0 keeps everything visible.
  const maxV    = (Math.max(0, ...allVals) * 1.12) || 1;

  const nAxis = axisKeys ? axisKeys.length : 0;
  const xOfB  = i => P.l + (i / Math.max(1, (axisKeys ? nAxis : before.length) - 1)) * W;
  const xOfA  = i => {
    if (afterAxisIdx) {
      const ai = afterAxisIdx[i];
      return ai == null ? null : P.l + (ai / Math.max(1, nAxis - 1)) * W;
    }
    return P.l + (i / Math.max(1, after.length - 1)) * W;
  };
  const xOf  = i => P.l + (i / (tl.length - 1)) * W;
  const yOf  = v => P.t + H - ((v - minV) / (maxV - minV)) * H;

  /* ── Grid lines + y-axis labels ── */
  ctx.font = '10px JetBrains Mono';
  for (let gi = 0; gi <= 4; gi++) {
    const yy = P.t + (gi / 4) * H;
    ctx.strokeStyle = C.grid;
    ctx.lineWidth   = 1;
    ctx.beginPath(); ctx.moveTo(P.l, yy); ctx.lineTo(P.l + W, yy); ctx.stroke();
    const val = maxV - gi * ((maxV - minV) / 4);
    ctx.fillStyle  = C.axis;
    ctx.textAlign  = 'right';
    ctx.fillText('€' + compact(val), P.l - 6, yy + 4);
  }

  /* ── Zero line (when chart goes negative) ── */
  if (minV < 0) {
    const y0 = yOf(0);
    ctx.strokeStyle = '#2a3040'; ctx.lineWidth = 1;
    ctx.setLineDash([3, 4]);
    ctx.beginPath(); ctx.moveTo(P.l, y0); ctx.lineTo(P.l + W, y0); ctx.stroke();
    ctx.setLineDash([]);
  }

  /* ── Series drawing helpers ── */
  function drawSeriesWealth(pts, color, xFn) {
    if (pts.length < 2) return;
    const maxI = Math.max(1, Math.floor((pts.length - 1) * progress));
    // Points whose milestone key is absent from the axis get a null x — skip
    // them without breaking the polyline.
    const coords = [];
    for (let i = 0; i <= maxI; i++) {
      const x = xFn(i);
      if (x != null) coords.push({ x, y: yOf(pts[i].assets) });
    }
    if (coords.length < 2) return;

    const grad = ctx.createLinearGradient(0, P.t, 0, P.t + H);
    grad.addColorStop(0, color + '22');
    grad.addColorStop(1, color + '04');
    ctx.beginPath();
    ctx.moveTo(coords[0].x, yOf(0));
    coords.forEach(c => ctx.lineTo(c.x, c.y));
    ctx.lineTo(coords[coords.length - 1].x, yOf(0));
    ctx.closePath();
    ctx.fillStyle = grad; ctx.fill();

    ctx.beginPath(); ctx.lineWidth = 1.5; ctx.strokeStyle = color;
    coords.forEach((c, i) => i === 0 ? ctx.moveTo(c.x, c.y) : ctx.lineTo(c.x, c.y));
    ctx.stroke();

    coords.forEach(c => {
      ctx.beginPath(); ctx.arc(c.x, c.y, 2.5, 0, Math.PI * 2);
      ctx.fillStyle = color; ctx.fill();
    });
  }

  function drawSeriesTimeline(pts, color, xFn) {
    if (pts.length < 2) return;
    const maxI = Math.max(1, Math.floor((pts.length - 1) * progress));
    // Mirrors drawSeriesWealth: the x function owns milestone alignment, and
    // points whose milestone is absent from the axis get a null x and are
    // skipped without breaking the polyline.
    const coords = [];
    for (let i = 0; i <= maxI; i++) {
      const x = xFn(i);
      if (x != null) coords.push({ x, y: yOf(getVal(pts[i], scoreRescaleDivisor)) });
    }
    if (coords.length < 2) return;

    const grad = ctx.createLinearGradient(0, P.t, 0, P.t + H);
    grad.addColorStop(0, color + '22');
    grad.addColorStop(1, color + '04');
    ctx.beginPath();
    ctx.moveTo(coords[0].x, yOf(0));
    coords.forEach(c => ctx.lineTo(c.x, c.y));
    ctx.lineTo(coords[coords.length - 1].x, yOf(0));
    ctx.closePath();
    ctx.fillStyle = grad; ctx.fill();

    ctx.beginPath(); ctx.lineWidth = 1.5; ctx.strokeStyle = color;
    coords.forEach((c, i) => i === 0 ? ctx.moveTo(c.x, c.y) : ctx.lineTo(c.x, c.y));
    ctx.stroke();

    coords.forEach(c => {
      ctx.beginPath(); ctx.arc(c.x, c.y, 2.5, 0, Math.PI * 2);
      ctx.fillStyle = color; ctx.fill();
    });
  }

  /* ── Draw series ── */
  _hoverPts = [];
  if (usingSeparateSeries) {
    drawSeriesWealth(before, C.blue,   xOfB);
    if (after.length) drawSeriesWealth(after, C.orange, xOfA);

    before.forEach((t, i) => _hoverPts.push({
      x: xOfB(i), label: t.label, series: 'Before',
      assets: null, liabilities: null, net: t.assets, score: null,
    }));
    after.forEach((t, i) => {
      const x = xOfA(i);
      if (x != null) _hoverPts.push({
        x, label: t.label, series: 'After',
        assets: null, liabilities: null, net: t.assets, score: null,
      });
    });

    ctx.fillStyle = C.axis; ctx.font = '9px JetBrains Mono'; ctx.textAlign = 'center';
    const step = Math.max(1, Math.floor(before.length / 8));
    before.forEach((t, i) => {
      if (i % step === 0) {
        ctx.fillText(_axisLabel(t.label), xOfB(i), P.t + H + 20);
      }
    });
  } else {
    // Colours are fixed by the shared legend (.leg-line.before = --blue
    // "NO PROJECT", .leg-line.after = --orange "WITH PROJECT"). These two views
    // used to draw Before in gold and After in blue, i.e. the After curve wore
    // the legend's Before colour.
    drawSeriesTimeline(before, C.blue, xOfB);
    if (after.length) drawSeriesTimeline(after, C.orange, xOfA);

    before.forEach((t, i) => _hoverPts.push({
      x: xOfB(i), label: t.label,
      series: (t.label || '').startsWith('Acquired') ? 'Acquired' : 'Before',
      assets: t.assets, liabilities: t.liabilities,
      net: (t.assets || 0) + (t.liabilities || 0), score: t.score,
    }));
    after.forEach((t, i) => {
      const x = xOfA(i);
      if (x != null) _hoverPts.push({
        x, label: t.label, series: 'After',
        assets: t.assets, liabilities: t.liabilities,
        net: (t.assets || 0) + (t.liabilities || 0), score: t.score,
      });
    });

    ctx.fillStyle = C.axis; ctx.font = '9px JetBrains Mono'; ctx.textAlign = 'center';
    const step = Math.max(1, Math.floor(before.length / 9));
    before.forEach((t, i) => {
      if (i % step === 0) ctx.fillText(_axisLabel(t.label), xOfB(i), P.t + H + 20);
    });
  }
}

/* ─────────────────────────────────────────────────────────────
   SCENARIO CHART
───────────────────────────────────────────────────────────── */

/**
 * Draw the three-band scenario chart onto #scenarioChart.
 *
 * Visual layers (back → front):
 *   1. Shaded band between optimistic and pessimistic (uncertainty range)
 *   2. Optimistic line (gold, dashed)
 *   3. Pessimistic line (red, dashed)
 *   4. Base line (blue, solid, thicker) with gradient fill
 */
export function drawScenarioChart(data) {
  const canvas = document.getElementById('scenarioChart');
  if (!canvas) return;

  const dpr = window.devicePixelRatio || 1;
  const CW  = canvas.offsetWidth || 640;
  const CH  = 300;
  canvas.width  = CW * dpr;
  canvas.height = CH * dpr;
  canvas.style.height = CH + 'px';
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, CW, CH);

  const P = { t: 18, r: 14, b: 36, l: 72 };
  const W = CW - P.l - P.r;
  const H = CH - P.t - P.b;

  const view   = state.scenView;
  const arrKey = view === 'after' ? 'wealthAfter' : 'wealthBefore';
  const prefix = view === 'after' ? 'After' : 'Before';

  const optArr  = (data.optimistic  || {})[arrKey] || [];
  const baseArr = (data.base        || {})[arrKey] || [];
  const pessArr = (data.pessimistic || {})[arrKey] || [];

  if (baseArr.length < 2) return;

  const baseKeys = baseArr.map(e => (e.label || '').replace(new RegExp('^' + prefix), ''));
  const lookupNet = (arr, keyArr) => keyArr.map(k => {
    const e = arr.find(x => (x.label || '').replace(new RegExp('^' + prefix), '') === k);
    return e ? (e.net || 0) : null;
  });

  const fill = arr => {
    let last = 0;
    return arr.map((v, i) => { if (v !== null) { last = v; return v; } return (i === 0 ? 0 : last); });
  };
  const bVals = fill(lookupNet(baseArr, baseKeys));
  const oVals = fill(lookupNet(optArr,  baseKeys));
  const pVals = fill(lookupNet(pessArr, baseKeys));

  const n      = baseKeys.length;
  const allV   = [...bVals, ...oVals, ...pVals];
  const minV   = Math.min(0, ...allV);
  // Anchor the top at >= 0 so an all-negative pessimistic band cannot push
  // maxV below the data and clip the chart (same fix as the main chart).
  const maxV   = (Math.max(0, ...allV) * 1.12) || 1;

  const xOf = i => P.l + (i / Math.max(1, n - 1)) * W;
  const yOf = v => P.t + H - ((v - minV) / (maxV - minV)) * H;

  /* ── Grid & axis ── */
  ctx.font = '10px JetBrains Mono';
  for (let gi = 0; gi <= 4; gi++) {
    const yy = P.t + (gi / 4) * H;
    ctx.strokeStyle = 'rgba(37,43,52,0.8)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(P.l, yy); ctx.lineTo(P.l + W, yy); ctx.stroke();
    const val = maxV - gi * ((maxV - minV) / 4);
    ctx.fillStyle = '#6a7078'; ctx.textAlign = 'right';
    ctx.fillText('€' + compact(val), P.l - 6, yy + 4);
  }

  if (minV < 0) {
    const y0 = yOf(0);
    ctx.strokeStyle = '#2a3040'; ctx.lineWidth = 1; ctx.setLineDash([3, 4]);
    ctx.beginPath(); ctx.moveTo(P.l, y0); ctx.lineTo(P.l + W, y0); ctx.stroke();
    ctx.setLineDash([]);
  }

  /* ── 1. Uncertainty band ── */
  ctx.beginPath();
  for (let i = 0; i < n; i++) ctx.lineTo(xOf(i), yOf(oVals[i]));
  for (let i = n - 1; i >= 0; i--) ctx.lineTo(xOf(i), yOf(pVals[i]));
  ctx.closePath();
  ctx.fillStyle = 'rgba(201,168,76,0.08)';
  ctx.fill();

  /* ── 2. Optimistic line (dashed, gold) ── */
  ctx.beginPath(); ctx.strokeStyle = 'rgba(201,168,76,0.45)';
  ctx.lineWidth = 1; ctx.setLineDash([4, 4]);
  for (let i = 0; i < n; i++) {
    if (i === 0) ctx.moveTo(xOf(0), yOf(oVals[0]));
    else ctx.lineTo(xOf(i), yOf(oVals[i]));
  }
  ctx.stroke(); ctx.setLineDash([]);

  /* ── 3. Pessimistic line (dashed, red) ── */
  ctx.beginPath(); ctx.strokeStyle = 'rgba(184,80,80,0.55)';
  ctx.lineWidth = 1; ctx.setLineDash([4, 4]);
  for (let i = 0; i < n; i++) {
    if (i === 0) ctx.moveTo(xOf(0), yOf(pVals[0]));
    else ctx.lineTo(xOf(i), yOf(pVals[i]));
  }
  ctx.stroke(); ctx.setLineDash([]);

  /* ── 4. Base line (solid, blue, thick) ── */
  const grad = ctx.createLinearGradient(0, P.t, 0, P.t + H);
  grad.addColorStop(0, 'rgba(74,131,180,0.15)');
  grad.addColorStop(1, 'rgba(74,131,180,0.02)');
  ctx.beginPath();
  ctx.moveTo(xOf(0), yOf(0));
  for (let i = 0; i < n; i++) ctx.lineTo(xOf(i), yOf(bVals[i]));
  ctx.lineTo(xOf(n - 1), yOf(0));
  ctx.closePath();
  ctx.fillStyle = grad; ctx.fill();

  ctx.beginPath(); ctx.strokeStyle = 'rgba(74,131,180,0.9)';
  ctx.lineWidth = 2; ctx.setLineDash([]);
  for (let i = 0; i < n; i++) {
    if (i === 0) ctx.moveTo(xOf(0), yOf(bVals[0]));
    else ctx.lineTo(xOf(i), yOf(bVals[i]));
  }
  ctx.stroke();

  for (let i = 0; i < n; i++) {
    ctx.beginPath(); ctx.arc(xOf(i), yOf(bVals[i]), 2.5, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(74,131,180,0.9)'; ctx.fill();
  }

  /* ── X-axis labels ── */
  ctx.fillStyle = '#6a7078'; ctx.font = '9px JetBrains Mono'; ctx.textAlign = 'center';
  const step = Math.max(1, Math.floor(n / 8));
  baseKeys.forEach((k, i) => {
    if (i % step === 0) {
      ctx.fillText(_axisLabel(k), xOf(i), P.t + H + 20);
    }
  });
}

/* ─────────────────────────────────────────────────────────────
   CHART TOOLTIP
───────────────────────────────────────────────────────────── */

import { fmtEuro, fmtScore } from './format.js';

/**
 * Wire up the chart canvas mousemove/mouseleave tooltip handlers.
 * Must be called after the DOM is ready.
 *
 * Uses the _hoverPts model rebuilt by renderFrame(), so the tooltip shows
 * the nearest point that is ACTUALLY plotted in the current view. Fields
 * that don't exist for a view (e.g. the asset split in the milestone-based
 * Net Worth view) render as "—" rather than borrowing values from
 * unrelated timeline entries.
 */
export function initChartTooltip() {
  const canvas = document.getElementById('chart');
  if (!canvas) return;

  canvas.addEventListener('mousemove', e => {
    const tt = document.getElementById('tt');
    if (!state.result || !_hoverPts.length) { tt.style.display = 'none'; return; }
    const rect = e.currentTarget.getBoundingClientRect();
    const mx   = e.clientX - rect.left;

    let pt = null, best = Infinity;
    for (const p of _hoverPts) {
      const d = Math.abs(p.x - mx);
      if (d < best) { best = d; pt = p; }
    }
    if (!pt || best > 48) { tt.style.display = 'none'; return; }

    document.getElementById('ttHead').textContent   = pt.label || '';
    document.getElementById('ttAssets').textContent = pt.assets      != null ? fmtEuro(pt.assets)      : '—';
    document.getElementById('ttLiab').textContent   = pt.liabilities != null ? fmtEuro(pt.liabilities) : '—';
    document.getElementById('ttNet').textContent    = pt.net         != null ? fmtEuro(pt.net)         : '—';
    document.getElementById('ttScore').textContent  = pt.score       != null ? fmtScore(pt.score)      : '—';
    tt.style.display = 'block';
    tt.style.left    = (e.clientX + 14) + 'px';
    tt.style.top     = (e.clientY - 50) + 'px';
  });

  canvas.addEventListener('mouseleave', () => {
    document.getElementById('tt').style.display = 'none';
  });
}