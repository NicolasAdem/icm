/**
 * api.js — All network calls to the Flask backend.
 *
 * Each function returns a resolved value on success or throws on error.
 * Callers (ui.js, main.js) handle state mutations and DOM updates.
 */

import { API, API_KEY } from './state.js';

/**
 * POST /simulate — run the main simulation.
 * @param {Object} p  Payload from payload.js
 * @returns {Object}  Simulation result
 */
export async function simulate(p) {
  const res  = await fetch(`${API}/simulate`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify(p),
  });
  const data = await res.json();
  if (data.error) throw new Error(data.error);
  return data;
}

/**
 * POST /price — find the optimal mortgage rate.
 * @param {Object} p  Payload from payload.js (caller adds roe_target)
 * @returns {Object}  Pricing result
 */
export async function price(p) {
  const res  = await fetch(`${API}/price`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json', 'X-API-Key': API_KEY },
    body:    JSON.stringify(p),
  });
  const data = await res.json();
  if (!res.ok || data.error) throw new Error(data.error || `Server returned ${res.status}`);
  return data;
}

/**
 * POST /simulate/scenarios — run optimistic / base / pessimistic projections.
 * @param {Object} p  Payload from payload.js
 * @returns {Object}  Scenario result
 */
export async function scenarios(p) {
  const res  = await fetch(`${API}/simulate/scenarios`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json', 'X-API-Key': API_KEY },
    body:    JSON.stringify(p),
  });
  const data = await res.json();
  if (!res.ok || data.error) throw new Error(data.error || `Server returned ${res.status}`);
  return data;
}

/**
 * POST /report — download a PDF report as a Blob.
 * @param {Object} p  Payload from payload.js
 * @returns {Blob}    PDF bytes
 */
export async function report(p) {
  const res = await fetch(`${API}/report`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json', 'X-API-Key': API_KEY },
    body:    JSON.stringify(p),
  });
  if (!res.ok) {
    let errMsg = `Server error ${res.status}`;
    try { const d = await res.json(); errMsg = d.error || errMsg; } catch (_) {}
    throw new Error(errMsg);
  }
  return res.blob();
}

/**
 * GET /parameters — load server-side profession and income-type lists.
 * @returns {Object}  Parameters object (or null on failure)
 */
export async function parameters() {
  const res  = await fetch(`${API}/parameters`);
  const data = await res.json();
  return data;
}