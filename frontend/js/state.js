/**
 * state.js — Shared mutable application state and constants.
 *
 * All modules import this object and read/mutate it directly.
 * ES modules guarantee a single shared instance, so this acts as
 * a lightweight store without any framework dependency.
 */

/* ── API config ──
 *
 * API_KEY must never be hardcoded here.
 * Inject it at build time via your bundler (e.g. Vite: import.meta.env.VITE_API_KEY)
 * or serve it from a server-side endpoint that is excluded from version control.
 *
 * For local development, create a .env file (git-ignored) with:
 *   VITE_API_KEY=your-key-here
 *
 * For production, set the environment variable on your hosting platform and
 * replace the fallback '' with however your build system exposes it.
 */
export const API = 'http://localhost:5000';

// eslint-disable-next-line no-undef
export const API_KEY = (typeof import.meta !== 'undefined' && import.meta.env?.VITE_API_KEY)
  ? import.meta.env.VITE_API_KEY
  : (typeof process !== 'undefined' && process.env?.ICM_API_KEY)
    ? process.env.ICM_API_KEY
    : '';  // Fails open so missing config is immediately visible, not silently wrong

/* ── Runtime state ── */
export const state = {
  result:         null,   // last /simulate response
  params:         null,   // loaded from /parameters
  view:           'net',  // 'net' | 'assets' | 'score'
  projOn:         false,
  animReq:        null,
  animPrg:        0,
  debounce:       null,
  scenarioResult: null,   // last /simulate/scenarios response
  scenView:       'before', // 'before' | 'after'
  priceResult:    null,   // last /price response
};

/* ── Income-row constants ── */

/** Income types that require a profession field. */
export const PROFESSIONAL_TYPES = new Set([
  'EmployeeSalary', 'SelfEmployedIncome', 'ManagementFee', 'CivilServant', 'Freelance',
]);

/** Human-readable labels for income type keys. */
export const INCOME_TYPE_LABELS = {
  EmployeeSalary:       'Employee Salary',
  SelfEmployedIncome:   'Self-Employed',
  ManagementFee:        'Management Fee',
  CivilServant:         'Civil Servant',
  Freelance:            'Freelance',
  RentExisting:         'Rent (Existing Property)',
  Investment:           'Investment Income',
  OtherIncome:          'Other Income',
  MealVouchers:         'Meal Vouchers',
  CompanyCar:           'Company Car',
  Independant:          'Independent',
  BenefitsUnemployment: 'Unemployment Benefits',
  BenefitsOther:        'Other Benefits',
  Replacement:          'Replacement Income',
  Interim:              'Interim',
};

/** Preferred display order for income-type dropdown (RentFuture excluded). */
export const INCOME_TYPES_ORDER = [
  'EmployeeSalary', 'SelfEmployedIncome', 'ManagementFee', 'CivilServant', 'Freelance',
  'RentExisting', 'Investment', 'OtherIncome',
];

/** Static profession list used when /parameters is unreachable. */
export const STATIC_PROFESSIONS = [
  'EMPLOYEE PRIVATE SECTOR',
  'EXECUTIVE PRIVATE SECTOR',
  'MANUAL WORKER PRIVATE SECTOR',
  'EMPLOYEE PUBLIC SECTOR',
  'ACCOUNTANT OR TAX CONSULTANT',
  'LAWYER',
  'PRACTITIONER',
  'SPECIALIST',
  'COMPANY DIRECTOR (INDEPENDENT)',
  'BUSINESSMAN',
  'OTHER LIBERAL PROFESSION',
];

/* ── Country metadata ── */

/**
 * Countries with a fully implemented dedicated tax engine.
 * Must stay in sync with the backend's supported-countries registry.
 * Last verified: 2026-04 — backend supports BE, NL, DE, FR, LU, DK, GB, SE, NO, AT, CH.
 */
export const COUNTRIES_WITH_ENGINE = new Set(['BE', 'NL', 'DE', 'FR', 'LU', 'DK', 'GB', 'SE', 'NO', 'AT', 'CH']);

/**
 * Countries with empirical age-indexed profession income curves.
 * Must stay in sync with the backend's supported-countries registry.
 */
export const COUNTRIES_WITH_CURVES = new Set(['BE', 'NL', 'DE', 'FR', 'LU', 'DK', 'GB', 'SE', 'NO', 'AT', 'CH']);

/** Display names for supported country codes. */
export const COUNTRY_NAMES = {
  BE: 'Belgium',       NL: 'Netherlands',  DE: 'Germany',
  FR: 'France',        LU: 'Luxembourg',   DK: 'Denmark',
  GB: 'United Kingdom',SE: 'Sweden',        NO: 'Norway',
  AT: 'Austria',       CH: 'Switzerland',  ES: 'Spain',
  IT: 'Italy',         PL: 'Poland',        IE: 'Ireland',
  US: 'United States',
};