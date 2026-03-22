/**
 * state.js — Shared mutable application state and constants.
 *
 * All modules import this object and read/mutate it directly.
 * ES modules guarantee a single shared instance, so this acts as
 * a lightweight store without any framework dependency.
 */

/* ── API config ── */
export const API     = 'http://localhost:5000';
export const API_KEY = 'ICMJL54P0BZAs4UOS5c151tZG0xZOcsL04G';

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

/** Countries with a fully implemented dedicated tax engine. */
export const COUNTRIES_WITH_ENGINE = new Set(['BE', 'NL', 'DE', 'FR', 'LU', 'DK']);

/** Countries with empirical age-indexed profession income curves. */
export const COUNTRIES_WITH_CURVES = new Set(['BE', 'NL', 'DE', 'FR', 'LU', 'DK']);

/** Display names for supported country codes. */
export const COUNTRY_NAMES = {
  BE: 'Belgium',       NL: 'Netherlands',  DE: 'Germany',
  FR: 'France',        LU: 'Luxembourg',   DK: 'Denmark',
  GB: 'United Kingdom',SE: 'Sweden',        NO: 'Norway',
  AT: 'Austria',       CH: 'Switzerland',  ES: 'Spain',
  IT: 'Italy',         PL: 'Poland',        IE: 'Ireland',
  US: 'United States',
};