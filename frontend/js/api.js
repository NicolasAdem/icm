/**
 * api.js — All network calls to the Flask backend.
 *
 * Each function returns a resolved value on success or throws on error.
 * Callers (ui.js, main.js) handle state mutations and DOM updates.
 */

import { API, API_KEY } from './state.js';

/**
 * Throw a unified Error if a backend response indicates failure.
 *
 * The Flask API returns failures in one of two shapes:
 *   {"error":  "..."}              — single error string (general errors)
 *   {"errors": [{msg: "..."}, ...]} — structured validation errors (input_validator)
 *
 * Previously only simulate() parsed the structured array; /price and
 * /scenarios fell back to a generic "Server returned 400" message whenever
 * input_validator produced errors[], hiding the real reason from the user.
 * This helper centralises the parsing so all three endpoints behave the same way.
 */
function _throwIfError(res, data) {
  if (!res.ok || data.error || data.errors) {
    const msg = data.error
      || (Array.isArray(data.errors) ? data.errors.map(e => e.msg || e).join(' · ') : null)
      || `Server returned ${res.status}`;
    throw new Error(msg);
  }
}

/**
 * POST /simulate — run the main simulation.
 * @param {Object} p  Payload from payload.js
 * @returns {Object}  Simulation result
 */
export async function simulate(p) {
  const res  = await fetch(`${API}/simulate`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json', 'X-API-Key': API_KEY },
    body:    JSON.stringify(p),
  });
  const data = await res.json();
  _throwIfError(res, data);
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
  _throwIfError(res, data);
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
  _throwIfError(res, data);
  return data;
}

/**
 * GET /parameters — load server-side profession and income-type lists.
 * @returns {Object}  Parameters object (or null on failure)
 */
export async function parameters(countryCode = 'BE') {
  const qs = new URLSearchParams({ country: countryCode || 'BE' });
  const res  = await fetch(`${API}/parameters?${qs.toString()}`);
  const data = await res.json();
  return data;
}