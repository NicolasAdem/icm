"""
input_validator.py — ICM Request Validation Layer
Enhancement 07: Input Validation and Structured Error Handling

Provides validate_simulate_request(data) -> list[str].

Rules enforced:
  - Birth date presence and plausibility
  - Gender normalisation check
  - Dependants non-negative integer
  - Income amount and fraction-of-time range
  - Project fields (credit, own funds, rate, maturity) when hasProject=True
  - All balance / rate fields within permitted ranges
  - Minimum age >= AgeOfStart (consistent with app.py _validate_birth_date_age)
  - No traceback is ever returned to callers from this module

Usage:
    from input_validator import validate_simulate_request

    errors = validate_simulate_request(request_data, age_of_start=25)
    if errors:
        return jsonify({"errors": errors}), 400
"""

from __future__ import annotations

import datetime
from typing import Any

# Import the single source of truth for supported country codes.
# A local fallback tuple is used only if the registry import fails (e.g. in
# isolated unit-test environments where the engines package is not on the path).
try:
    from engines.tax.tax_engine_registry import SUPPORTED_COUNTRIES as _REGISTRY_COUNTRIES
    _SUPPORTED_COUNTRIES_SET: tuple[str, ...] = tuple(_REGISTRY_COUNTRIES)
except ImportError:  # pragma: no cover
    _SUPPORTED_COUNTRIES_SET = (
        "BE", "NL", "DE", "FR", "LU", "DK",
        "GB", "SE", "NO", "AT", "CH",
        "ES", "IT", "PL", "IE", "US",
    )


# ── Helpers ────────────────────────────────────────────────────────────────────

def _is_numeric(value: Any) -> bool:
    """Return True when value can be losslessly converted to float."""
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


# ── Current year for age bound checks ─────────────────────────────────────────

def _current_year() -> int:
    return datetime.date.today().year


def _age_from_date(birth_date: datetime.date) -> float:
    """
    Return age in fractional years, using the same day-precision formula as
    app.py's _validate_birth_date_age().  This keeps both validation layers
    consistent: a client who is exactly AgeOfStart today passes both checks.
    """
    today = datetime.date.today()
    return (today - birth_date).days / 365.25


# ══════════════════════════════════════════════════════════════════════════════
# Core validator
# ══════════════════════════════════════════════════════════════════════════════

def validate_simulate_request(data: dict, age_of_start: int = 25) -> list[str]:
    """
    Validate the JSON body sent to /simulate (and /price).

    Parameters
    ----------
    data : dict
        Parsed JSON body of the request.
    age_of_start : int, optional
        Minimum client age accepted by the model.  Defaults to 25, which
        matches the universal scaffold value in parameters.json.  app.py
        passes the resolved value from the merged per-request Parameters
        object so institution- or country-specific overrides are respected.

    Returns a list of human-readable error strings.
    An empty list means all checks passed.

    Does NOT raise — callers inspect the list and decide how to respond.
    """
    errors: list[str] = []

    if not isinstance(data, dict):
        errors.append("Request body must be a JSON object.")
        return errors  # Nothing else can be checked

    # ── 1. Birth date ─────────────────────────────────────────────────────────
    birth_date_raw = data.get("birthDate")
    birth_year_raw = data.get("birthYear")

    # Track whether we successfully parsed a full date so we can run the
    # AgeOfStart check (section 1b) with day precision.
    _parsed_birth_date: datetime.date | None = None

    if birth_date_raw is None and birth_year_raw is None:
        errors.append(
            "Missing birth date: supply 'birthDate' (ISO string, e.g. '1978-10-21') "
            "or at minimum 'birthYear' (integer)."
        )
    elif birth_date_raw is not None:
        # Validate full ISO date string
        try:
            parsed = datetime.date.fromisoformat(str(birth_date_raw).strip())
            _parsed_birth_date = parsed
            current_year = _current_year()
            if parsed.year < 1900:
                errors.append(
                    f"'birthDate' year {parsed.year} is implausibly old (minimum: 1900)."
                )
            if parsed.year > current_year - 18:
                errors.append(
                    f"'birthDate' implies the client is under 18 (year {parsed.year}, "
                    f"minimum birth year for an adult: {current_year - 18})."
                )
        except ValueError:
            errors.append(
                f"'birthDate' value '{birth_date_raw}' is not a valid ISO date string "
                f"(expected format: 'YYYY-MM-DD')."
            )
    else:
        # birthYear provided — validate it
        if not _is_numeric(birth_year_raw):
            errors.append(
                f"'birthYear' must be an integer, got '{birth_year_raw}'."
            )
        else:
            year = _as_int(birth_year_raw)
            current_year = _current_year()
            if year < 1900:
                errors.append(
                    f"'birthYear' {year} is implausibly old (minimum: 1900)."
                )
            if year > current_year - 18:
                errors.append(
                    f"'birthYear' {year} implies the client is under 18 "
                    f"(maximum: {current_year - 18})."
                )
            else:
                # Best-effort date for AgeOfStart check when only year is given.
                # Use July 1 (mid-year), matching app.py's _parse_birth_date()
                # fallback so the two validation layers stay in sync.
                _parsed_birth_date = datetime.date(year, 7, 1)

        # Optional month / day components — validate only when present
        birth_month_raw = data.get("birthMonth")
        birth_day_raw   = data.get("birthDay")

        if birth_month_raw is not None:
            if not _is_numeric(birth_month_raw) or not (1 <= _as_int(birth_month_raw) <= 12):
                errors.append(
                    f"'birthMonth' must be an integer between 1 and 12, "
                    f"got '{birth_month_raw}'."
                )

        if birth_day_raw is not None:
            if not _is_numeric(birth_day_raw) or not (1 <= _as_int(birth_day_raw) <= 31):
                errors.append(
                    f"'birthDay' must be an integer between 1 and 31, "
                    f"got '{birth_day_raw}'."
                )
            elif birth_month_raw is not None and _is_numeric(birth_month_raw):
                # Cross-validate day/month combinations to reject impossible dates
                # (e.g. February 30, April 31).  Use a non-leap year for the check
                # so that Feb 29 is also caught as generally invalid.  app.py
                # silently clamps such dates; the validator should reject them.
                month = _as_int(birth_month_raw)
                day   = _as_int(birth_day_raw)
                import calendar
                _, days_in_month = calendar.monthrange(2001, month)  # 2001 = non-leap
                if day > days_in_month:
                    errors.append(
                        f"'birthDay' {day} is not valid for month {month} "
                        f"(month {month} has at most {days_in_month} days)."
                    )

    # ── 1b. Minimum age — AgeOfStart ──────────────────────────────────────────
    # Mirrors the logic in app.py _validate_birth_date_age() so that malformed
    # requests are rejected here, before _build_input() is ever called.
    # The check is skipped when _parsed_birth_date is None (birth date was
    # already flagged as invalid above — no need to pile on a second error).
    if _parsed_birth_date is not None:
        age_years = _age_from_date(_parsed_birth_date)
        if age_years < age_of_start:
            errors.append(
                f"Client age {age_years:.1f} years is below the model's minimum "
                f"starting age of {age_of_start}. Please supply a date of birth "
                f"for a client who is at least {age_of_start} years old."
            )

    # ── 2. Gender ─────────────────────────────────────────────────────────────
    gender = data.get("gender")
    if gender is not None and gender not in ("Male", "Female"):
        errors.append(
            f"'gender' must be 'Male' or 'Female' when supplied, got '{gender}'."
        )

    # ── 2b. Country ───────────────────────────────────────────────────────────
    # Optional field — defaults to "BE" when absent (full backward compatibility).
    # Accepted values are sourced from tax_engine_registry.SUPPORTED_COUNTRIES
    # so that adding a new country to the registry is a one-line change.
    country_raw = data.get("country")
    if country_raw is not None:
        if str(country_raw).upper().strip() not in _SUPPORTED_COUNTRIES_SET:
            errors.append(
                f"'country' must be one of {', '.join(_SUPPORTED_COUNTRIES_SET)} when supplied, "
                f"got '{country_raw}'."
            )

    # ── 3. Dependants ─────────────────────────────────────────────────────────
    dependants_raw = data.get("dependants")
    if dependants_raw is not None:
        if not _is_numeric(dependants_raw) or _as_int(dependants_raw) < 0:
            errors.append(
                f"'dependants' must be a non-negative integer, got '{dependants_raw}'."
            )

    # ── 4. Income — legacy flat fields ───────────────────────────────────────
    income_amount_raw = data.get("incomeAmount")
    if income_amount_raw is not None:
        if not _is_numeric(income_amount_raw) or _as_float(income_amount_raw) <= 0:
            errors.append(
                f"'incomeAmount' must be a positive number when supplied, "
                f"got '{income_amount_raw}'."
            )

    fraction_raw = data.get("fractionOfTime")
    if fraction_raw is not None:
        f = _as_float(fraction_raw, -1.0)
        if not _is_numeric(fraction_raw) or not (0.0 <= f <= 1.0):
            errors.append(
                f"'fractionOfTime' must be a number between 0.0 and 1.0, "
                f"got '{fraction_raw}'."
            )

    # ── 4a-ii. At least one income source required ────────────────────────────
    # If neither incomeAmount nor incomeList is supplied, app.py silently
    # defaults to €2,500.  Reject this at the boundary so the caller always
    # receives an explicit error instead of a mystery default result.
    _income_list_check = data.get("incomeList")
    _has_income = (
        data.get("incomeAmount") is not None
        or (isinstance(_income_list_check, list) and len(_income_list_check) > 0)
    )
    if not _has_income:
        errors.append(
            "At least one income source is required: supply 'incomeAmount' "
            "or a non-empty 'incomeList'."
        )

    # ── 4b. Income — incomeList entries ──────────────────────────────────────
    # Strict contract: when an incomeList is supplied, every entry must carry
    # a positive 'amount'.  Previously a missing/zero amount silently slipped
    # through here and was then "rescued" by the legacy fallback path in
    # _parse_income_list(), which fabricated a default salary — a silent
    # wrong-input correction that produced misleading simulation/pricing
    # output.  Reject malformed entries at the boundary instead.
    income_list_raw = data.get("incomeList")
    if income_list_raw is not None:
        if not isinstance(income_list_raw, list):
            errors.append("'incomeList' must be a JSON array when supplied.")
        else:
            for idx, entry in enumerate(income_list_raw):
                if not isinstance(entry, dict):
                    errors.append(
                        f"'incomeList[{idx}]' must be a JSON object."
                    )
                    continue
                entry_amount = entry.get("amount")
                if entry_amount is None:
                    errors.append(
                        f"'incomeList[{idx}].amount' is required and must be a "
                        f"positive number."
                    )
                elif not _is_numeric(entry_amount) or _as_float(entry_amount) <= 0:
                    errors.append(
                        f"'incomeList[{idx}].amount' must be a positive number, "
                        f"got '{entry_amount}'."
                    )
                entry_fot = entry.get("fractionOfTime")
                if entry_fot is not None:
                    ef = _as_float(entry_fot, -1.0)
                    if not _is_numeric(entry_fot) or not (0.0 <= ef <= 1.0):
                        errors.append(
                            f"'incomeList[{idx}].fractionOfTime' must be between "
                            f"0.0 and 1.0, got '{entry_fot}'."
                        )

    # ── 5. Balance fields — non-negative inputs ───────────────────────────────
    # The sign convention is: these are entered as positive amounts,
    # and the server applies the correct sign internally.
    non_negative_balance_fields = [
        "primaryCurrentBal", "primarySavingsBal", "primaryInvestBal",
        "primaryCreditBal", "elsSavingsBal", "elsInvestmentBal", "elsCreditBal",
        "projectCredit", "projectOwnFunds",
    ]
    for field in non_negative_balance_fields:
        val = data.get(field)
        if val is not None:
            if not _is_numeric(val) or _as_float(val) < 0:
                errors.append(
                    f"'{field}' must be a non-negative number when supplied, "
                    f"got '{val}'."
                )

    # ── 6. Rate fields — must be between 0.0 and 1.0 ─────────────────────────
    # Note: projectRate is intentionally excluded here — it is validated with
    # tighter mortgage-specific bounds (0.001–0.25) in the project block below.
    # Including it here with 0.0–1.0 bounds would produce duplicate errors.
    rate_fields = [
        "primaryCreditRate", "elsCreditRate",
        "assetRatePerYear",
    ]
    for field in rate_fields:
        val = data.get(field)
        if val is not None:
            r = _as_float(val, -1.0)
            if not _is_numeric(val) or not (0.0 <= r <= 1.0):
                errors.append(
                    f"'{field}' must be a rate between 0.0 and 1.0 (0% – 100%), "
                    f"got '{val}'."
                )

    # ── 7. Project-specific validation ───────────────────────────────────────
    primary_credit_holders = data.get("primaryCreditHolders")
    if primary_credit_holders is not None:
        holders = _as_int(primary_credit_holders, 0)
        if not _is_numeric(primary_credit_holders) or not (1 <= holders <= 8):
            errors.append(
                f"'primaryCreditHolders' must be an integer between 1 and 8, "
                f"got '{primary_credit_holders}'."
            )

    # Credit-maturity fields for existing credits (primary home + elsewhere).
    # These apply regardless of whether the user has a new project — they
    # describe existing liabilities — so they're validated unconditionally.
    # Without validation, non-numeric values fell into raw int() casts in
    # app.py's _build_input and produced a generic
    # "invalid literal for int(): 'abc'" error instead of a structured error.
    primary_credit_months_raw = data.get("primaryCreditMonths")
    if primary_credit_months_raw is not None:
        pcm = _as_int(primary_credit_months_raw, -1)
        # 1..600 covers up to 50 years; primary-home credit durations longer
        # than that are not realistic and almost certainly data-entry errors.
        if not _is_numeric(primary_credit_months_raw) or not (1 <= pcm <= 600):
            errors.append(
                f"'primaryCreditMonths' must be an integer between 1 and 600 months "
                f"(1 month – 50 years), got '{primary_credit_months_raw}'."
            )

    els_credit_months_raw = data.get("elsCreditMonths")
    if els_credit_months_raw is not None:
        ecm = _as_int(els_credit_months_raw, -1)
        # elsCreditMonths covers perpetual/revolving credit (credit cards, etc.).
        # The app.py default for this field is 99999 months to model a perpetual
        # facility, so we accept any value up to that ceiling.
        if not _is_numeric(els_credit_months_raw) or not (1 <= ecm <= 99999):
            errors.append(
                f"'elsCreditMonths' must be an integer between 1 and 99999 months, "
                f"got '{els_credit_months_raw}'."
            )

    has_project = bool(data.get("hasProject"))
    if has_project:
        # Credit amount
        project_credit_raw = data.get("projectCredit")
        if project_credit_raw is None:
            errors.append(
                "'projectCredit' is required when 'hasProject' is true."
            )
        else:
            pc = _as_float(project_credit_raw, 0.0)
            if not _is_numeric(project_credit_raw) or pc <= 0:
                errors.append(
                    f"'projectCredit' must be greater than 0 when 'hasProject' is true, "
                    f"got '{project_credit_raw}'."
                )

        # Own funds
        project_own_raw = data.get("projectOwnFunds")
        if project_own_raw is not None:
            po = _as_float(project_own_raw, -1.0)
            if not _is_numeric(project_own_raw) or po < 0:
                errors.append(
                    f"'projectOwnFunds' must be >= 0, got '{project_own_raw}'."
                )

        # Interest rate — tighter bounds than the general rate field check above:
        # at least 0.1% (0.001) and at most 25% (0.25) for a mortgage product.
        project_rate_raw = data.get("projectRate")
        if project_rate_raw is not None:
            pr = _as_float(project_rate_raw, 0.0)
            if not _is_numeric(project_rate_raw) or not (0.001 <= pr <= 0.25):
                errors.append(
                    f"'projectRate' must be between 0.001 (0.1%) and 0.25 (25%) "
                    f"for a valid mortgage rate, got '{project_rate_raw}'."
                )

        # Maturity in months
        project_months_raw = data.get("projectMonths")
        if project_months_raw is not None:
            pm = _as_int(project_months_raw, 0)
            if not _is_numeric(project_months_raw) or not (12 <= pm <= 480):
                errors.append(
                    f"'projectMonths' must be between 12 and 480 months (1–40 years), "
                    f"got '{project_months_raw}'."
                )

        # Future rental income generated by the project.
        # Non-negative monthly euros; 0 means the project is owner-occupied (the default).
        # Without validation, non-numeric values fell into a raw float() cast in
        # app.py's _build_input and produced a generic
        # "could not convert string to float: 'abc'" error.
        project_rent_raw = data.get("projectRentFuture")
        if project_rent_raw is not None:
            pr_rent = _as_float(project_rent_raw, -1.0)
            if not _is_numeric(project_rent_raw) or pr_rent < 0:
                errors.append(
                    f"'projectRentFuture' must be a non-negative monthly rent amount in euros, "
                    f"got '{project_rent_raw}'."
                )

        # Item-11 (counterfactual rent): the client's ACTUAL current rent.
        # Non-negative monthly euros; 0/absent means "not stated" and the
        # simulator falls back to imputation (FTB) or no offset (OTHER).
        current_rent_raw = data.get("currentMonthlyRent")
        if current_rent_raw is not None:
            cr_rent = _as_float(current_rent_raw, -1.0)
            if not _is_numeric(current_rent_raw) or cr_rent < 0:
                errors.append(
                    f"'currentMonthlyRent' must be a non-negative monthly rent amount in euros, "
                    f"got '{current_rent_raw}'."
                )

        # Explicit NBB borrower segment. When absent the simulator infers it
        # (RentFuture income → BTL; no existing credit → FTB; else OTHER).
        borrower_type_raw = data.get("borrowerType")
        if borrower_type_raw is not None and str(borrower_type_raw).strip() != "":
            if str(borrower_type_raw).upper().strip() not in ("FTB", "OTHER", "BTL"):
                errors.append(
                    f"'borrowerType' must be one of 'FTB', 'OTHER', 'BTL' when supplied, "
                    f"got '{borrower_type_raw}'."
                )

    # ── 8. dependantEvents structure ─────────────────────────────────────────
    dep_events_raw = data.get("dependantEvents")
    if dep_events_raw is not None:
        if not isinstance(dep_events_raw, list):
            errors.append("'dependantEvents' must be a JSON array when supplied.")
        else:
            for idx, ev in enumerate(dep_events_raw):
                if not isinstance(ev, dict):
                    errors.append(
                        f"'dependantEvents[{idx}]' must be a JSON object "
                        f"with 'age' and 'count' fields."
                    )
                    continue
                age_val   = ev.get("age")
                count_val = ev.get("count")
                if age_val is None or not _is_numeric(age_val) or _as_int(age_val) < 0:
                    errors.append(
                        f"'dependantEvents[{idx}].age' must be a non-negative integer, "
                        f"got '{age_val}'."
                    )
                if count_val is None or not _is_numeric(count_val) or _as_int(count_val) < 0:
                    errors.append(
                        f"'dependantEvents[{idx}].count' must be a non-negative integer, "
                        f"got '{count_val}'."
                    )

    return errors


# ── Convenience wrapper for the /price route ──────────────────────────────────

def validate_price_request(data: dict, age_of_start: int = 25) -> list[str]:
    """
    Validate the /price endpoint body.

    Extends validate_simulate_request with /price-specific requirements:
      - hasProject must be true
      - projectCredit must be present and > 0
      - roe_target, if supplied, must be between 0.0 and 2.0 exclusive

    Parameters
    ----------
    data : dict
        Parsed JSON body of the request.
    age_of_start : int, optional
        Forwarded to validate_simulate_request.  See that function for details.
    """
    errors = validate_simulate_request(data, age_of_start=age_of_start)

    if not data.get("hasProject"):
        errors.append(
            "Pricing requires a mortgage project: set 'hasProject' to true and "
            "provide 'projectCredit'."
        )

    roe_target_raw = data.get("roe_target")
    if roe_target_raw is not None:
        rt = _as_float(roe_target_raw, -1.0)
        if not _is_numeric(roe_target_raw) or not (0.0 < rt < 2.0):
            errors.append(
                f"'roe_target' must be a decimal between 0.0 and 2.0 exclusive "
                f"(e.g. 0.14 for 14% ROE), got '{roe_target_raw}'."
            )

    return errors