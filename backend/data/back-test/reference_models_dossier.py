"""
reference_models.py — Independent statutory net-salary reference models, tax year 2025.

These implementations were written from PRIMARY/OFFICIAL sources retrieved on
2026-06-11 (see PARAMETER_PROVENANCE.md), deliberately WITHOUT looking at the
ICM engine algebra while coding, to break the engine<->test circularity.

Scope normalisation (matches each ICM engine's documented scope):
  single taxpayer, no children, no church tax, full year, no 13th month,
  BE: no municipal surcharge / werkbonus / BBSZ (engine scope)
  DE: no Kirchensteuer; PV at the with-child rate is NOT used here -- we use
      the statutory 2025 employee PV rate of 1.8% (no childless surcharge,
      matching the "Keine Kinderfreibetraege" rows of the external table)
  LU: tax class 1, no CIS credit (engine scope)
"""

import math

# ───────────────────────── Belgium — income year 2025 (AJ 2026) ─────────────
BE_BRACKETS = [(16_310.0, .25), (28_790.0, .40), (49_840.0, .45), (float("inf"), .50)]
BE_TAX_FREE_SUM = 10_910.0          # belastingvrije som inkomsten 2025
BE_TAX_FREE_CREDIT = 0.25 * BE_TAX_FREE_SUM   # reduction computed at bottom rate (post-AJ2017 rule)
BE_NSSO = 0.1307
BE_FORFAIT_RATE, BE_FORFAIT_CAP = 0.30, 5_930.0   # income 2025 (FOD Financien)

def be_employee_net_monthly(gross_monthly: float) -> float:
    ag = gross_monthly * 12
    nsso = ag * BE_NSSO
    after = ag - nsso
    taxable = max(0.0, after - min(after * BE_FORFAIT_RATE, BE_FORFAIT_CAP))
    tax = _brackets(taxable, BE_BRACKETS)
    tax = max(0.0, tax - BE_TAX_FREE_CREDIT)
    return round((ag - nsso - tax) / 12, 2)

# ───────────────────────── Netherlands — 2025 ───────────────────────────────
NL_BRACKETS = [(38_441.0, .3582), (76_817.0, .3748), (float("inf"), .4950)]
NL_AHK_MAX, NL_AHK_START, NL_AHK_RATE = 3_068.0, 28_406.0, 0.06337
# Arbeidskorting 2025 (Belastingdienst): knees 12,169 / 26,288 / 43,071
NL_AK = dict(k1=12_169.0, r1=.08053, k2=26_288.0, r2=.30030, k3=43_071.0, r3=.02258,
             phase=.0651)
NL_ZA, NL_MKB = 2_470.0, 0.127
NL_ZVW_RATE, NL_ZVW_MAX = 0.0526, 75_864.0

def _nl_ahk(taxable):
    if taxable <= NL_AHK_START:
        return NL_AHK_MAX
    return max(0.0, NL_AHK_MAX - (taxable - NL_AHK_START) * NL_AHK_RATE)

def _nl_ak(labor):
    a = NL_AK
    b1 = a['k1'] * a['r1']                       # 980.03
    b2 = b1 + (a['k2'] - a['k1']) * a['r2']      # ~5,220
    mx = b2 + (a['k3'] - a['k2']) * a['r3']      # ~5,599
    if labor <= 0: return 0.0
    if labor <= a['k1']: return labor * a['r1']
    if labor <= a['k2']: return b1 + (labor - a['k1']) * a['r2']
    if labor <= a['k3']: return b2 + (labor - a['k2']) * a['r3']
    return max(0.0, mx - (labor - a['k3']) * a['phase'])

def nl_employee_net_monthly(gross_monthly: float) -> float:
    ag = gross_monthly * 12
    tax = _brackets(ag, NL_BRACKETS)
    tax = max(0.0, tax - _nl_ahk(ag) - _nl_ak(ag))
    return round((ag - tax) / 12, 2)

def nl_se_net_monthly(profit_monthly: float) -> float:
    p = profit_monthly * 12
    za = min(NL_ZA, p)
    taxable = (p - za) * (1 - NL_MKB)
    ib = _brackets(taxable, NL_BRACKETS)
    ib = max(0.0, ib - _nl_ahk(taxable) - _nl_ak(taxable))
    zvw = min(taxable, NL_ZVW_MAX) * NL_ZVW_RATE   # base = belastbare winst
    return round((p - ib - zvw) / 12, 2)

# ───────────────────────── Germany — VZ 2025 ─────────────────────────────────
DE_GFB, DE_Z2, DE_Z3, DE_Z4 = 12_096.0, 17_443.0, 68_480.0, 277_825.0
# §32a EStG i.d.F. JStG 2024: zone-2 (954.80 y + 1400) y ; zone-3 (181.19 z + 2397) z + 991.21
# zone-4: 0.42 x − 10911.92 ; zone-5: 0.45 x − 19246.67   (official 2025 coefficients)
def de_est_2025(zvE: float) -> float:
    x = math.floor(zvE)
    if x <= DE_GFB: return 0.0
    if x <= DE_Z2:
        y = (x - DE_GFB) / 1e4
        return math.floor((954.80 * y + 1400) * y)
    if x <= DE_Z3:
        z = (x - DE_Z2) / 1e4
        return math.floor((181.19 * z + 2397) * z + 991.21)
    if x <= DE_Z4:
        return math.floor(0.42 * x - 10_911.92)
    return math.floor(0.45 * x - 19_246.67)

DE_BBG_KV, DE_BBG_RV = 66_150.0, 96_600.0
DE_KV_AN = 0.0730 + 0.025 / 2        # 8.55 % incl. half of avg. Zusatzbeitrag 2.5 % (2025)
DE_PV_AN = 0.0180                    # employee half of 3.6 % (2025), no childless surcharge
DE_RV_AN, DE_AV_AN = 0.0930, 0.0130
DE_WK, DE_SA = 1_230.0, 36.0
DE_SOLZ_FREE, DE_SOLZ_RATE, DE_SOLZ_MILD = 19_950.0, 0.055, 0.119

def de_employee_net_monthly(gross_monthly: float) -> float:
    ag = gross_monthly * 12
    kv = min(ag, DE_BBG_KV) * DE_KV_AN
    pv = min(ag, DE_BBG_KV) * DE_PV_AN
    rv = min(ag, DE_BBG_RV) * DE_RV_AN
    av = min(ag, DE_BBG_RV) * DE_AV_AN
    sv = kv + pv + rv + av
    # taxable base mirrors the Vorsorgepauschale structure (RV+KV+PV employee shares; AV excluded)
    zvE = max(0.0, ag - DE_WK - DE_SA - (rv + kv + pv))
    est = de_est_2025(zvE)
    solz = 0.0 if est <= DE_SOLZ_FREE else min((est - DE_SOLZ_FREE) * DE_SOLZ_MILD, est * DE_SOLZ_RATE)
    return round((ag - sv - est - solz) / 12, 2)

# ───────────────────────── France — revenus 2024 / IR 2025 ───────────────────
FR_PASS = 47_100.0
FR_EMP_TOT_LO, FR_EMP_DED_LO = 0.20980, 0.18131
FR_EMP_TOT_HI, FR_EMP_DED_HI = 0.19790, 0.16941
FR_PROF_RATE, FR_PROF_MIN, FR_PROF_CAP = 0.10, 495.0, 14_426.0
FR_ALLOW = 11_497.0
FR_BRACKETS = [(17_818.0, .11), (72_326.0, .30), (168_797.0, .41), (float("inf"), .45)]
FR_DECOTE_FORFAIT, FR_DECOTE_PCT, FR_DECOTE_CEIL = 889.0, 0.4525, 1_964.0

def fr_employee_net_monthly(gross_monthly: float) -> float:
    ag = gross_monthly * 12
    lo, hi = min(ag, FR_PASS), max(0.0, ag - FR_PASS)
    total = lo * FR_EMP_TOT_LO + hi * FR_EMP_TOT_HI
    ded   = lo * FR_EMP_DED_LO + hi * FR_EMP_DED_HI
    base  = ag - ded
    prof  = min(max(base * FR_PROF_RATE, FR_PROF_MIN), FR_PROF_CAP)
    taxable = max(0.0, base - prof - FR_ALLOW)
    ir = _brackets(taxable, FR_BRACKETS)
    if 0 < ir < FR_DECOTE_CEIL:                       # decote (art. 197 I-4-a CGI)
        ir = max(0.0, ir - (FR_DECOTE_FORFAIT - FR_DECOTE_PCT * ir))
    return round((ag - total - ir) / 12, 2)

# ───────────────────────── Luxembourg — 2025, class 1 ───────────────────────
# ACD tarif 2025: 0% band to 13,230; 8..18% in 2,205-wide bands 13,230..24,255? NO:
# official: 8%:13,230-15,435  9%:15,435-17,640  10%:17,640-19,845  11%:19,845-22,050
# 12%:22,050-24,255  14%:24,255-26,550  16%:26,550-28,845  18%:28,845-31,140
# 20%:31,140-33,435  22%:33,435-35,730  24%:35,730-38,025  26%:38,025-40,320
# 28%:40,320-42,615  30%:42,615-44,910  32%:44,910-47,205  34%:47,205-49,500
# 36%:49,500-51,795  38%:51,795-54,090  39%:54,090-117,450  40%:117,450-176,160
# 41%:176,160-234,870  42%:>234,870
LU_BRACKETS = [
    (13_230.0, .00), (15_435.0, .08), (17_640.0, .09), (19_845.0, .10),
    (22_050.0, .11), (24_255.0, .12), (26_550.0, .14), (28_845.0, .16),
    (31_140.0, .18), (33_435.0, .20), (35_730.0, .22), (38_025.0, .24),
    (40_320.0, .26), (42_615.0, .28), (44_910.0, .30), (47_205.0, .32),
    (49_500.0, .34), (51_795.0, .36), (54_090.0, .38), (117_450.0, .39),
    (176_160.0, .40), (234_870.0, .41), (float("inf"), .42),
]
LU_CSS_EMP, LU_CSS_CAPPED, LU_CSS_DEP = 0.1245, 0.1105, 0.0140
LU_CSS_CEILING = 5 * 2_637.79 * 12          # 5x SSM (Jan 2025) x 12  ~= 158,267
LU_FO, LU_DS = 540.0, 480.0                  # frais d'obtention + depenses speciales forfaits
LU_SOLI, LU_SOLI_HI, LU_SOLI_HI_FROM = 0.07, 0.09, 150_000.0

def lu_employee_net_monthly(gross_monthly: float) -> float:
    ag = gross_monthly * 12
    if ag <= LU_CSS_CEILING:
        css = ag * LU_CSS_EMP
    else:
        css = LU_CSS_CEILING * LU_CSS_CAPPED + ag * LU_CSS_DEP
    taxable = max(0.0, ag - css - LU_FO - LU_DS)
    tax = _brackets(taxable, LU_BRACKETS)
    soli = LU_SOLI_HI if taxable > LU_SOLI_HI_FROM else LU_SOLI
    tax *= (1 + soli)
    return round((ag - css - tax) / 12, 2)

# ───────────────────────── shared ────────────────────────────────────────────
def _brackets(x: float, schedule) -> float:
    if x <= 0: return 0.0
    tax, prev = 0.0, 0.0
    for upper, rate in schedule:
        if x <= prev: break
        tax += (min(x, upper) - prev) * rate
        prev = upper
    return tax