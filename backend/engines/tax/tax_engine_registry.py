"""
tax_engine_registry.py — ICM Tax Engine Registry

Maps ISO country codes to their tax engine modules.
Engines are lazily imported — only loaded the first time a country is requested.

Public API
----------
    get_tax_engine(country_code)        -> module
    has_dedicated_engine(country_code)  -> bool
    list_supported_countries()          -> list[str]
    list_countries_with_engine()        -> list[str]

Adding a new country (one-line change)
--------------------------------------
    1. Create  engines/tax/tax_engine_XX.py  conforming to the standard interface:
           compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
           breakdown(gross_monthly, income_type)                             -> dict
    2. Add one line in _REGISTRY below.
    Done.  The API, validator, and frontend already accept the new code
    once it appears in SUPPORTED_COUNTRIES.

Release status (Raichu / Pikachu)
-----------------------------------
    Phase 1 — Northwestern core  (AVAILABLE — implemented and tested)
        BE  Belgium         AVAILABLE  (reference implementation, AJ 2025)
        NL  Netherlands     AVAILABLE
        DE  Germany         AVAILABLE
        FR  France          AVAILABLE
        LU  Luxembourg      AVAILABLE
        DK  Denmark         AVAILABLE
        GB  United Kingdom  AVAILABLE
        SE  Sweden          AVAILABLE
        NO  Norway          AVAILABLE
        AT  Austria         AVAILABLE
        CH  Switzerland     AVAILABLE
        IT  Italy           AVAILABLE  (tax year 2025, L. 207/2024)

    Phase 2 — Eastern Europe expansion  (AVAILABLE — implemented and tested)
        RU  Russia          AVAILABLE  (tax year 2025; five-bracket NDFL scale
                                        per Federal Law No. 176-FZ of 12.07.2024)

    Phase 3 — Tier 2 + US       (NOT YET AVAILABLE — files pending)
        ES  Spain           proxy → BE engine used as fallback
        PL  Poland          proxy → BE engine used as fallback
        IE  Ireland         proxy → BE engine used as fallback
        US  United States   proxy → BE engine used as fallback

    NOTE: Phase 3 country codes intentionally absent from _REGISTRY.
    They appear only in SUPPORTED_COUNTRIES so the API accepts them and
    routes them to the Belgian proxy engine.  has_dedicated_engine() will
    correctly return False for them until their engine files are created.

    NOTE on RU: The Russian engine operates in RUB.  All monetary constants
    (NDFL brackets, social ceilings, SE fixed contributions) are denominated
    in RUB.  The ICM must handle RUB↔EUR conversion upstream or set
    tax_engine_ru._EUR_TO_RUB to the appropriate exchange rate.
"""

from __future__ import annotations

import importlib
import logging
import types

log = logging.getLogger("icm")

# ── Registry: ISO-3166-1 alpha-2 code → dotted module path ───────────────────
# Only add a code here once its engine module is FULLY IMPLEMENTED AND TESTED.
# Phase 3 codes are intentionally absent — they have no engine file yet.
_REGISTRY: dict[str, str] = {
    # ── Phase 1 — Northwestern core (all implemented) ──────────────────────
    "BE": "engines.tax.tax_engine_be",   # Belgium       — reference implementation
    "NL": "engines.tax.tax_engine_nl",   # Netherlands
    "DE": "engines.tax.tax_engine_de",   # Germany
    "FR": "engines.tax.tax_engine_fr",   # France
    "LU": "engines.tax.tax_engine_lu",   # Luxembourg
    "DK": "engines.tax.tax_engine_dk",   # Denmark
    "NO": "engines.tax.tax_engine_no",   # Norway
    "SE": "engines.tax.tax_engine_se",   # Sweden
    "AT": "engines.tax.tax_engine_at",   # Austria
    "CH": "engines.tax.tax_engine_ch",   # Switzerland
    "GB": "engines.tax.tax_engine_gb",   # United Kingdom  (Pikachu fix — engine existed but was omitted)
    "IT": "engines.tax.tax_engine_it",   # Italy           — tax year 2025, L. 207/2024
    # ── Phase 2 — Eastern Europe expansion ─────────────────────────────────
    "RU": "engines.tax.tax_engine_ru",   # Russia          — tax year 2025, Federal Law 176-FZ; operates in RUB
    # Phase 3: NOT in registry — engine files not yet created.
    # Add each code here when its tax_engine_XX.py file is implemented.
}

# All country codes the API will accept (proxy-served when not in _REGISTRY).
SUPPORTED_COUNTRIES: list[str] = [
    # Phase 1 — dedicated engine available
    "BE", "NL", "DE", "FR", "LU", "DK",
    "GB", "SE", "NO", "AT", "CH", "IT",
    # Phase 2 — dedicated engine available
    "RU",
    # Phase 3 — proxy (BE engine used as fallback)
    "ES", "PL", "IE", "US",
]

# Codes with a real, validated tax engine (strict subset of SUPPORTED_COUNTRIES).
COUNTRIES_WITH_ENGINE: list[str] = list(_REGISTRY.keys())

# Fallback engine — Belgian reference implementation used as proxy.
_FALLBACK_CODE: str = "BE"

# Module-level import cache: module_path → imported module object.
_cache: dict[str, types.ModuleType] = {}


# ── Public API ────────────────────────────────────────────────────────────────

def get_tax_engine(country_code: str) -> types.ModuleType:
    """
    Return the tax engine module for the given ISO country code.

    If the requested country does not yet have a dedicated engine, the Belgian
    engine is returned as a proxy.  The frontend presents an info note to the
    user when a proxy is in use.

    Parameters
    ----------
    country_code : str
        ISO 3166-1 alpha-2 code, e.g. "BE", "NL", "RU".  Case-insensitive.

    Returns
    -------
    module
        Exposes at minimum:
            compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
            get_employer_social_contribution_rate(income_type) -> float

    Raises
    ------
    ValueError
        If country_code is not in SUPPORTED_COUNTRIES.
    """
    code = (country_code or _FALLBACK_CODE).upper().strip()

    if code not in SUPPORTED_COUNTRIES:
        raise ValueError(
            f"Country code '{code}' is not supported. "
            f"Accepted values: {', '.join(SUPPORTED_COUNTRIES)}."
        )

    if code not in _REGISTRY:
        log.info(
            "No dedicated tax engine for '%s' — falling back to Belgian engine (proxy). "
            "Tax results will use Belgian 2025 parameters.",
            code,
        )
        code = _FALLBACK_CODE

    module_path = _REGISTRY[code]

    if module_path not in _cache:
        _cache[module_path] = importlib.import_module(module_path)
        log.info("Tax engine loaded: %s", module_path)

    return _cache[module_path]


def has_dedicated_engine(country_code: str) -> bool:
    """
    Return True if a dedicated, fully implemented tax engine exists for this code.

    False means the Belgian engine is being used as a proxy — the frontend will
    show the proxy info note to the user.
    """
    code = (country_code or _FALLBACK_CODE).upper().strip()
    return code in _REGISTRY


def list_supported_countries() -> list[str]:
    """Return all ISO codes the API accepts (including proxy-served countries)."""
    return list(SUPPORTED_COUNTRIES)


def list_countries_with_engine() -> list[str]:
    """Return ISO codes that have a dedicated (non-proxy) tax engine."""
    return list(COUNTRIES_WITH_ENGINE)