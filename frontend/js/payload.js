/**
 * payload.js — Builds the JSON request body from the current form state.
 *
 * Reads all form inputs and returns a plain object ready for JSON.stringify.
 * No fetch calls here — see api.js.
 */

import { state, PROFESSIONAL_TYPES } from './state.js';

/**
 * Read a float from a DOM element by id. Returns null if absent or NaN.
 */
const n = id => {
  const v = parseFloat(document.getElementById(id)?.value);
  return isNaN(v) ? null : v;
};

/**
 * Read an integer from a DOM element by id. Returns null if absent or NaN.
 */
const i = id => {
  const v = parseInt(document.getElementById(id)?.value, 10);
  return isNaN(v) ? null : v;
};

/**
 * Read a string from a DOM element by id. Returns null if absent or empty.
 */
const s = id => document.getElementById(id)?.value || null;

/**
 * Convert a percentage field value to a decimal fraction for the API.
 * Fields are labelled and validated in percentage format (e.g. "3.0" means 3 %).
 * The API expects a decimal fraction (0.03).
 *
 * Guard: if the user types a decimal (e.g. "0.03") instead of a percentage ("3.0"),
 * the result would be 0.0003 which passes the UI min/max but produces a confusing
 * API validation error ("must be between 0.001 and 0.25") with no indication that
 * the frontend already divided by 100.
 *
 * We detect values < 0.1 that were almost certainly entered as decimals
 * (a 0.1 % mortgage rate or credit rate is not realistic) and warn in the console.
 * The raw percentage value is still divided by 100 — the API validation error will
 * surface to the user via the normal error path, which is preferable to silently
 * treating 0.03 as 3 %. If you want silent correction, replace the console.warn
 * with: return rawPct;  (i.e. use the value as-is).
 */
const pctToFraction = (fieldId, fallbackPct) => {
  const rawPct = n(fieldId) ?? fallbackPct;
  if (rawPct > 0 && rawPct < 0.1) {
    console.warn(
      `[ICM] payload: "${fieldId}" value ${rawPct} looks like a decimal fraction ` +
      `(expected a percentage, e.g. 3.0 for 3 %). Sending ${rawPct / 100} to API.`
    );
  }
  return rawPct / 100;
};

/**
 * Build and return the full simulation request payload.
 *
 * @returns {Object} Plain object matching the ICM API input schema.
 */
export function payload() {
  /* ── Income list from dynamic rows ── */
  const incomeList = [];
  document.querySelectorAll('#incomeRowsContainer .income-row').forEach(row => {
    const type = row.querySelector('.income-type-sel')?.value  || 'EmployeeSalary';
    const prof = row.querySelector('.income-prof-sel')?.value  || 'EMPLOYEE PRIVATE SECTOR';
    const amt  = parseFloat(row.querySelector('.income-amount-inp')?.value || '0');
    const frac = parseFloat(row.querySelector('.income-frac-inp')?.value   || '1.0');
    if (!isNaN(amt) && amt > 0) {
      incomeList.push({
        type,
        profession:     PROFESSIONAL_TYPES.has(type) ? prof : null,
        amount:         amt,
        fractionOfTime: isNaN(frac) ? 1.0 : frac,
      });
    }
  });

  /* ── Dependant event timeline ── */
  const dependantEvents = [];
  document.querySelectorAll('#depEventsContainer .dep-event-row').forEach(row => {
    const age   = parseInt(row.querySelector('.dep-age-inp')?.value   || '', 10);
    const count = parseInt(row.querySelector('.dep-count-inp')?.value || '', 10);
    if (!isNaN(age) && !isNaN(count) && age >= 0 && count >= 0) {
      dependantEvents.push({ age, count });
    }
  });

  return {
    // M37 fix: if the browser doesn't support <input type="date"> and returns an empty
    // string, birthDate would be null and the API returns a birth-date-missing error
    // with no fallback. We use the calendar widget's display value as a secondary source.
    birthDate: s('birthDate') || (() => {
      const txt = document.getElementById('calDisplayText')?.textContent?.trim();
      if (!txt) return null;
      // calDisplayText format: "01 Jul 1985" — convert to ISO using LOCAL date
      // parts. toISOString() renders in UTC, so in any timezone ahead of UTC
      // (Belgium included) a date parsed at local midnight would come back as
      // the PREVIOUS day — a silent off-by-one on the client's date of birth.
      const d = new Date(txt);
      if (isNaN(d.getTime())) return null;
      const pad = x => String(x).padStart(2, '0');
      return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
    })(),
    gender:              s('gender'),
    country:             s('country') || 'BE',
    dependants:          i('dependants'),
    dependantEvents,
    incomeList,
    primaryCurrentBal:   n('primaryCurrentBal'),
    primarySavingsBal:   n('primarySavingsBal'),
    primaryInvestBal:    n('primaryInvestBal'),
    primaryCreditBal:    n('primaryCreditBal'),
    primaryCreditRate:   pctToFraction('primaryCreditRate', 3.0),
    primaryCreditHolders:i('primaryCreditHolders'),
    primaryCreditMonths: i('primaryCreditMonths'),
    elsSavingsBal:       n('elsSavingsBal'),
    elsInvestmentBal:    n('elsInvestmentBal'),
    elsCreditBal:        n('elsCreditBal'),
    elsCreditRate:       pctToFraction('elsCreditRate', 5.0),
    elsCreditMonths:     i('elsCreditMonths'),
    hasProject:          state.projOn,
    projectCredit:       n('projectCredit'),
    projectOwnFunds:     n('projectOwnFunds'),
    projectRate:         pctToFraction('projectRate', 2.5),
    projectMonths:       i('projectMonths'),
    projectRentFuture:   n('projectRentFuture'),
    // Item-11 (counterfactual rent): the client's actual current rent.
    // 0/absent → "not stated": the backend imputes from property value
    // (FTB only) or applies no offset (OTHER). See simulator docstring.
    currentMonthlyRent:  n('currentMonthlyRent'),
    // Explicit NBB segment; empty string → backend infers ("Auto").
    borrowerType:        s('borrowerType'),
  };
}