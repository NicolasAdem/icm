/**
 * format.js — Pure formatting utility functions.
 *
 * No side-effects, no DOM access, no imports. Safe to call from any module.
 */

/**
 * Compact euro amount for header KPIs and chart labels.
 * e.g. 1234567 → "1.23M"  |  84500 → "84.5K"  |  -200 → "−200"
 */
export const fmtK = n => {
  if (n == null || isNaN(n)) return '—';
  const a = Math.abs(n);
  const s = n < 0 ? '−' : '';
  if (a >= 1e6) return s + (a / 1e6).toFixed(2) + 'M';
  if (a >= 1e3) return s + (a / 1e3).toFixed(1) + 'K';
  return s + Math.round(a).toString();
};

/**
 * Full locale-formatted euro amount for table cells.
 * e.g. -1234567 → "−€ 1.234.567"
 */
export const fmtEuro = n => {
  if (n == null || isNaN(n)) return '—';
  return (n < 0 ? '−' : '') + '€\u202f' +
    new Intl.NumberFormat('nl-BE', { minimumFractionDigits: 0, maximumFractionDigits: 0 })
      .format(Math.abs(Math.round(n)));
};

/**
 * Compact euro amount WITH the currency symbol, for headline KPI cards.
 * e.g. 458896 -> "€ 458.9K"  |  -12000 -> "−€ 12.0K"
 * `signed` prefixes a "+" on non-negative values, for delta cards.
 *
 * Headline cards must not use fmtEuro(): its nl-BE grouping renders 458896 as
 * "458.896", which sits badly next to a neighbouring "19.0K" and reads as
 * 458.9 to anyone outside a decimal-comma locale. Full-precision fmtEuro()
 * stays the right choice for table cells and screen-reader text.
 */
export const fmtEuroK = (n, signed = false) => {
  if (n == null || isNaN(n)) return '—';
  const sign = n < 0 ? '−' : (signed ? '+' : '');
  return sign + '€ ' + fmtK(Math.abs(n));
};

/**
 * CLV score to two decimal places, or dash for null/NaN.
 */
export const fmtScore = n => (n == null || isNaN(n)) ? '—' : Number(n).toFixed(2);

/**
 * Very compact number for canvas axis labels.
 * e.g. -1500000 → "-1.5M"  |  84500 → "84K"
 */
export const compact = n => {
  const a = Math.abs(n);
  const s = n < 0 ? '-' : '';
  if (a >= 1e6) return s + (a / 1e6).toFixed(1) + 'M';
  if (a >= 1e3) return s + (a / 1e3).toFixed(0) + 'K';
  return s + Math.round(a);
};