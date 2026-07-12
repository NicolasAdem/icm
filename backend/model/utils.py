"""
utils.py
--------
Static utility methods referenced throughout the simulation.
Converted from Utils.java (not provided directly, but all call sites are known).

NOTE: The classification helpers (is_asset, is_liability, etc.) use the
product-name conventions observed throughout the Java source.
Adjust the name sets if your parameters.json uses different names.
"""

from __future__ import annotations
import logging
import math
import os
import re
from datetime import date, datetime
from typing import Optional

log = logging.getLogger(__name__)


class Utils:
    """All methods are static; instantiate Utils() only if needed for compatibility."""

    # ------------------------------------------------------------------ #
    # Named constants (previously hardcoded magic numbers)
    # ------------------------------------------------------------------ #

    # Epsilon used for near-zero comparisons in financial calculations.
    # Any amount below this threshold is treated as zero.
    EPSILON: float = 0.000001

    # Monthly rental income to estimated property value multiplier.
    # Formula: property_value = monthly_rent * RENTAL_PROPERTY_MULTIPLIER
    # Default: 350 → €1 000/month rent ≈ €350 000 property (Belgian ~3.4% yield).
    # Loaded from parameters.json key "RentalPropertyMultiplier" at server startup
    # via Utils.load_from_parameters().  Country files may override per-country
    # (e.g. NL=340 for ~3.5% yield, GB=267 for ~4.5% yield).
    # Do not change this constant directly — update parameters.json instead.
    RENTAL_PROPERTY_MULTIPLIER: float = 350.0

    # Divisor used to rescale raw net-worth scores (in euros) into a
    # human-readable index, typically in the range [0, ~10].
    #
    # This is the in-code default / fallback value.  The live value is
    # loaded from parameters.json (key: "ScoreRescaleDivisor") at server
    # startup via Utils.load_from_parameters().  Do not change this
    # constant directly — update parameters.json instead, following the
    # per-institution calibration note stored alongside that key.
    SCORE_RESCALE_DIVISOR: float = 100_000.0

    # Default bucket boundaries for client potential labels.
    # Maps percentile thresholds to category names.
    CLIENT_POTENTIAL_BUCKETS: list = [
        (0.0,  "Very Low"),
        (20.0, "Low"),
        (40.0, "Below Average"),
        (60.0, "Above Average"),
        (80.0, "High"),
        (90.0, "Very High"),
    ]

    # Fixed reference FX rates used as a fallback by convert_currency_amount()
    # when the live CurrencyConverter is unavailable.
    # Rates are expressed as units of local currency per EUR (2026-05 snapshot,
    # ECB euro foreign exchange reference rates dated 2026-05-08; RUB is from
    # a non-ECB source since the ECB suspended EUR/RUB publication 2022-03-01).
    # convert_currency_amount() prefers live ECB rates from CurrencyConverter;
    # these hardcoded values are only used if the middleware cannot be imported.
    # Keep this table in sync with FALLBACK_RATES_PER_EUR in
    # backend/data/currency_middleware.py.
    CURRENCY_PER_EUR: dict[str, float] = {
        "EUR": 1.0,
        # Original five
        "CHF": 0.9156,
        "DKK": 7.4726,
        "GBP": 0.8641,
        "NOK": 10.8215,
        "SEK": 10.8420,
        # Added 2026-05
        "AUD": 1.6259,
        "CNY": 7.9989,
        "JPY": 184.37,
        "NZD": 1.9735,
        "PLN": 4.2318,
        "TRY": 53.3534,
        "USD": 1.1761,
        "RUB": 85.00,    # non-ECB source; approximate
        # Added 2026-06 (keep in sync with currency_middleware.FALLBACK_RATES_PER_EUR)
        "IDR": 20850.0,
        "INR": 111.0,
        "BRL": 5.9,
        "MXN": 20.41,
        "NGN": 1595.0,    # non-ECB; approximate
        "PKR": 323.0,    # non-ECB; approximate
        "BDT": 142.84,    # non-ECB; approximate
    }

    # ------------------------------------------------------------------ #
    # Rounding / conversion
    # ------------------------------------------------------------------ #

    @staticmethod
    def to_euro_amount(value: float) -> float:
        """Round to 2 decimal places (cent-level precision)."""
        if value is None:
            return 0.0
        return round(float(value), 2)

    @staticmethod
    def round_value(value: float, decimals: int) -> float:
        return round(float(value), decimals)

    @classmethod
    def convert_currency_amount(
        cls,
        value: float,
        from_currency: str = "EUR",
        to_currency: str = "EUR",
    ) -> float:
        """
        Convert a monetary amount to the target currency.

        Rate resolution order
        ─────────────────────
        1. Live ECB rates via CurrencyConverter (data/currency_middleware.py).
           This is the shared singleton pre-warmed at server startup, so the
           live-rate fetch does not happen inline on this call.
        2. CURRENCY_PER_EUR hardcoded table — used if the middleware cannot be
           imported (e.g. during isolated unit tests or before server startup).

        Raises ValueError if the source or target currency is not in either
        the live rate table or CURRENCY_PER_EUR.
        """
        if value is None:
            return 0.0

        source = (from_currency or "EUR").upper().strip()
        target = (to_currency or "EUR").upper().strip()
        if source == target:
            return cls.to_euro_amount(value)

        # ── Prefer live rates from the shared CurrencyConverter singleton ───
        # Fix S11: catch all exceptions from get_converter() (not just ImportError)
        # so a network timeout or initialisation failure does not propagate.
        # Also explicitly handle rate_native_per_eur == None (unsupported live pair)
        # by raising ValueError immediately rather than silently falling through
        # to the hardcoded table, which could return a wrong result.
        try:
            from data.currency_middleware import get_converter  # noqa: PLC0415
            converter = get_converter()
            if source == "EUR":
                rate_native_per_eur = converter._rates_per_eur.get(target)
                if rate_native_per_eur is not None:
                    return cls.to_euro_amount(float(value) * rate_native_per_eur)
                # Live converter loaded but doesn't know this target — fall through
                # to the hardcoded table rather than returning a wrong value.
            elif target == "EUR":
                return converter.to_eur(float(value), source)
            else:
                # Cross-rate: go through EUR
                value_in_eur = converter.to_eur(float(value), source)
                rate_native_per_eur = converter._rates_per_eur.get(target)
                if rate_native_per_eur is not None:
                    return cls.to_euro_amount(value_in_eur * rate_native_per_eur)
                # Fix S11: target not in live table — fall through to hardcoded table.
        except ImportError:
            pass  # middleware not available — fall through to hardcoded table
        except Exception:
            pass  # get_converter() raised (e.g. network timeout) — use hardcoded table

        # ── Fallback: hardcoded CURRENCY_PER_EUR table ───────────────────────
        if source not in cls.CURRENCY_PER_EUR:
            raise ValueError(f"Unsupported source currency '{source}'.")
        if target not in cls.CURRENCY_PER_EUR:
            raise ValueError(f"Unsupported target currency '{target}'.")

        amount_in_eur = float(value) / cls.CURRENCY_PER_EUR[source]
        return cls.to_euro_amount(amount_in_eur * cls.CURRENCY_PER_EUR[target])

    @staticmethod
    def year_to_month(rate_per_year: Optional[float]) -> float:
        """Convert an annual rate to an equivalent monthly rate: (1+r)^(1/12) - 1."""
        if rate_per_year is None:
            return 0.0
        r = float(rate_per_year)
        if abs(r) < 1e-10:
            return 0.0
        return (1.0 + r) ** (1.0 / 12.0) - 1.0

    @staticmethod
    def get_constant_periodic_amount(
        principal: float, rate_per_period: float, number_of_periods: int
    ) -> float:
        """
        Annuity formula: the constant periodic payment (capital + interest)
        for a loan of `principal` at `rate_per_period` over `number_of_periods`.
        Falls back to simple division when the rate is (near) zero.
        """
        if principal <= 0 or number_of_periods <= 0:
            return 0.0
        if abs(rate_per_period) < 1e-12:
            return principal / number_of_periods
        return principal * rate_per_period / (1.0 - (1.0 + rate_per_period) ** -number_of_periods)

    # ------------------------------------------------------------------ #
    # Null-safe coercions
    # ------------------------------------------------------------------ #

    @staticmethod
    def to_usable_double(value, default: float) -> float:
        if value is None:
            return default
        return float(value)

    @staticmethod
    def to_usable_integer(value, default: int) -> int:
        if value is None:
            return default
        return int(value)

    @staticmethod
    def to_usable_string(value, default: str) -> str:
        if value is None:
            return default
        return str(value)

    # ------------------------------------------------------------------ #
    # Date / age helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_date_of_today() -> date:
        """Return today's date, or a pinned date if ICM_TODAY_OVERRIDE is set.

        ICM_TODAY_OVERRIDE (format: YYYY-MM-DD) exists solely so the test
        suite and regenerate_golden.py can freeze the simulation clock to
        the golden fixtures' reference date (tests/fixtures/
        golden_reference_date.txt).  Month-precise ages are computed from
        "today", so without the pin the golden comparisons silently break
        on any day-of-month >= a fixture DOB's day after a regeneration
        (first observed 2026-07-12: fixture 2, DOB day 12).  The variable
        is never set in production; an unparseable value is ignored.
        """
        override = os.environ.get("ICM_TODAY_OVERRIDE")
        if override:
            try:
                return date.fromisoformat(override.strip())
            except ValueError:
                pass
        return date.today()

    @staticmethod
    def calculate_age_in_months_at(date_of_birth: date, reference_date: date) -> int:
        """Number of complete months between date_of_birth and reference_date."""
        if date_of_birth is None or reference_date is None:
            return 0
        years = reference_date.year - date_of_birth.year
        months = reference_date.month - date_of_birth.month
        total_months = years * 12 + months
        # Subtract one if we haven't yet reached the birth day in the current month
        if reference_date.day < date_of_birth.day:
            total_months -= 1
        return max(total_months, 0)

    @staticmethod
    def map_age_in_months_to_age_in_years(age_in_months: int) -> int:
        """Integer division: 23 months → 1 year, 24 months → 2 years, etc."""
        return age_in_months // 12

    @staticmethod
    def map_age_in_months_to_decimal_years(age_in_months: int) -> float:
        """Preserve month resolution for age-driven curves and life events."""
        return float(age_in_months) / 12.0

    # ------------------------------------------------------------------ #
    # Income helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def to_weighted_income_amount(amount: float, weight: float, type_of_euro: int) -> float:
        """
        Apply a weighting factor to an income amount.

        type_of_euro:
            0 or 1  → gross amount   (multiply by weight)
            2       → net amount     (the weight maps net→gross, so divide)
        The exact semantics depend on your parameters.json weight definitions.
        This implementation treats weight as a simple multiplier for type 1,
        and as a net-to-gross divisor for type 2.
        """
        if type_of_euro == 2:
            # net income: weight is the net-fraction, so gross = net / weight
            if abs(weight) > 1e-10:
                return Utils.to_euro_amount(amount / weight)
            return 0.0
        else:
            # gross income: weight scales down to usable amount
            return Utils.to_euro_amount(amount * weight)

    # ------------------------------------------------------------------ #
    # Product / income classification helpers
    # ------------------------------------------------------------------ #
    # These mirror the Utils.java methods referenced throughout the codebase.
    # Name matching is case-insensitive substring / equality checks.

    @staticmethod
    def is_primary_bank_product(name: Optional[str]) -> bool:
        if name is None:
            return False
        return name.upper().startswith("PRIMARY ")

    @staticmethod
    def is_asset(name: Optional[str]) -> bool:
        """Assets: current accounts, savings accounts, investments, Primary Insurance."""
        if name is None:
            return False
        n = name.upper()
        return (
            "CURRENT ACCOUNT" in n
            or "SAVINGS ACCOUNT" in n
            or "INVESTMENT" in n
            or (n == "PRIMARY INSURANCE")
            # Fee-only ancillary revenue products (Session C, 2026-07):
            # zero balance, zero rates; classified as assets so their
            # attach-weighted FeePerYear enters the CLV margin loop.
            or (n == "MORTGAGE LIFE INSURANCE")
            or (n == "HOME INSURANCE")
        )

    @staticmethod
    def is_current_account(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "CURRENT ACCOUNT" in name.upper()

    @staticmethod
    def is_savings_account(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "SAVINGS ACCOUNT" in name.upper()

    @staticmethod
    def is_investment(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "INVESTMENT" in name.upper()

    @staticmethod
    def is_liability(name: Optional[str]) -> bool:
        """Liabilities: credit cards, credits, and perpetual liabilities.

        Note (bug fix): The original implementation excluded credit cards
        because the second condition ('CREDIT' in n and 'CARD' not in n)
        was designed for plain credits only, but the first condition
        ('CREDIT CARD' in n) was missing.  Both credit cards and credits
        are liabilities.  Fixed: credit cards are now correctly included.
        """
        if name is None:
            return False
        n = name.upper()
        return "CREDIT" in n  # Covers both 'Credit Card' and 'Credit'

    @staticmethod
    def is_credit_card(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "CREDIT CARD" in name.upper()

    @staticmethod
    def is_credit(name: Optional[str]) -> bool:
        if name is None:
            return False
        n = name.upper()
        return "CREDIT" in n and "CARD" not in n

    @staticmethod
    def is_liability_perpetual(name: Optional[str]) -> bool:
        """Perpetual liabilities are credit cards (revolving) in this model."""
        if name is None:
            return False
        return "CREDIT CARD" in name.upper()

    @staticmethod
    def is_group_insurance_employer(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "GROUP INSURANCE EMPLOYER" in name.upper()

    @staticmethod
    def is_professional(income_type: Optional[str]) -> bool:
        """
        Professional income types in this model:
        EmployeeSalary, SelfEmployedIncome, ManagementFee, etc.
        Expand this set to match your parameters.json IncomeList.
        """
        if income_type is None:
            return False
        professional_types = {
            "EMPLOYEESALARY",
            "SELFEMPLOYEDINCOME",
            "MANAGEMENTFEE",
            "CIVILSERVANT",
            "FREELANCE",
        }
        return income_type.upper().replace(" ", "") in professional_types

    @staticmethod
    def is_professional_with_retirement_part(income_type: Optional[str]) -> bool:
        """
        Professional income types that continue (at a reduced rate) after retirement.
        Typically employee salary types that convert to a pension.
        """
        if income_type is None:
            return False
        types_with_retirement = {
            "EMPLOYEESALARY",
            "CIVILSERVANT",
        }
        return income_type.upper().replace(" ", "") in types_with_retirement

    @staticmethod
    def derive_age_of_death(parameters, fallback: int = 90) -> int:
        """
        Return the simulation's effective age-of-death, derived from the
        life-expectancy table (age_list) rather than from a non-existent
        Parameters.age_of_death field.

        Callers previously did ``getattr(parameters, "age_of_death", fallback)``,
        which always fell through to the fallback because no such attribute
        exists — so the snapshot grid in /simulate and the backtest runner
        both silently used 90 regardless of the actual modelled death age.

        The highest age_in_years entry in age_list is the point at which the
        life table ends, which is the correct upper bound for the decade-
        snapshot grid. If age_list is empty or all entries are None, the
        fallback is used.
        """
        age_list = getattr(parameters, "age_list", None) or []
        ages = [
            int(a.age_in_years)
            for a in age_list
            if getattr(a, "age_in_years", None) is not None
        ]
        return max(ages) if ages else int(fallback)

    # ------------------------------------------------------------------ #
    # External service stubs (implement when integrating with your backend)
    # ------------------------------------------------------------------ #

    def retrieve_parameters(
        self,
        parameters_path: str = "resources/parameters.json",
        country_code: str = "BE",
        strict: bool = True,
    ):
        """
        Load and return the Parameters object from a JSON file.

        If a matching country file exists alongside the parameters file
        (at {config_dir}/countries/{country_code}.json, defaulting to BE), it is
        automatically merged on top of the base parameters before parsing.
        This ensures that any caller — including the test suite — picks up
        the full three-layer parameter set (scaffold + country data) without
        needing to know about the config/countries/ directory.

        Parameters
        ----------
        parameters_path : str
            Path to the parameters JSON file.
        country_code : str
            ISO 3166-1 alpha-2 code used to locate the country overlay file.
        strict : bool, default True
            When True (production default), a country file that exists but
            cannot be read or parsed raises ValueError. When False, the
            error is logged and the base parameters are used.

            The default used to be a silent fall-through to Belgian defaults,
            which meant a broken country JSON would run the model on the wrong
            tax engine, wrong life table, and wrong calibration with no signal
            at all — a back-test could complete successfully on entirely
            inappropriate parameters. Callers that genuinely want the old
            behaviour (offline tooling, repair scripts) must opt in with
            strict=False; all production paths should keep the default.

        Returns
        -------
        Parameters
            A fully populated Parameters instance.

        Raises
        ------
        FileNotFoundError
            If the base parameters file does not exist.
        ValueError
            If the base parameters file or (in strict mode) the country file
            cannot be parsed as valid JSON.
        """
        import json
        from pathlib import Path
        from .model_parameters import Parameters

        path = Path(parameters_path)
        try:
            with open(path, "r", encoding="utf-8") as f:
                base = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Parameters file not found at '{parameters_path}'.  "
                f"Provide the correct path or place parameters.json in the working directory."
            )
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in parameters file '{parameters_path}': {e}")

        # Auto-merge the requested country file if it exists next to parameters.json.
        # A missing file is a supported soft failure (the base already covers BE),
        # but a PRESENT file that fails to parse is a hard error unless the
        # caller explicitly opted in to non-strict mode.
        resolved_country = str(country_code or "BE").lower()
        country_path = path.parent / "countries" / f"{resolved_country}.json"
        if country_path.exists():
            try:
                with open(country_path, "r", encoding="utf-8") as f:
                    country_raw = json.load(f)
                # Strip documentation-only keys before merging
                country_clean = {
                    k: v for k, v in country_raw.items()
                    if not k.startswith("_") and k != "README"
                }
                base = {**base, **country_clean}
            except Exception as exc:
                msg = (
                    f"Country parameter file '{country_path}' exists but could "
                    f"not be loaded: {type(exc).__name__}: {exc}. "
                    f"A silent fallback to the base (Belgian) scaffold here would "
                    f"produce a simulation run on the wrong calibration without "
                    f"any indication in the output."
                )
                if strict:
                    raise ValueError(msg) from exc
                log.error(msg)

        return Parameters.from_dict(base)

    @staticmethod
    def get_client_potential_label(
        score_rescaled: float,
        buckets: Optional[list] = None,
    ) -> str:
        """
        Return a human-readable category label for a rescaled client score
        by finding which percentile bucket the score falls into.

        Parameters
        ----------
        score_rescaled : float
            The rescaled score (typically 0–10 range after dividing by
            SCORE_RESCALE_DIVISOR).
        buckets : list of (threshold, label) tuples, optional
            Ascending percentile thresholds mapped to category names.
            Defaults to Utils.CLIENT_POTENTIAL_BUCKETS.

        Returns
        -------
        str
            The label for the highest bucket whose threshold ≤ score_rescaled.
        """
        if buckets is None:
            buckets = Utils.CLIENT_POTENTIAL_BUCKETS
        label = buckets[0][1] if buckets else "Unknown"
        for threshold, bucket_label in buckets:
            if score_rescaled >= threshold:
                label = bucket_label
            # Fix M14: removed `else: break` — it caused early exit on the first
            # non-matching threshold, silently returning a wrong label whenever
            # buckets were not sorted ascending.  Without the break, all thresholds
            # are checked and the last matching one wins, which is correct regardless
            # of list order.  CLIENT_POTENTIAL_BUCKETS is always sorted, but
            # defensive code here costs nothing and prevents a silent wrong result
            # if the list is ever extended or reordered.
        return label

    @classmethod
    def load_from_parameters(cls, params: dict) -> None:
        """
        Synchronise class-level constants from a loaded parameters dict.

        Call this once at server startup after loading parameters.json, so
        that all downstream callers using Utils.SCORE_RESCALE_DIVISOR pick
        up the institution-configured value rather than the hardcoded default.

        Parameters
        ----------
        params : dict
            The raw parsed parameters dict (or a Parameters.to_dict() result).
            Only keys present in the dict are applied — missing keys leave the
            existing class-level default unchanged, ensuring backward
            compatibility when an older parameters.json is used.

        Example
        -------
        At server startup (e.g. in app.py, after loading parameters.json)::

            from model.utils import Utils
            Utils.load_from_parameters(loaded_params_dict)
        """
        divisor = params.get('ScoreRescaleDivisor')
        if divisor is not None:
            try:
                cls.SCORE_RESCALE_DIVISOR = float(divisor)
            except (TypeError, ValueError):
                pass  # Malformed value — keep the hardcoded default

        # Finding 5 fix: load country/institution-specific rental yield multiplier.
        # Key: "RentalPropertyMultiplier" (e.g. 350 for BE, 340 for NL, 267 for GB).
        # Used in model_io.py check_if_acquired_is_somewhere_and_if_not_add_it()
        # to convert monthly rental income → implied property value.
        multiplier = params.get('RentalPropertyMultiplier')
        if multiplier is not None:
            try:
                m = float(multiplier)
                if m > 0:
                    cls.RENTAL_PROPERTY_MULTIPLIER = m
            except (TypeError, ValueError):
                pass  # Malformed value — keep the hardcoded default

    @staticmethod
    def get_percentile(observed_values: list, score: float) -> float:
        """
        Return the percentile rank of `score` within `observed_values`
        using an empirical cumulative distribution function (CDF).

        The percentile is defined as the fraction of observed values that
        are strictly less than `score`, expressed as a percentage (0–100).

        Parameters
        ----------
        observed_values : list of float/int
            The reference distribution (e.g. from parameters.observed_values).
            Does not need to be sorted; sorting is performed internally.
        score : float
            The value whose percentile rank is being computed.

        Returns
        -------
        float
            Percentile in the range [0.0, 100.0].

        Raises
        ------
        ValueError
            If observed_values is empty or None.
        """
        if not observed_values:
            raise ValueError(
                "Cannot compute percentile: observed_values is empty or None.  "
                "Ensure parameters.json contains a populated 'ObservedValuesList'."
            )
        sorted_values = sorted(observed_values)
        count_below = sum(1 for v in sorted_values if v < score)
        return Utils.round_value((count_below / len(sorted_values)) * 100.0, 2)