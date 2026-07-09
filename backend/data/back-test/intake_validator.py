#!/usr/bin/env python3
"""
intake_validator.py — pre-flight validation for partner client CSVs.

Run this the moment a data partner delivers a client file, BEFORE any
scoring run:

    python intake_validator.py --csv partner_delivery.csv
    python intake_validator.py --csv partner_delivery.csv --output report.json

Exit code 0 → file is scoreable (warnings possible, listed in the report).
Exit code 1 → structural errors; fix the file (or the mapping) first.

The checks mirror what backtest_runner.run_backtest will actually do with
each field, plus pilot-specific rules from the item-11 correction
(docs/ICM_Counterfactual_Rent_Audit.md §7). The goal: every problem a
delivery has is named here, once, with row numbers — not discovered as a
scatter of simulation errors halfway through a scoring run.

Checks
------
ERRORS (block scoring):
  E1  Required column missing: client_id, date_of_birth, mortgage_amount,
      mortgage_rate, mortgage_months.
  E2  date_of_birth unparseable, or client outside age 18–80 at origination.
  E3  origination_date unparseable (when present) or before date_of_birth.
  E4  mortgage_amount not in (0, 5 000 000]; mortgage_rate not in (0, 0.15);
      mortgage_months not in [12, 480].
  E5  gross_monthly_income (when present) not in (0, 100 000].
  E6  current_monthly_rent (when present) unparseable or negative.
  E7  borrower_type (when present) not FTB/OTHER/BTL/empty.
  E8  Duplicate client_id.

WARNINGS (scoring proceeds; quality flags for the pilot):
  W1  Recommended column absent (gender, profession, income_type,
      gross_monthly_income, origination_date, country, dependants,
      mortgage_own_funds).
  W2  PILOT: current_monthly_rent column absent entirely — the item-11
      correction will fall back to imputation for every FTB. Ask the
      partner for the field; banks hold it (audit doc §4).
  W3  PILOT: current_monthly_rent present but empty for a large share of
      rows (imputation fallback rate is reported).
  W4  borrower_type column absent — segments will be inferred from
      declared products rather than taken from the bank's own flag.
  W5  country other than BE present — cross-sell calibration is BE-only
      (handover item B6); non-BE rows score with uncalibrated priors.
  W6  realised_revenue_5yr fill rate (readiness for --mode correlate).
  W7  own funds exceed 60% of credit (possible column swap / unit issue).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date, datetime
from pathlib import Path

REQUIRED = ["client_id", "date_of_birth", "mortgage_amount",
            "mortgage_rate", "mortgage_months"]
RECOMMENDED = ["gender", "profession", "income_type", "gross_monthly_income",
               "origination_date", "country", "dependants",
               "mortgage_own_funds"]
SEGMENTS = {"FTB", "OTHER", "BTL"}


def _parse_date(s: str) -> date | None:
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def _parse_float(s: str) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


def validate(csv_path: Path) -> dict:
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        header = reader.fieldnames or []
        rows = list(reader)

    errors: list[str] = []
    warnings: list[str] = []

    # E1 — required columns
    for col in REQUIRED:
        if col not in header:
            errors.append(f"E1 missing required column: {col}")
    # W1 — recommended columns
    for col in RECOMMENDED:
        if col not in header:
            warnings.append(f"W1 recommended column absent: {col} "
                            f"(runner default will apply)")
    # W2 / W4 — pilot columns
    has_rent = "current_monthly_rent" in header
    if not has_rent:
        warnings.append("W2 PILOT: current_monthly_rent column absent — "
                        "item-11 correction falls back to imputation for "
                        "every FTB. Request the field from the partner.")
    has_seg = "borrower_type" in header
    if not has_seg:
        warnings.append("W4 borrower_type column absent — segments will be "
                        "inferred, not taken from the bank's flag.")

    if errors:
        # Structural: row checks would be noise on top of missing columns.
        return {"file": str(csv_path), "n_rows": len(rows),
                "errors": errors, "warnings": warnings, "scoreable": False}

    seen_ids: dict[str, int] = {}
    rent_filled = 0
    revenue_filled = 0
    non_be = 0

    for i, row in enumerate(rows, start=2):  # header is line 1
        cid = (row.get("client_id") or "").strip() or f"row_{i}"
        if cid in seen_ids:
            errors.append(f"E8 line {i}: duplicate client_id {cid!r} "
                          f"(first seen line {seen_ids[cid]})")
        else:
            seen_ids[cid] = i

        dob = _parse_date(row.get("date_of_birth", ""))
        if dob is None:
            errors.append(f"E2 line {i} ({cid}): unparseable date_of_birth "
                          f"{row.get('date_of_birth')!r}")

        orig_raw = (row.get("origination_date") or "").strip()
        orig = _parse_date(orig_raw) if orig_raw else None
        if orig_raw and orig is None:
            errors.append(f"E3 line {i} ({cid}): unparseable "
                          f"origination_date {orig_raw!r}")
        if dob and orig:
            if orig <= dob:
                errors.append(f"E3 line {i} ({cid}): origination_date on or "
                              f"before date_of_birth")
            else:
                age = (orig - dob).days / 365.25
                if not (18.0 <= age <= 80.0):
                    errors.append(f"E2 line {i} ({cid}): age at origination "
                                  f"{age:.1f} outside 18–80")

        amt = _parse_float(row.get("mortgage_amount", ""))
        if amt is None or not (0.0 < amt <= 5_000_000.0):
            errors.append(f"E4 line {i} ({cid}): mortgage_amount "
                          f"{row.get('mortgage_amount')!r} not in (0, 5M]")
        rate = _parse_float(row.get("mortgage_rate", ""))
        if rate is None or not (0.0 < rate < 0.15):
            errors.append(f"E4 line {i} ({cid}): mortgage_rate "
                          f"{row.get('mortgage_rate')!r} not in (0, 0.15) — "
                          f"decimal expected (0.019 = 1.9%)")
        months = _parse_float(row.get("mortgage_months", ""))
        if months is None or not (12 <= months <= 480):
            errors.append(f"E4 line {i} ({cid}): mortgage_months "
                          f"{row.get('mortgage_months')!r} not in [12, 480]")

        gmi_raw = (row.get("gross_monthly_income") or "").strip()
        if gmi_raw:
            gmi = _parse_float(gmi_raw)
            if gmi is None or not (0.0 < gmi <= 100_000.0):
                errors.append(f"E5 line {i} ({cid}): gross_monthly_income "
                              f"{gmi_raw!r} not in (0, 100k]")

        if has_rent:
            rent_raw = (row.get("current_monthly_rent") or "").strip()
            if rent_raw:
                rent = _parse_float(rent_raw)
                if rent is None or rent < 0.0:
                    errors.append(f"E6 line {i} ({cid}): "
                                  f"current_monthly_rent {rent_raw!r} "
                                  f"unparseable or negative")
                else:
                    rent_filled += 1

        if has_seg:
            seg = (row.get("borrower_type") or "").strip().upper()
            if seg and seg not in SEGMENTS:
                errors.append(f"E7 line {i} ({cid}): borrower_type {seg!r} "
                              f"not FTB/OTHER/BTL/empty")

        of = _parse_float(row.get("mortgage_own_funds", ""))
        if of is not None and amt is not None and amt > 0 and of > 0.6 * amt:
            warnings.append(f"W7 line {i} ({cid}): own funds "
                            f"{of:,.0f} > 60% of credit {amt:,.0f} — "
                            f"check column mapping/units")

        if (row.get("country") or "BE").strip().upper() not in ("", "BE"):
            non_be += 1
        if (row.get("realised_revenue_5yr") or "").strip():
            revenue_filled += 1

    n = len(rows)
    if has_rent and n:
        fill = rent_filled / n
        if fill < 0.5:
            warnings.append(f"W3 PILOT: current_monthly_rent filled for only "
                            f"{rent_filled}/{n} rows ({fill:.0%}) — "
                            f"imputation fallback will apply to the rest")
    if non_be:
        warnings.append(f"W5 {non_be}/{n} rows are non-BE — cross-sell "
                        f"calibration is BE-only (item B6)")
    if n:
        warnings.append(f"W6 realised_revenue_5yr filled for "
                        f"{revenue_filled}/{n} rows "
                        f"({(revenue_filled / n):.0%}) — correlate-mode "
                        f"readiness")

    return {"file": str(csv_path), "n_rows": n, "errors": errors,
            "warnings": warnings, "scoreable": not errors}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ICM partner CSV pre-flight")
    ap.add_argument("--csv", required=True, type=Path)
    ap.add_argument("--output", type=Path, default=None,
                    help="write the full report as JSON")
    args = ap.parse_args(argv)

    report = validate(args.csv)

    print(f"\nICM intake validation — {report['file']}")
    print(f"  rows: {report['n_rows']}")
    print(f"  errors: {len(report['errors'])}")
    for e in report["errors"][:50]:
        print(f"    ✗ {e}")
    if len(report["errors"]) > 50:
        print(f"    … {len(report['errors']) - 50} more (see --output)")
    print(f"  warnings: {len(report['warnings'])}")
    for w in report["warnings"]:
        print(f"    ⚠ {w}")
    print(f"  VERDICT: {'SCOREABLE' if report['scoreable'] else 'BLOCKED'}\n")

    if args.output:
        args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"  report written: {args.output}")

    return 0 if report["scoreable"] else 1


if __name__ == "__main__":
    sys.exit(main())
