"""
ICM Profession Curve Comparison Script
=======================================
Compares all profession JSON data files across 11 countries to detect:
  1. Structural integrity issues (per file)
  2. Within-country outliers
  3. Cross-country alignment anomalies (growth rates, career spans, income ratios)
  4. Anchor point quality issues

Usage:
    python compare_profession_curves.py [--data-dir PATH] [--output REPORT.txt]

Defaults:
    --data-dir  ./  (looks for professions_*.json in the given directory)
    --output    icm_profession_curve_report.txt
"""

import json
import math
import glob
import os
import argparse
import statistics
from collections import defaultdict
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# Configuration / thresholds
# ─────────────────────────────────────────────────────────────────────────────

CFG = {
    # Within-country outlier detection: flag if z-score exceeds this
    "zscore_threshold": 2.5,
    # Cross-country outlier detection: flag if z-score exceeds this
    "cross_country_zscore": 2.0,
    # Anchor point income drop flagged if > this fraction of previous value
    "anchor_drop_threshold": 0.05,          # 5% drop
    # Maximum anchor point gap in years before a warning is raised
    "anchor_gap_warn_years": 12,
    # R² below this is flagged as a poor curve fit
    "r2_min": 0.95,
    # Annual income growth rate bounds (outside = suspicious)
    "growth_rate_min": -0.005,              # slight decline allowed
    "growth_rate_max": 0.12,
    # Total growth % bounds (outside = suspicious)
    "total_growth_min": -5.0,
    "total_growth_max": 300.0,
    # Career span bounds in years
    "career_span_min": 15,
    "career_span_max": 55,
    # Tolerance for consistency checks (floating-point rounding)
    "consistency_tol_pct": 0.02,            # 2%
}

SEVERITY = {"ERROR": 0, "WARN": 1, "INFO": 2}

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def load_files(data_dir: str) -> dict:
    """Load all professions_*.json files from data_dir. Returns {country: data}."""
    pattern = os.path.join(data_dir, "professions_*.json")
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(f"No professions_*.json files found in: {data_dir}")
    result = {}
    for path in files:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        country = data["metadata"]["country"]
        result[country] = data
    return result


def pct_diff(a: float, b: float) -> float:
    """Percentage difference of a relative to b. Returns 0 if b==0."""
    if b == 0:
        return 0.0
    return (a - b) / abs(b)


def zscore_outliers(values: list, labels: list, threshold: float):
    """Return list of (label, value, zscore) for outliers beyond threshold."""
    if len(values) < 3:
        return []
    mu = statistics.mean(values)
    sigma = statistics.stdev(values)
    if sigma == 0:
        return []
    return [
        (labels[i], values[i], (values[i] - mu) / sigma)
        for i in range(len(values))
        if abs((values[i] - mu) / sigma) > threshold
    ]


def iqr_outliers(values: list, labels: list, k: float = 2.2):
    """Return list of (label, value, fence) for IQR-based outliers."""
    if len(values) < 4:
        return []
    sv = sorted(values)
    n = len(sv)
    q1 = statistics.median(sv[: n // 2])
    q3 = statistics.median(sv[n // 2 + (n % 2) :])
    iqr = q3 - q1
    if iqr == 0:
        return []
    lo = q1 - k * iqr
    hi = q3 + k * iqr
    return [
        (labels[i], values[i], lo if values[i] < lo else hi)
        for i in range(len(values))
        if values[i] < lo or values[i] > hi
    ]


class Report:
    """Collects findings and renders a structured text report."""

    def __init__(self):
        self.sections = []          # (title, findings)
        self._current_section = None
        self._current_findings = []
        self.totals = defaultdict(int)

    def section(self, title: str):
        if self._current_section is not None:
            self.sections.append((self._current_section, self._current_findings))
        self._current_section = title
        self._current_findings = []

    def add(self, severity: str, message: str):
        self._current_findings.append((severity, message))
        self.totals[severity] += 1

    def _flush(self):
        if self._current_section is not None:
            self.sections.append((self._current_section, self._current_findings))
            self._current_section = None
            self._current_findings = []

    def render(self) -> str:
        self._flush()
        lines = []
        border = "=" * 80

        lines.append(border)
        lines.append("  ICM PROFESSION CURVE COMPARISON REPORT")
        lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(border)
        lines.append("")
        lines.append("SUMMARY")
        lines.append("-" * 40)
        lines.append(f"  ERRORs : {self.totals.get('ERROR', 0)}")
        lines.append(f"  WARNs  : {self.totals.get('WARN',  0)}")
        lines.append(f"  INFOs  : {self.totals.get('INFO',  0)}")
        lines.append("")

        for title, findings in self.sections:
            lines.append(border)
            lines.append(f"  {title}")
            lines.append(border)
            if not findings:
                lines.append("  ✓ No issues found.")
            else:
                for sev, msg in findings:
                    prefix = {"ERROR": "  ✗ [ERROR]", "WARN": "  ⚠ [WARN] ", "INFO": "  ℹ [INFO] "}[sev]
                    # Word-wrap long messages at 110 chars
                    full = f"{prefix} {msg}"
                    if len(full) <= 110:
                        lines.append(full)
                    else:
                        indent = " " * (len(prefix) + 1)
                        words = full.split()
                        cur = ""
                        for w in words:
                            if len(cur) + len(w) + 1 > 110:
                                lines.append(cur)
                                cur = indent + w
                            else:
                                cur = (cur + " " + w) if cur else w
                        if cur:
                            lines.append(cur)
            lines.append("")

        lines.append(border)
        lines.append("  END OF REPORT")
        lines.append(border)
        return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Check 1 — Metadata & file inventory
# ─────────────────────────────────────────────────────────────────────────────

def check_metadata(report: Report, all_data: dict):
    report.section("1. METADATA & FILE INVENTORY")

    countries = sorted(all_data.keys())
    report.add("INFO", f"Files loaded: {len(countries)} countries — {', '.join(countries)}")

    for country, data in sorted(all_data.items()):
        meta = data["metadata"]
        profs = data["professions"]
        declared = meta.get("total_professions", "?")
        actual = len(profs)
        currency = meta.get("currency", "?")
        ref_year = meta.get("reference_year", "?")

        report.add("INFO", f"{country}: {actual} professions | currency={currency} | ref_year={ref_year}")

        if declared != actual:
            report.add(
                "ERROR",
                f"{country}: metadata.total_professions={declared} but {actual} profession entries found.",
            )

    # Flag non-EUR countries (requires normalization for cross-country income comparison)
    non_eur = [c for c, d in all_data.items() if d["metadata"]["currency"] != "EUR"]
    if non_eur:
        report.add(
            "INFO",
            f"Non-EUR currencies detected in: {', '.join(sorted(non_eur))}. "
            "Income-level cross-country comparisons are done on normalized ratios only.",
        )


# ─────────────────────────────────────────────────────────────────────────────
# Check 2 — Structural integrity (per profession, per country)
# ─────────────────────────────────────────────────────────────────────────────

def check_structural_integrity(report: Report, all_data: dict):
    report.section("2. STRUCTURAL INTEGRITY (per profession, per country)")

    for country, data in sorted(all_data.items()):
        issues_found = 0
        for prof in data["professions"]:
            name = prof["name"]
            prefix = f"{country} / {name}"

            # ── Age fields ──────────────────────────────────────────────────
            age_start = prof.get("age_of_start")
            age_ret = prof.get("age_of_retirement")
            career_span = prof.get("career_span_years")

            if age_start is not None and age_ret is not None:
                if age_ret <= age_start:
                    report.add("ERROR", f"{prefix}: age_of_retirement ({age_ret}) ≤ age_of_start ({age_start}).")
                    issues_found += 1
                else:
                    expected_span = age_ret - age_start
                    if career_span is not None and abs(career_span - expected_span) > 1:
                        report.add(
                            "WARN",
                            f"{prefix}: career_span_years={career_span} but "
                            f"age_of_retirement - age_of_start = {expected_span}.",
                        )
                        issues_found += 1

            if career_span is not None:
                if career_span < CFG["career_span_min"]:
                    report.add("WARN", f"{prefix}: career_span_years={career_span} is unusually short (<{CFG['career_span_min']}).")
                    issues_found += 1
                elif career_span > CFG["career_span_max"]:
                    report.add("WARN", f"{prefix}: career_span_years={career_span} is unusually long (>{CFG['career_span_max']}).")
                    issues_found += 1

            # ── Income fields ────────────────────────────────────────────────
            inc_start = prof.get("income_at_start")
            inc_peak = prof.get("income_at_peak")
            inc_ret = prof.get("income_at_retirement")
            inc_retired = prof.get("income_when_retired")

            if inc_start is not None and inc_peak is not None:
                if inc_peak < inc_start * (1 - CFG["consistency_tol_pct"]):
                    report.add(
                        "WARN",
                        f"{prefix}: income_at_peak ({inc_peak:.0f}) < income_at_start ({inc_start:.0f}).",
                    )
                    issues_found += 1

            if inc_ret is not None and inc_retired is not None:
                if inc_ret < inc_retired * (1 - CFG["consistency_tol_pct"]):
                    report.add(
                        "WARN",
                        f"{prefix}: income_at_retirement ({inc_ret:.0f}) < income_when_retired ({inc_retired:.0f}).",
                    )
                    issues_found += 1

            # ── Growth rate ──────────────────────────────────────────────────
            growth = prof.get("income_growth_per_year")
            if growth is not None:
                if growth < CFG["growth_rate_min"] or growth > CFG["growth_rate_max"]:
                    report.add(
                        "WARN",
                        f"{prefix}: income_growth_per_year={growth:.4f} is outside "
                        f"[{CFG['growth_rate_min']}, {CFG['growth_rate_max']}].",
                    )
                    issues_found += 1

            # ── Total growth % ───────────────────────────────────────────────
            tg = prof.get("total_growth_percent")
            if tg is not None:
                if tg < CFG["total_growth_min"] or tg > CFG["total_growth_max"]:
                    report.add(
                        "WARN",
                        f"{prefix}: total_growth_percent={tg:.1f}% is outside "
                        f"[{CFG['total_growth_min']}, {CFG['total_growth_max']}].",
                    )
                    issues_found += 1

            # ── Total growth consistency with income_at_start / income_at_peak ──
            if inc_start and inc_peak and tg is not None and inc_start > 0:
                implied_tg = (inc_peak - inc_start) / inc_start * 100
                if abs(pct_diff(tg, implied_tg)) > CFG["consistency_tol_pct"] * 5:
                    report.add(
                        "WARN",
                        f"{prefix}: total_growth_percent={tg:.1f}% but "
                        f"(income_at_peak - income_at_start) / income_at_start = {implied_tg:.1f}%.",
                    )
                    issues_found += 1

            # ── Anchor points ────────────────────────────────────────────────
            curve = prof.get("income_curve", {})
            anchors = curve.get("anchor_points", [])
            if not anchors:
                report.add("WARN", f"{prefix}: income_curve has no anchor_points.")
                issues_found += 1
                continue

            prev_age = None
            prev_income = None
            for i, pt in enumerate(anchors):
                age = pt.get("age")
                income = pt.get("gross_monthly")

                if age is None or income is None:
                    report.add("ERROR", f"{prefix}: anchor_point[{i}] missing 'age' or 'gross_monthly'.")
                    issues_found += 1
                    continue

                # Age monotonicity
                if prev_age is not None:
                    if age <= prev_age:
                        report.add(
                            "ERROR",
                            f"{prefix}: anchor_point ages not strictly increasing "
                            f"(index {i-1}→{i}: age {prev_age}→{age}).",
                        )
                        issues_found += 1
                    elif age - prev_age > CFG["anchor_gap_warn_years"]:
                        report.add(
                            "WARN",
                            f"{prefix}: large anchor gap between age {prev_age} and {age} "
                            f"({age - prev_age} years).",
                        )
                        issues_found += 1

                # Income drop check
                if prev_income is not None and income < prev_income * (1 - CFG["anchor_drop_threshold"]):
                    report.add(
                        "WARN",
                        f"{prefix}: income drops from {prev_income:.0f} at age {prev_age} "
                        f"to {income:.0f} at age {age} "
                        f"(−{(1 - income/prev_income)*100:.1f}%).",
                    )
                    issues_found += 1

                prev_age = age
                prev_income = income

            # First anchor point vs income_at_start
            first_anchor_income = anchors[0].get("gross_monthly")
            if first_anchor_income is not None and inc_start is not None:
                if abs(pct_diff(first_anchor_income, inc_start)) > CFG["consistency_tol_pct"]:
                    report.add(
                        "WARN",
                        f"{prefix}: first anchor_point gross_monthly={first_anchor_income:.0f} "
                        f"differs from income_at_start={inc_start:.0f} "
                        f"({pct_diff(first_anchor_income, inc_start)*100:+.1f}%).",
                    )
                    issues_found += 1

            # R² check
            fitted = curve.get("fitted_curve", {})
            r2 = fitted.get("r_squared")
            if r2 is not None and r2 < CFG["r2_min"]:
                report.add(
                    "WARN",
                    f"{prefix}: fitted_curve r_squared={r2:.4f} < {CFG['r2_min']} (poor fit).",
                )
                issues_found += 1

        if issues_found == 0:
            report.add("INFO", f"{country}: all {len(data['professions'])} professions pass structural checks.")


# ─────────────────────────────────────────────────────────────────────────────
# Check 3 — Within-country outlier detection
# ─────────────────────────────────────────────────────────────────────────────

def check_within_country_outliers(report: Report, all_data: dict):
    report.section("3. WITHIN-COUNTRY OUTLIERS")

    METRICS = [
        ("income_at_start",       "Income at start (gross monthly)"),
        ("income_at_peak",        "Income at peak (gross monthly)"),
        ("income_growth_per_year","Annual income growth rate"),
        ("total_growth_percent",  "Total growth %"),
        ("career_span_years",     "Career span (years)"),
        ("age_of_start",          "Age of career start"),
        ("age_of_retirement",     "Age of retirement"),
    ]

    for country, data in sorted(all_data.items()):
        country_issues = 0
        profs = data["professions"]

        for field, label in METRICS:
            values = []
            names = []
            for p in profs:
                v = p.get(field)
                if v is not None:
                    values.append(float(v))
                    names.append(p["name"])

            if len(values) < 4:
                continue

            outliers = zscore_outliers(values, names, CFG["zscore_threshold"])
            mu = statistics.mean(values)
            sigma = statistics.stdev(values)

            for prof_name, val, z in outliers:
                report.add(
                    "WARN",
                    f"{country} / {prof_name}: {label} = {val:.3g} "
                    f"(z={z:+.2f}, mean={mu:.3g}, σ={sigma:.3g}).",
                )
                country_issues += 1

        # Peak-to-start ratio outliers (currency-neutral)
        ratios = []
        ratio_names = []
        for p in profs:
            s = p.get("income_at_start")
            pk = p.get("income_at_peak")
            if s and pk and s > 0:
                ratios.append(pk / s)
                ratio_names.append(p["name"])
        for prof_name, val, z in zscore_outliers(ratios, ratio_names, CFG["zscore_threshold"]):
            report.add(
                "WARN",
                f"{country} / {prof_name}: income_at_peak/income_at_start ratio = {val:.3f} "
                f"(z={z:+.2f}).",
            )
            country_issues += 1

        if country_issues == 0:
            report.add("INFO", f"{country}: no within-country outliers detected.")


# ─────────────────────────────────────────────────────────────────────────────
# Check 4 — Cross-country alignment (currency-normalised)
# ─────────────────────────────────────────────────────────────────────────────

def check_cross_country_alignment(report: Report, all_data: dict):
    report.section("4. CROSS-COUNTRY ALIGNMENT (currency-normalised ratios)")

    # Build per-country median income_at_start for normalisation
    country_median_start = {}
    for country, data in all_data.items():
        starts = [p["income_at_start"] for p in data["professions"] if p.get("income_at_start")]
        if starts:
            country_median_start[country] = statistics.median(starts)

    report.add(
        "INFO",
        "Normalisation baseline: each profession's income expressed as a ratio to "
        "its country's median income_at_start across all professions.",
    )
    for c, med in sorted(country_median_start.items()):
        currency = all_data[c]["metadata"]["currency"]
        report.add("INFO", f"  {c}: median income_at_start = {med:,.0f} {currency}")

    # Collect all profession names that appear in ≥3 countries
    name_to_country_data = defaultdict(dict)
    for country, data in all_data.items():
        med = country_median_start.get(country)
        if not med:
            continue
        for p in data["professions"]:
            name = p["name"]
            name_to_country_data[name][country] = p

    report.add("INFO", "")

    # Cross-country metrics (normalised where needed)
    CROSS_METRICS = [
        ("income_growth_per_year", "Annual growth rate",       False),
        ("total_growth_percent",   "Total growth %",           False),
        ("career_span_years",      "Career span (years)",      False),
        ("age_of_start",           "Age of start",             False),
        ("age_of_retirement",      "Age of retirement",        False),
    ]
    # Income metrics use normalised ratio
    INCOME_METRICS = [
        ("income_at_start", "Normalised income at start (× country median)"),
        ("income_at_peak",  "Normalised income at peak (× country median)"),
    ]

    cross_issues = 0

    for prof_name, country_map in sorted(name_to_country_data.items()):
        if len(country_map) < 3:
            continue  # not enough data points for meaningful comparison

        for field, label, _ in CROSS_METRICS:
            values = []
            countries = []
            for c, p in country_map.items():
                v = p.get(field)
                if v is not None:
                    values.append(float(v))
                    countries.append(c)
            for c_name, val, z in zscore_outliers(values, countries, CFG["cross_country_zscore"]):
                mu = statistics.mean(values)
                report.add(
                    "WARN",
                    f"Cross-country / {prof_name}: {label} in {c_name} = {val:.3g} "
                    f"(z={z:+.2f}, cross-country mean={mu:.3g}; "
                    f"countries compared: {', '.join(countries)}).",
                )
                cross_issues += 1

        for field, label in INCOME_METRICS:
            values = []
            countries = []
            for c, p in country_map.items():
                v = p.get(field)
                med = country_median_start.get(c)
                if v is not None and med:
                    values.append(float(v) / med)
                    countries.append(c)
            for c_name, val, z in zscore_outliers(values, countries, CFG["cross_country_zscore"]):
                mu = statistics.mean(values)
                report.add(
                    "WARN",
                    f"Cross-country / {prof_name}: {label} in {c_name} = {val:.3f}× "
                    f"(z={z:+.2f}, cross-country mean={mu:.3f}×; "
                    f"countries compared: {', '.join(countries)}).",
                )
                cross_issues += 1

    if cross_issues == 0:
        report.add("INFO", "No cross-country outliers detected across shared professions.")


# ─────────────────────────────────────────────────────────────────────────────
# Check 5 — Profession coverage matrix
# ─────────────────────────────────────────────────────────────────────────────

def check_coverage(report: Report, all_data: dict):
    report.section("5. PROFESSION COVERAGE MATRIX")

    countries = sorted(all_data.keys())
    name_to_countries = defaultdict(set)
    for country, data in all_data.items():
        for p in data["professions"]:
            name_to_countries[p["name"]].add(country)

    all_names = sorted(name_to_countries.keys())
    n_countries = len(countries)

    in_all = [n for n in all_names if len(name_to_countries[n]) == n_countries]
    report.add("INFO", f"Professions present in ALL {n_countries} countries ({len(in_all)}): {', '.join(in_all)}")
    report.add("INFO", "")

    # Coverage summary table
    report.add("INFO", f"{'Profession':<40} {'#countries':>10}  {'Missing from'}")
    report.add("INFO", "-" * 80)
    for name in all_names:
        present = name_to_countries[name]
        missing = sorted(set(countries) - present)
        n = len(present)
        if missing:
            report.add(
                "INFO",
                f"{name:<40} {n:>10}  missing: {', '.join(missing)}",
            )

    # Country-level unique professions (only in one country)
    for country in countries:
        unique = [n for n in all_names if name_to_countries[n] == {country}]
        if unique:
            report.add(
                "INFO",
                f"{country}: {len(unique)} profession(s) unique to this country — "
                f"{', '.join(unique)}",
            )


# ─────────────────────────────────────────────────────────────────────────────
# Check 6 — Anchor point quality deep-dive
# ─────────────────────────────────────────────────────────────────────────────

def check_anchor_quality(report: Report, all_data: dict):
    report.section("6. ANCHOR POINT QUALITY DEEP-DIVE")

    for country, data in sorted(all_data.items()):
        issues = 0
        for prof in data["professions"]:
            name = prof["name"]
            prefix = f"{country} / {name}"
            anchors = prof.get("income_curve", {}).get("anchor_points", [])
            if len(anchors) < 2:
                report.add("WARN", f"{prefix}: fewer than 2 anchor points ({len(anchors)}).")
                issues += 1
                continue

            ages = [pt["age"] for pt in anchors if "age" in pt]
            incomes = [pt["gross_monthly"] for pt in anchors if "gross_monthly" in pt]

            # Span coverage
            age_start = prof.get("age_of_start")
            age_ret = prof.get("age_of_retirement")
            if age_start and ages and ages[0] != age_start:
                report.add(
                    "WARN",
                    f"{prefix}: first anchor age ({ages[0]}) ≠ age_of_start ({age_start}).",
                )
                issues += 1
            if age_ret and ages and ages[-1] != age_ret:
                report.add(
                    "WARN",
                    f"{prefix}: last anchor age ({ages[-1]}) ≠ age_of_retirement ({age_ret}).",
                )
                issues += 1

            # Count of anchor points
            if len(anchors) < 5:
                report.add(
                    "INFO",
                    f"{prefix}: only {len(anchors)} anchor points — consider adding more for accuracy.",
                )

            # Plateau detection (last N points within 1%)
            if len(incomes) >= 4:
                last4 = incomes[-4:]
                rng = max(last4) - min(last4)
                if rng / max(last4) < 0.01:
                    report.add(
                        "INFO",
                        f"{prefix}: last 4 anchor points are nearly flat (range {rng:.0f}) — "
                        "verify this reflects expected late-career plateau.",
                    )

        if issues == 0:
            report.add("INFO", f"{country}: all anchor point sets pass quality checks.")


# ─────────────────────────────────────────────────────────────────────────────
# Check 7 — Employment type distribution
# ─────────────────────────────────────────────────────────────────────────────

def check_employment_types(report: Report, all_data: dict):
    report.section("7. EMPLOYMENT TYPE DISTRIBUTION")

    for country, data in sorted(all_data.items()):
        from collections import Counter
        dist = Counter(p.get("employment_type", "UNKNOWN") for p in data["professions"])
        report.add(
            "INFO",
            f"{country}: " + "  |  ".join(f"{k}={v}" for k, v in sorted(dist.items())),
        )


# ─────────────────────────────────────────────────────────────────────────────
# Check 8 — R² distribution summary
# ─────────────────────────────────────────────────────────────────────────────

def check_r2_distribution(report: Report, all_data: dict):
    report.section("8. CURVE FIT QUALITY (R² DISTRIBUTION)")

    for country, data in sorted(all_data.items()):
        r2s = []
        poor = []
        for p in data["professions"]:
            r2 = p.get("income_curve", {}).get("fitted_curve", {}).get("r_squared")
            if r2 is not None:
                r2s.append(r2)
                if r2 < CFG["r2_min"]:
                    poor.append((p["name"], r2))
        if not r2s:
            report.add("WARN", f"{country}: no r_squared values found.")
            continue

        mn = min(r2s)
        mx = max(r2s)
        med = statistics.median(r2s)
        below = len([v for v in r2s if v < CFG["r2_min"]])
        report.add(
            "INFO",
            f"{country}: n={len(r2s)} | min={mn:.4f} | median={med:.4f} | max={mx:.4f} "
            f"| below {CFG['r2_min']}: {below}",
        )
        for pname, r2 in sorted(poor, key=lambda x: x[1]):
            report.add("WARN", f"  {country} / {pname}: r_squared = {r2:.4f}")


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="ICM Profession Curve Comparison Script")
    parser.add_argument(
        "--data-dir",
        default=".",
        help="Directory containing professions_*.json files (default: current directory)",
    )
    parser.add_argument(
        "--output",
        default="icm_profession_curve_report.txt",
        help="Output report file (default: icm_profession_curve_report.txt)",
    )
    args = parser.parse_args()

    print(f"Loading files from: {os.path.abspath(args.data_dir)}")
    all_data = load_files(args.data_dir)
    print(f"Loaded {len(all_data)} country files: {', '.join(sorted(all_data.keys()))}")

    report = Report()

    print("Running checks...")
    check_metadata(report, all_data)
    check_structural_integrity(report, all_data)
    check_within_country_outliers(report, all_data)
    check_cross_country_alignment(report, all_data)
    check_coverage(report, all_data)
    check_anchor_quality(report, all_data)
    check_employment_types(report, all_data)
    check_r2_distribution(report, all_data)

    output = report.render()

    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(output)

    print(output)
    print(f"\nReport written to: {os.path.abspath(args.output)}")
    print(f"Totals — ERRORs: {report.totals.get('ERROR',0)} | "
          f"WARNs: {report.totals.get('WARN',0)} | "
          f"INFOs: {report.totals.get('INFO',0)}")


if __name__ == "__main__":
    main()