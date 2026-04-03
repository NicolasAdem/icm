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
    birthDate:           s('birthDate'),
    gender:              s('gender'),
    country:             s('country') || 'BE',
    dependants:          i('dependants'),
    dependantEvents,
    incomeList,
    primaryCurrentBal:   n('primaryCurrentBal'),
    primarySavingsBal:   n('primarySavingsBal'),
    primaryInvestBal:    n('primaryInvestBal'),
    primaryCreditBal:    n('primaryCreditBal'),
    primaryCreditRate:   (n('primaryCreditRate') ?? 3.0) / 100,
    primaryCreditHolders:i('primaryCreditHolders'),
    primaryCreditMonths: i('primaryCreditMonths'),
    elsSavingsBal:       n('elsSavingsBal'),
    elsInvestmentBal:    n('elsInvestmentBal'),
    elsCreditBal:        n('elsCreditBal'),
    elsCreditRate:       (n('elsCreditRate') ?? 5.0) / 100,
    elsCreditMonths:     i('elsCreditMonths'),
    hasProject:          state.projOn,
    projectCredit:       n('projectCredit'),
    projectOwnFunds:     n('projectOwnFunds'),
    projectRate:         (n('projectRate') ?? 2.5) / 100,
    projectMonths:       i('projectMonths'),
    projectRentFuture:   n('projectRentFuture'),
  };
}
