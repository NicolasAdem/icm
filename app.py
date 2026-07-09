"""
app.py — ICM Flask API server

Key capabilities:
  - Birth date precision: accepts full ISO date (birthDate) or year+month+day
    components; falls back to mid-year when only year is given.
  - Pricing endpoint /price: bisection loop exposed as REST API.
  - Multiple income streams: incomeList array accepted alongside legacy flat
    fields for backward compatibility.
  - Dependant events: dependantEvents array accepted and passed through to the
    simulation engine.
  - Wealth projections: wealthBefore, wealthAfter, wealthDelta included in the
    /simulate response for frontend charting and scenario comparison.
  - Belgian tax engine: EmployeeSalary net income computed via tax_engine_be.py
    (2025 PIT + NSSO); integrated in the simulation layer.
  - Input validation: validate_simulate_request / validate_price_request called
    before _build_input(); structured exception handling on all routes; no Python
    traceback ever returned to HTTP callers.
  - Scenario analysis: POST /simulate/scenarios runs optimistic / base /
    pessimistic projections in three sequential simulation passes.
  - Product merge fix: is_client_provided flag ensures client-specified product
    rates are never silently overridden by dummy defaults.

Run:
    python app.py

Then open http://localhost:5000 in your browser.
Frontend HTML, CSS, and JS are served from frontend/.
Python modules (model, simulators, engines) live under backend/.
"""

import json
import logging
import os
import re
import sys
import traceback
import calendar as _calendar
from datetime import date
from decimal import Decimal
from pathlib import Path

from flask import Flask, request, jsonify, Response, send_from_directory, g

# ── Directory layout ─────────────────────────────────────────────────────────
# ROOT        = icm/                      (this file lives here)
# BACKEND     = icm/backend/              (model, simulators, engines, data, tests)
# FRONTEND    = icm/frontend/             (HTML shells, css/, js/, static/)
# ADDITIONALS = icm/additionals/          (parameters.json, golden fixtures)
ROOT     = Path(__file__).parent
BACKEND  = ROOT / "backend"
FRONTEND = ROOT / "frontend"
INSTITUTIONS_DIR = ROOT / "config" / "institutions"

# Add backend/ to sys.path so that `from model import ...`, `from simulators...`
# and `from engines...` all resolve correctly regardless of working directory.
sys.path.insert(0, str(BACKEND))

from backend.model import Input, Parameters, Output, OutputResults, BiSection, PairXY
from backend.model.utils import Utils
from backend.model.model_simple import (
    InputPersonalia, InputIncome, InputProduct, InputProject, InputExpectedResults
)

from backend.simulators.simulator import Simulator

# Request validation — all required fields are checked before the simulation runs.
# Returns HTTP 400 with a structured error list on invalid input.
from backend.engines.input_validator import validate_simulate_request, validate_price_request

# Raichu — Tax engine registry
from backend.engines.tax.tax_engine_registry import (
    get_tax_engine,
    has_dedicated_engine,
    list_supported_countries,
)
from backend.engines.profession_curve_registry import (
    get_curve_path,
    has_dedicated_curves,
)
from backend.engines.profession_curve_engine import ProfessionCurveEngine

# Currency middleware — imported here so the converter is pre-warmed at startup
# (live ECB rate fetched once) before the first request arrives.
# The engine itself imports get_converter() internally; this import just ensures
# the singleton is initialised at a predictable point in the startup sequence.
from backend.data.currency_middleware import get_converter as _init_currency_converter

# ── Logging setup ────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="[ICM %(levelname)s] %(message)s",
)
log = logging.getLogger("icm")


# ══════════════════════════════════════════════════════════════════════════════
# Three-layer parameter system
#
#   1. config/parameters.json           — universal scaffold (institution-agnostic)
#   2. config/countries/{cc}.json       — country-specific data (per request)
#   3. config/institutions/{id}.json    — institution overrides (per API key)
#
# Merge order: default → country → institution (later overrides earlier).
# Every layer is optional — missing files fall back gracefully.
# ══════════════════════════════════════════════════════════════════════════════

_DEFAULT_RAW: dict = {}
_COUNTRY_RAW: dict[str, dict] = {}   # "BE" → raw be.json dict, "NL" → raw nl.json, …


def _find_and_load_parameters() -> Parameters:
    """Load the universal scaffold and all country files. Returns the Belgian default."""
    global _DEFAULT_RAW, _COUNTRY_RAW

    # ── 1. Universal scaffold ─────────────────────────────────────────────
    candidates = [
        ROOT / "config" / "parameters.json",
        ROOT / "additionals" / "parameters.json",
        ROOT / "parameters.json",
    ]
    default_path = None
    for path in candidates:
        if path.exists():
            default_path = path
            break
    if default_path is None:
        raise FileNotFoundError(
            f"parameters.json not found. Tried: {[str(c) for c in candidates]}"
        )
    with open(default_path, "r", encoding="utf-8") as fh:
        _DEFAULT_RAW = json.load(fh)

    # ── 2. Country files ──────────────────────────────────────────────────
    countries_dir = ROOT / "config" / "countries"
    if countries_dir.exists():
        for country_file in sorted(countries_dir.glob("*.json")):
            cc = country_file.stem.upper()
            try:
                with open(country_file, "r", encoding="utf-8") as fh:
                    raw = json.load(fh)
                # Strip documentation-only keys (start with _ or named README)
                _COUNTRY_RAW[cc] = {
                    k: v for k, v in raw.items()
                    if not k.startswith("_") and k != "README"
                }
                log.info("Country file loaded: %s (%s)", cc, country_file.name)
            except Exception as exc:
                log.error("Failed to load country file %s: %s", country_file, exc)
    else:
        log.warning(
            "config/countries/ not found — all requests use parameters.json only. "
            "Create config/countries/be.json to enable country-specific parameters."
        )

    # ── 3. Auto-inject ProfessionList from curve files ────────────────────
    # For countries that have a calibrated professions_XX.json but no
    # ProfessionList key in their country JSON (currently every country
    # except BE), populate _COUNTRY_RAW[cc]["ProfessionList"] at startup
    # from the curve file.  This wires the two data sources together so
    # Parameters.search_profession_using_name() works for all countries,
    # not just BE.
    #
    # BE is explicitly excluded: be.json already carries a hand-calibrated
    # ProfessionList and must never be silently overwritten.
    #
    # Non-EUR curve files (CH/CHF, DK/DKK, GB/GBP, NO/NOK, SE/SEK) have
    # their monetary fields converted to EUR using the shared
    # CurrencyConverter singleton, which is pre-warmed immediately after
    # this function returns.  Because the converter is initialised lazily
    # (the singleton is created on first call), calling get_converter()
    # here is safe — it will fetch live ECB rates or fall back to the
    # hardcoded 2026-04 rates exactly as it does for ProfessionCurveEngine.
    _curves_dir = BACKEND / "data" / "profession_curves"
    for cc, raw in _COUNTRY_RAW.items():
        if "ProfessionList" in raw:
            # Country already has a calibrated ProfessionList (e.g. BE) — leave it.
            continue
        curve_path = _curves_dir / f"professions_{cc.lower()}.json"
        if not curve_path.exists():
            continue
        try:
            with open(curve_path, "r", encoding="utf-8") as fh:
                curve_data = json.load(fh)
            if curve_data.get("stub", False):
                log.info(
                    "Skipping ProfessionList injection for %s: curve file is a stub.", cc
                )
                continue
            professions = curve_data.get("professions", [])
            if not professions:
                continue

            dataset_currency = str(
                (curve_data.get("metadata") or {}).get("currency") or "EUR"
            ).upper().strip()
            needs_conversion = dataset_currency != "EUR"

            profession_list: list[dict] = []
            for prof in professions:
                name = prof.get("name")
                if not name:
                    continue
                income_at_start      = prof.get("income_at_start")
                income_at_retirement = prof.get("income_at_retirement")
                income_when_retired  = prof.get("income_when_retired")
                if needs_conversion:
                    try:
                        _conv = _init_currency_converter()
                        if income_at_start is not None:
                            income_at_start = Utils.convert_currency_amount(
                                income_at_start, dataset_currency, "EUR"
                            )
                        if income_at_retirement is not None:
                            income_at_retirement = Utils.convert_currency_amount(
                                income_at_retirement, dataset_currency, "EUR"
                            )
                        if income_when_retired is not None:
                            income_when_retired = Utils.convert_currency_amount(
                                income_when_retired, dataset_currency, "EUR"
                            )
                    except Exception as conv_exc:
                        log.warning(
                            "Currency conversion failed for %s profession '%s': %s — "
                            "using raw %s values.",
                            cc, name, conv_exc, dataset_currency,
                        )
                profession_list.append({
                    "Name":                          name,
                    "Code":                          None,
                    "AgeOfStart":                    prof.get("age_of_start"),
                    "IncomeGrowthPerYear":            prof.get("income_growth_per_year"),
                    "IncomeAtStart":                  income_at_start,
                    "IncomeAtRetirement":             income_at_retirement,
                    "IncomeWhenRetired":              income_when_retired,
                    "GroupInsuranceEmployerFraction": prof.get(
                        "group_insurance_employer_fraction", 0.0
                    ),
                })

            raw["ProfessionList"] = profession_list
            log.info(
                "ProfessionList auto-injected for %s: %d professions from %s%s.",
                cc,
                len(profession_list),
                curve_path.name,
                f" (converted from {dataset_currency})" if needs_conversion else "",
            )
        except Exception as exc:
            log.warning(
                "Could not auto-inject ProfessionList for %s from %s: %s",
                cc, curve_path.name, exc,
            )

    # ── Build the Belgian default (BE is the universal fallback) ──────────
    merged_be = {**_DEFAULT_RAW, **_COUNTRY_RAW.get("BE", {})}
    obj = Parameters.from_dict(merged_be)
    # Utils.load_from_parameters sets two class-level fallback constants:
    #   Utils.RENTAL_PROPERTY_MULTIPLIER  (fallback when parameters.rental_property_multiplier is None)
    #   Utils.SCORE_RESCALE_DIVISOR       (fallback when _get_score_rescale_divisor finds None)
    # Called with _DEFAULT_RAW (the neutral scaffold) so the class-level fallbacks
    # reflect the scaffold's own defaults, not any country-specific overrides.
    # Per-request values always come from the Parameters object built by
    # _get_parameters_for_request(); the class-level constants are only reached
    # when a country file omits the key entirely — in that case falling back to
    # the scaffold default is the correct and safe behaviour.
    Utils.load_from_parameters(_DEFAULT_RAW)
    log.info(
        "Parameters loaded from %s  (ScoreRescaleDivisor=%.0f, countries: %s)",
        default_path, Utils.SCORE_RESCALE_DIVISOR, list(_COUNTRY_RAW.keys()),
    )
    return obj


try:
    PARAMETERS: Parameters = _find_and_load_parameters()
    _PARAMS_OK = True
except FileNotFoundError as _e:
    log.error("FATAL: %s", _e)
    PARAMETERS = None  # type: ignore[assignment]
    _PARAMS_OK = False


# ── Currency converter startup ────────────────────────────────────────────────
# Pre-warm the shared CurrencyConverter singleton so the live ECB rate fetch
# happens at server startup rather than on the first income curve evaluation.
# If the network is unavailable, the converter falls back to hardcoded 2026-04
# rates automatically — no action required.
try:
    _currency_converter = _init_currency_converter()
    log.info(
        "Currency converter ready  (source: %s, date: %s).",
        _currency_converter._rate_source,
        _currency_converter._rate_date or "fallback",
    )
except Exception as _exc:
    log.warning(
        "Currency converter startup failed: %s  "
        "Fallback rates (2026-04) will be used for non-EUR countries (CH, DK, GB, NO, SE).",
        _exc,
    )


# ══════════════════════════════════════════════════════════════════════════════
# Multi-institution registry — Option B
#
# Layout:
#   config/institutions/{institution_id}.json   ← parameter overrides per bank
#
# API key convention:
#   Environment variable ICM_KEY_{INSTITUTION_ID_UPPER} holds each bank's key.
#   Example: institution file "belfius.json"  →  env var ICM_KEY_BELFIUS
#
# Backward compatibility:
#   If no institution files exist and ICM_API_KEY is set, the server operates
#   in legacy single-key mode using the default PARAMETERS for all requests.
#
# Empty / minimal institution file:
#   An institution file may be empty ({}) or omit any subset of keys — missing
#   keys fall back to the corresponding value in the default parameters.json.
# ══════════════════════════════════════════════════════════════════════════════

# Maps api_key_value → institution_id, built at startup.
_API_KEY_REGISTRY: dict[str, str] = {}

# Cached merged Parameters per institution (Belgian default — for backward compat).
_INST_PARAMETERS: dict[str, Parameters] = {}

# Raw institution override dicts — used by _get_parameters_for_request to re-merge
# with the per-request country layer.
_INST_RAW: dict[str, dict] = {}

# Legacy single-key (backward compat — used when no institution files exist).
_LEGACY_API_KEY: str | None = os.environ.get("ICM_API_KEY")


def _merge_institution_raw(default_raw: dict, institution_raw: dict) -> dict:
    """
    Merge an institution override dict on top of the default parameters dict.

    Rules:
    - Scalar keys (DiscountRatePerYear, ScoreRescaleDivisor, etc.) in the
      institution file overwrite the default value.
    - List keys (ProfessionList, ProductAtPrimaryList, etc.) from the
      institution file replace the entire default list when present.
    - Keys absent from the institution file are inherited from the default.
    - An empty institution file ({}) is treated as "use all defaults".
    """
    if not institution_raw:
        return default_raw
    merged = dict(default_raw)
    merged.update(institution_raw)
    return merged


def _strip_institution_doc_keys(raw: dict) -> dict:
    """
    Remove documentation-only keys from an institution JSON dict.

    Strips:
      - Keys starting with "_"   (e.g. "_comment", "_version_note")
      - Keys ending with "_note" (e.g. "DiscountRate_note")
      - The literal key "README"

    A single helper is used everywhere institution files are read so the
    stripping logic is consistent — previously _load_institution_parameters
    and _build_institution_registry used different rules on the same files.
    """
    return {
        k: v for k, v in raw.items()
        if not k.startswith("_") and not k.endswith("_note") and k != "README"
    }


def _load_institution_parameters(institution_id: str) -> Parameters:
    """
    Load config/institutions/{institution_id}.json, merge it over the default
    parameters, and return a fully populated Parameters object.

    Falls back to default PARAMETERS if:
    - The institution file does not exist.
    - The file is empty or contains only {}.
    - The file cannot be parsed.
    """
    inst_path = INSTITUTIONS_DIR / f"{institution_id}.json"
    if not inst_path.exists():
        log.warning(
            "Institution file not found for '%s' — using default parameters.",
            institution_id,
        )
        return PARAMETERS

    try:
        with open(inst_path, "r", encoding="utf-8") as fh:
            content = fh.read().strip()

        # Empty file check — treat as "use defaults entirely".
        if not content or content in ("{}", "{ }"):
            log.info(
                "Institution file for '%s' is empty — using default parameters.",
                institution_id,
            )
            return PARAMETERS

        institution_raw = json.loads(content)

        # Strip documentation-only keys before merging.
        institution_clean = _strip_institution_doc_keys(institution_raw)

        if not institution_clean:
            log.info(
                "Institution file for '%s' contains only notes — using default parameters.",
                institution_id,
            )
            return PARAMETERS

        # Merge: institution values override the neutral scaffold defaults.
        # Using _DEFAULT_RAW (not PARAMETERS.to_dict()) ensures the base is the
        # country-agnostic scaffold — BE-specific values never bleed into
        # institutions operating in other countries.
        # Note: _INST_PARAMETERS is used only as an existence guard in
        # _get_parameters_for_request(); the per-request merge is re-built there
        # from _DEFAULT_RAW + country layer + institution raw.
        merged_raw = _merge_institution_raw(_DEFAULT_RAW, institution_clean)
        merged_params = Parameters.from_dict(merged_raw)

        log.info(
            "Institution '%s' parameters loaded and merged with defaults.",
            institution_id,
        )
        return merged_params

    except Exception as exc:
        log.error(
            "Failed to load institution file for '%s': %s — using default parameters.",
            institution_id, exc,
        )
        return PARAMETERS


def _build_institution_registry() -> None:
    """
    Scan config/institutions/ at startup. For each {institution_id}.json found,
    look for env var ICM_KEY_{INSTITUTION_ID_UPPER}. If found, register the
    key → institution_id mapping and cache both the raw override dict and
    a Belgian-default merged Parameters object.
    """
    if not INSTITUTIONS_DIR.exists():
        log.info("No config/institutions/ directory found — running in single-key mode.")
        return

    registered = 0
    for inst_file in sorted(INSTITUTIONS_DIR.glob("*.json")):
        institution_id = inst_file.stem.lower()
        if institution_id == "registry":
            continue
        env_var = f"ICM_KEY_{institution_id.upper()}"
        api_key = os.environ.get(env_var)
        if not api_key:
            log.info(
                "Institution '%s' found but env var %s is not set — skipping.",
                institution_id, env_var,
            )
            continue

        # Load and store the raw overrides
        inst_params = _load_institution_parameters(institution_id)
        _API_KEY_REGISTRY[api_key] = institution_id
        _INST_PARAMETERS[institution_id] = inst_params

        # Also store the raw dict for per-request country merging
        inst_path = INSTITUTIONS_DIR / f"{institution_id}.json"
        try:
            with open(inst_path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            _INST_RAW[institution_id] = _strip_institution_doc_keys(raw)
        except Exception as exc:
            log.warning(
                "Could not re-read institution file '%s' for raw-override cache: %s "
                "— per-request country merging will use empty overrides for this institution.",
                institution_id, exc,
            )
            _INST_RAW[institution_id] = {}
        registered += 1
        log.info("Institution '%s' registered (env var: %s).", institution_id, env_var)

    if registered == 0:
        log.info(
            "Institution files found in config/institutions/ but no ICM_KEY_* env vars "
            "are set. Running in single-key mode."
        )
    else:
        log.info("%d institution(s) registered.", registered)


# Run at startup.
_build_institution_registry()


def _resolve_request_country_code(default: str = "BE") -> str:
    """
    Resolve the request country from query params first, then JSON body.

    This keeps GET /parameters country-aware while preserving the existing
    POST body contract for /simulate, /price, and /simulate/scenarios.
    Unknown or missing values are normalized later by the merge layer.
    """
    try:
        country_from_query = request.args.get("country")
        if country_from_query:
            return str(country_from_query).upper().strip()
    except Exception:
        pass  # No query params available (e.g. non-GET request) — fall through to JSON body.

    try:
        data = request.get_json(force=True, silent=True) or {}
        return str(data.get("country", default)).upper().strip()
    except Exception:
        return default


def _get_parameters_for_request() -> Parameters:
    """
    Return the merged Parameters for the current request.

    Merge order: default scaffold → country file → institution overrides.

    Country is read from the request JSON body (field: "country", default "BE").
    Institution is identified by the API key stored in flask.g by check_api_key().

    Falls back gracefully: unknown country → Belgian data, unknown institution → no overrides.
    Always returns a valid Parameters object.
    """
    country_code = _resolve_request_country_code()

    institution_id = getattr(g, "institution_id", None)

    # Merge: default + country (fallback to BE if country not found) + institution
    country_raw = _COUNTRY_RAW.get(country_code, _COUNTRY_RAW.get("BE", {}))
    merged = {**_DEFAULT_RAW, **country_raw}

    if institution_id and institution_id in _INST_PARAMETERS:
        # Re-merge using the institution's raw overrides on top of country-merged base.
        # _INST_RAW entries are already stripped of doc keys by _strip_institution_doc_keys
        # at registry build time, so no further filtering is needed here.
        inst_raw = _INST_RAW.get(institution_id, {})
        merged.update(inst_raw)

    return Parameters.from_dict(merged)


def _get_score_rescale_divisor(parameters: Parameters) -> float:
    """Resolve the score scaling divisor without mutating global request-shared state."""
    divisor = getattr(parameters, "score_rescale_divisor", None)
    if divisor is None:
        return Utils.SCORE_RESCALE_DIVISOR
    try:
        divisor_f = float(divisor)
    except (TypeError, ValueError):
        return Utils.SCORE_RESCALE_DIVISOR
    return divisor_f if abs(divisor_f) > Utils.EPSILON else Utils.SCORE_RESCALE_DIVISOR


def _list_full_model_countries() -> list[str]:
    """
    Countries with a calibrated end-to-end browser model:
    dedicated country layer, dedicated tax engine, and dedicated profession curves.
    """
    return [
        code
        for code in list_supported_countries()
        if code in _COUNTRY_RAW and has_dedicated_engine(code) and has_dedicated_curves(code)
    ]


def _has_full_country_model(country_code: str) -> bool:
    code = str(country_code or "BE").upper().strip()
    return code in _list_full_model_countries()


def _country_not_ready_error(country_code: str) -> str:
    supported = ", ".join(_list_full_model_countries())
    code = str(country_code or "BE").upper().strip()
    return (
        f"Country '{code}' is not fully calibrated in ICM yet. "
        f"Supported browser simulation countries: {supported}."
    )


def _load_curve_professions_for_country(country_code: str) -> list[dict]:
    """
    Return profession catalog entries from the country's curve dataset.

    incomeAtStart is normalized to EUR so the browser keeps sending EUR inputs
    even when the source dataset is stored in a local currency such as DKK.
    """
    code = str(country_code or "BE").upper().strip()
    if not _has_full_country_model(code):
        return []

    # Serve the catalog from the ProfessionCurveEngine rather than re-reading
    # the curve file from disk (2026-07).  The engine is the single source of
    # truth: it has already converted all monetary fields to EUR, and it
    # includes the synthesised generic archetypes ("Employee Private Sector
    # (aggregate)", ...) so users who don't know their exact profession can
    # still select an option that activates curve mode.
    try:
        engine = ProfessionCurveEngine.instance(code)
        professions = engine.all_professions()
    except Exception as exc:
        log.warning("Could not load profession curve catalog for %s: %s", code, exc)
        return []

    catalog = []
    for prof in professions:
        name = prof.get("name")
        income_at_start = prof.get("income_at_start")
        if not name or income_at_start is None:
            continue
        catalog.append({
            "name": name,
            "employmentType": prof.get("employment_type"),
            "incomeAtStart": income_at_start,
            "sourceCurrency": "EUR",
            "isAggregate": bool(prof.get("_synthetic", False)),
        })

    return sorted(catalog, key=lambda prof: str(prof.get("name", "")).lower())


def _build_model_meta(
    parameters: Parameters,
    country_code: str,
    *,
    warnings: "list[str] | None" = None,
    scenario: "str | None" = None,
) -> dict:
    requested_country = str(country_code or "BE").upper().strip()
    resolved_country = requested_country if requested_country in _COUNTRY_RAW else "BE"
    dedicated_engine = has_dedicated_engine(requested_country)
    dedicated_curves = has_dedicated_curves(requested_country)
    model_warnings = list(warnings or [])
    if not dedicated_engine:
        model_warnings.append(
            f"No dedicated tax engine for {requested_country}; Belgian proxy logic may be used."
        )
    if not dedicated_curves:
        model_warnings.append(
            f"No dedicated profession curves for {requested_country}; fallback profession logic may be used."
        )
    if requested_country not in _COUNTRY_RAW:
        model_warnings.append(
            f"No dedicated country configuration for {requested_country}; BE country layer used."
        )

    return {
        "countryRequested": requested_country,
        "countryResolved": resolved_country,
        "institution": getattr(g, "institution_id", None) or "default",
        "parameterVersion": getattr(parameters, "version", None),
        "parameterEffectiveFrom": getattr(parameters, "effective_from", None),
        "scoreRescaleDivisor": _get_score_rescale_divisor(parameters),
        "hasDedicatedTaxEngine": dedicated_engine,
        "hasDedicatedProfessionCurves": dedicated_curves,
        "warnings": model_warnings,
        "scenario": scenario,
    }


# ══════════════════════════════════════════════════════════════════════════════
# Flask app & CORS
# ══════════════════════════════════════════════════════════════════════════════

_PROTECTED_PREFIXES: frozenset[str] = frozenset({
    "/price",
    "/simulate/scenarios",
})

app = Flask(__name__, static_folder=None)


def _add_cors(response: Response) -> Response:
    response.headers["Access-Control-Allow-Origin"]  = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    # X-API-Key must be listed here — without it the browser's CORS preflight
    # (OPTIONS) succeeds but the browser then blocks the real POST for
    # /simulate/scenarios and /price because X-API-Key is a non-simple header
    # that was not advertised as allowed.  This was the root cause of the
    # "Cannot reach server on port 5000" and "Scenario analysis failed: Failed
    # to fetch" errors seen when using the frontend against a running server.
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-API-Key"
    return response


@app.after_request
def after_request(response: Response) -> Response:
    return _add_cors(response)


@app.before_request
def check_api_key():
    """
    Authenticate requests and bind the institution identity to the request context.

    Multi-institution mode (Option B — production):
      Each bank has its own API key stored in ICM_KEY_{INSTITUTION_ID_UPPER}.
      The key is looked up in _API_KEY_REGISTRY; the matched institution_id is
      stored in flask.g so _get_parameters_for_request() can retrieve the
      correct parameter set for this request.

    Legacy single-key mode (backward compatible — development / pilot):
      If _API_KEY_REGISTRY is empty and ICM_API_KEY is set, the old single-key
      check applies and all requests use the default PARAMETERS.

    Dev mode (no keys configured at all):
      Auth is disabled — all requests pass through using default PARAMETERS.
    """
    if request.method == "OPTIONS":
        return None  # CORS preflight — never block

    path = request.path
    is_protected = any(
        path == p or path.startswith(p + "/") for p in _PROTECTED_PREFIXES
    )

    provided_key = request.headers.get("X-API-Key", "")

    # ── Multi-institution mode ────────────────────────────────────────────
    # Always resolve the institution identity from the key so that unprotected
    # endpoints (e.g. GET /parameters) can personalise their response via
    # g.institution_id.  Auth enforcement (401) only applies to protected paths.
    if _API_KEY_REGISTRY:
        institution_id = _API_KEY_REGISTRY.get(provided_key)
        if institution_id:
            g.institution_id = institution_id
            log.info("Request authenticated as institution '%s'.", institution_id)
        elif is_protected:
            log.warning("Unauthorized request to %s — key not in registry.", path)
            return jsonify({"error": "Unauthorized — invalid or missing X-API-Key."}), 401
        return None

    # ── Legacy single-key mode ────────────────────────────────────────────
    if _LEGACY_API_KEY:
        if is_protected and provided_key != _LEGACY_API_KEY:
            log.warning("Unauthorized request to %s — key missing or incorrect.", path)
            return jsonify({"error": "Unauthorized — X-API-Key header required."}), 401
        return None

    # ── Dev mode — no keys configured ────────────────────────────────────
    return None


@app.route("/simulate",           methods=["OPTIONS"])
@app.route("/price",              methods=["OPTIONS"])
@app.route("/simulate/scenarios", methods=["OPTIONS"])
@app.route("/parameters",         methods=["OPTIONS"])
def preflight() -> Response:
    return jsonify({}), 200  # type: ignore[return-value]


# ══════════════════════════════════════════════════════════════════════════════
# /parameters
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/parameters", methods=["GET"])
def get_parameters():
    if not _PARAMS_OK:
        return jsonify({"error": "parameters.json not loaded"}), 500

    requested_country = _resolve_request_country_code()
    resolved_country = requested_country if requested_country in _COUNTRY_RAW else "BE"
    params = _get_parameters_for_request()
    institution_id = getattr(g, "institution_id", None)

    professions = _load_curve_professions_for_country(resolved_country)
    if not professions:
        professions = [
            {"name": p.name, "code": p.code, "incomeAtStart": p.income_at_start}
            for p in params.profession_list
            if p.name and p.income_at_start is not None
        ]
    income_types = [
        {"name": i.name, "weight": i.weight, "typeOfEuro": i.type_of_euro}
        for i in params.income_list
        if i.name
    ]
    products_at_primary = [
        {"name": p.name, "rate": p.rate_per_year, "growth": p.growth_per_year,
         "type": p.type, "group": p.group}
        for p in params.product_at_primary_list
        if p.name
    ]
    products_elsewhere = [
        {"name": p.name, "rate": p.rate_per_year, "growth": p.growth_per_year,
         "type": p.type, "group": p.group}
        for p in params.product_elsewhere_list
        if p.name
    ]
    return jsonify({
        "institution":         institution_id or "default",
        "countryRequested":    requested_country,
        "countryResolved":     resolved_country,
        "professions":         professions,
        "incomeTypes":         income_types,
        "productsAtPrimary":   products_at_primary,
        "productsElsewhere":   products_elsewhere,
        "ageOfRetirement":     params.age_of_retirement,
        "ageOfStart":          params.age_of_start,
        "discountRatePerYear": params.discount_rate_per_year,
        "scoreRescaleDivisor": _get_score_rescale_divisor(params),
        "version":             params.version,
        "effectiveFrom":       params.effective_from,
        "supportedCountries":  _list_full_model_countries(),
        "allAcceptedCountries": list_supported_countries(),
    })


# ══════════════════════════════════════════════════════════════════════════════
# ENHANCEMENT 01 — Birth date precision
# ══════════════════════════════════════════════════════════════════════════════

def _parse_birth_date(data: dict) -> date:
    """
    Parse the client's full date of birth from the request payload.

    Priority:
      1. birthDate  — ISO string "YYYY-MM-DD"          (preferred, full precision)
      2. birthYear + birthMonth + birthDay              (integer components)
      3. birthYear only                                 (July 1 mid-year fallback,
                                                         logged as a warning)

    Raises ValueError if no date information is present at all.
    """
    # --- 1. Full ISO date string ---
    birth_date_str = data.get("birthDate")
    if birth_date_str:
        try:
            return date.fromisoformat(str(birth_date_str).strip())
        except ValueError:
            log.warning(
                "birthDate '%s' is not a valid ISO date — trying year/month/day components.",
                birth_date_str,
            )

    # --- 2 & 3. Year (+ optional month / day) ---
    birth_year = data.get("birthYear")
    if birth_year is None:
        raise ValueError(
            "No date of birth supplied. Provide 'birthDate' (ISO string, e.g. '1978-10-21') "
            "or at minimum 'birthYear' (integer)."
        )

    birth_year  = int(birth_year)
    birth_month = data.get("birthMonth")
    birth_day   = data.get("birthDay")

    if birth_month is None and birth_day is None:
        log.warning(
            "Only birthYear=%d provided — using July 1 as mid-year approximation. "
            "Provide 'birthDate' or 'birthMonth'+'birthDay' for full precision.",
            birth_year,
        )
        return date(birth_year, 7, 1)

    month = max(1, min(12, int(birth_month))) if birth_month is not None else 7
    day   = max(1,          int(birth_day))   if birth_day   is not None else 1

    # Clamp day to the actual number of days in that month.
    # (No upper pre-clamp to 31 — last_day is the authoritative ceiling.)
    last_day = _calendar.monthrange(birth_year, month)[1]
    if day > last_day:
        log.warning(
            "birthDay %d is invalid for %d-%02d (max %d) — clamping to %d.",
            day, birth_year, month, last_day, last_day,
        )
        day = last_day

    return date(birth_year, month, day)


def _validate_birth_date_age(birth_date: date, parameters) -> None:
    """
    Raise ValueError if the client's age today is less than AgeOfStart.

    A client younger than AgeOfStart causes months_to_roll_back to be negative
    in _initialize_incomes_acquired(), which means range() receives a negative
    argument, silently skips all iterations, and produces an overestimated
    acquired wealth figure.

    AgeOfStart is read from the merged parameters for the current request so the
    check stays consistent even if AgeOfStart differs per institution/country.
    """
    age_of_start = getattr(parameters, "age_of_start", None) or 25
    today = date.today()
    age_years = (today - birth_date).days / 365.25
    if age_years < age_of_start:
        raise ValueError(
            f"Client date of birth {birth_date.isoformat()} implies age "
            f"{age_years:.1f} years, which is below the model's minimum "
            f"starting age of {age_of_start}. Please use a date of birth "
            f"corresponding to a client who is at least {age_of_start} years old."
        )


# ══════════════════════════════════════════════════════════════════════════════
# ENHANCEMENT 03 — Multiple income streams
# ══════════════════════════════════════════════════════════════════════════════

def _canonical_income_type_from_profession(
    country_code: str,
    profession_name: str | None,
) -> str | None:
    if not profession_name:
        return None

    for prof in _load_curve_professions_for_country(country_code):
        if prof.get("name") != profession_name:
            continue
        employment_type = str(prof.get("employmentType") or "").upper().strip()
        if employment_type == "EMPLOYEESALARY":
            return "EmployeeSalary"
        if employment_type == "SELFEMPLOYEDINCOME":
            return "SelfEmployedIncome"
        if employment_type == "CIVILSERVANT":
            return "CivilServant"
        return None
    return None


def _parse_income_list(data: dict, country_code: str = "BE", params: "Parameters | None" = None) -> tuple[list, list[str]]:
    """
    Build a list of InputIncome objects from the request payload.

    Accepts:
      incomeList: [{type, profession, amount, fractionOfTime}, ...]   (new)
      OR legacy flat fields: incomeType, profession, incomeAmount,
                             fractionOfTime                           (backward compat)

    RentFuture income (project-generated) is handled separately via
    projectRentFuture and must NOT appear in incomeList.

    Returns (income_list, warnings) where warnings is a list of human-readable
    strings to surface in the API response when silent fallbacks were applied
    (e.g. profession not found → income_at_start defaulted).

    params: pre-resolved Parameters for this request.  When None,
            _get_parameters_for_request() is called as a fallback (legacy path
            only, kept for backward compatibility during transition).
    """
    income_list_raw = data.get("incomeList")

    if income_list_raw and isinstance(income_list_raw, list):
        result = []
        for idx, entry in enumerate(income_list_raw):
            if not isinstance(entry, dict):
                log.warning("incomeList[%d] is not an object — skipping.", idx)
                continue
            try:
                amount = float(entry.get("amount", 0))
            except (TypeError, ValueError):
                amount = 0.0
            if amount <= 0:
                log.warning("incomeList[%d] has no positive amount — skipping.", idx)
                continue
            inc = InputIncome()
            inc.profession       = str(entry.get("profession") or "EMPLOYEE PRIVATE SECTOR")
            inc.type             = (
                _canonical_income_type_from_profession(country_code, inc.profession)
                or str(entry.get("type", "EmployeeSalary"))
            )
            inc.fraction_of_time = float(entry.get("fractionOfTime", 1.0))
            inc.amount           = amount
            result.append(inc)
        if result:
            return result, []
        # Defense in depth: input_validator now rejects malformed incomeList
        # entries at the API boundary, so this branch should be unreachable
        # in practice.  If it does fire (e.g. a non-HTTP caller bypasses the
        # validator), refuse to silently fabricate a default salary — raise
        # a ValueError that route handlers convert into a 400.
        raise ValueError(
            "incomeList was supplied but contained no usable entries. "
            "Each entry must include a positive 'amount'."
        )

    # ── Legacy flat-field path (backward compatible) ──────────────────────
    income_type   = data.get("incomeType", "EmployeeSalary")
    income_amount = data.get("incomeAmount")
    fraction      = float(data.get("fractionOfTime", 1.0))
    profession    = data.get("profession", "EMPLOYEE PRIVATE SECTOR")
    warnings: list[str] = []

    if income_amount is None and _PARAMS_OK:
        _req_params = params if params is not None else _get_parameters_for_request()
        prof_params = _req_params.search_profession_using_name(profession)
        if prof_params:
            income_amount = prof_params.income_at_start
        else:
            # Profession not found in parameter set — warn explicitly so the
            # caller knows a fabricated default is in use.
            income_amount = 2500.0
            msg = (
                f"Profession '{profession}' not found in parameter set for country "
                f"'{country_code}'; income defaulted to €2,500/month. "
                "Pass 'incomeAmount' explicitly to override."
            )
            log.warning(msg)
            warnings.append(msg)

    if income_amount is not None and float(income_amount) > 0:
        inc = InputIncome()
        inc.type             = (
            _canonical_income_type_from_profession(country_code, profession)
            or income_type
        )
        inc.profession       = profession
        inc.fraction_of_time = fraction
        inc.amount           = float(income_amount)
        return [inc], warnings

    return [], warnings


# ══════════════════════════════════════════════════════════════════════════════
# ENHANCEMENT 04 — Dependant events
# ══════════════════════════════════════════════════════════════════════════════

def _parse_dependant_events(data: dict) -> list:
    """
    Parse the dependantEvents array from the request payload.

    Format: [{age: 30, count: 1}, {age: 55, count: 0}, ...]
    Meaning: "at age X my total dependant count becomes Y."

    Returns events sorted by age.
    Returns [] if the key is absent (no automatic rules applied — the old
    hard-coded 'add 1 at 30' behaviour is now driven by this list instead).
    """
    events_raw = data.get("dependantEvents")
    if not events_raw or not isinstance(events_raw, list):
        return []

    events = []
    for e in events_raw:
        if isinstance(e, dict) and "age" in e and "count" in e:
            try:
                events.append({"age": int(e["age"]), "count": int(e["count"])})
            except (ValueError, TypeError):
                log.warning("Invalid dependant event %r — skipping.", e)
    return sorted(events, key=lambda x: x["age"])


# ══════════════════════════════════════════════════════════════════════════════
# Input builder (combines all enhancements)
# ══════════════════════════════════════════════════════════════════════════════

def _build_input(data: dict, params: "Parameters | None" = None) -> tuple["Input", list[str]]:
    """
    Convert the JSON body sent by the frontend into an Input object.

    Handles full birth date precision, multiple income streams via incomeList,
    and dependant lifecycle events via dependantEvents.

    params: pre-resolved Parameters for this request.  Resolved once at the
            route handler and passed through here and into _parse_income_list to
            avoid rebuilding the full parameter object graph multiple times per
            request.  Falls back to _get_parameters_for_request() if None
            (backward-compatible default, kept for any direct call sites).

    Returns (input_obj, warnings) where warnings is a list of human-readable
    strings accumulated during input construction (e.g. income profession
    fallbacks) that should be surfaced in the API response's modelMeta.warnings.
    """
    if params is None:
        params = _get_parameters_for_request()

    build_warnings: list[str] = []
    input_obj = Input()

    # ── Raichu — Country selection ────────────────────────────────────────────
    # Resolve and store the country code.  The registry handles fallback to the
    # Belgian engine when no dedicated engine exists yet for the requested country.
    # setattr avoids static-analyser complaints for the dynamically added field.
    _country_code = str(data.get("country", "BE")).upper().strip()
    input_obj.country = _country_code  # proper field on Input; survives deep_copy
    if has_dedicated_engine(_country_code):
        log.info("Country: %s — dedicated tax engine available.", _country_code)
    else:
        log.info(
            "Country: %s — no dedicated engine yet; Belgian parameters used as proxy.",
            _country_code,
        )

    # ── Personalia ────────────────────────────────────────────────────────
    personalia = InputPersonalia()
    gender_raw = data.get("gender", "Male")
    personalia.gender              = gender_raw if gender_raw in ("Male", "Female") else "?"
    personalia.dat_of_birth        = _parse_birth_date(data)         # Enh. 01
    personalia.number_of_dependants = int(data.get("dependants", 0))
    # dependant_events is a declared field on InputPersonalia — assign directly.
    personalia.dependant_events = _parse_dependant_events(data)
    input_obj.personalia = personalia

    # Enforce minimum age = AgeOfStart before proceeding.
    # Uses the params already resolved above — no redundant parameter resolution.
    _validate_birth_date_age(personalia.dat_of_birth, params)

    # ── Income ────────────────────────────────────────────────────────────
    income_list, income_warnings = _parse_income_list(data, _country_code, params)
    input_obj.income_list = income_list
    build_warnings.extend(income_warnings)

    # ── Helper: add a product only when balance is meaningful ─────────────
    def _add_product(product_list, name, balance, extra=None):
        if abs(balance) < 0.01:
            return
        p = InputProduct()
        p.name             = name
        p.balance          = balance
        p.number_of_holders = 1
        if extra:
            for k, v in extra.items():
                setattr(p, k, v)
        product_list.append(p)

    # ── Primary bank assets ────────────────────────────────────────────────────────
    # asset_rate_per_year is intentionally NOT set here.
    # InputProduct.asset_rate_per_year remains None → simulator reads it as the
    # 99999.99 sentinel → falls back to ProductAtPrimaryList[name].RatePerYear
    # from the merged parameters (scaffold → country → institution).
    # This makes primary asset rates fully configurable per country/institution
    # instead of being hardcoded to a specific value.
    _add_product(input_obj.product_at_primary_list, "Primary Current Account",
                 float(data.get("primaryCurrentBal", 0)))
    _add_product(input_obj.product_at_primary_list, "Primary Savings Account",
                 float(data.get("primarySavingsBal", 0)))
    _add_product(input_obj.product_at_primary_list, "Primary Investment",
                 float(data.get("primaryInvestBal", 0)))

    # ── Primary bank liability ─────────────────────────────────────────────────────
    crd_bal = float(data.get("primaryCreditBal", 0))
    if crd_bal > 0:
        _add_product(input_obj.product_at_primary_list, "Primary Credit", -abs(crd_bal), {
            "number_of_holders":                      int(data.get("primaryCreditHolders", 1)),
            "liability_type":                         "Constant",
            "liability_rate_per_year":                float(data.get("primaryCreditRate", 0.03)),
            "liability_remaining_maturity_in_months": int(data.get("primaryCreditMonths", 87)),
        })

    # ── Products elsewhere ────────────────────────────────────────────────
    _add_product(input_obj.product_elsewhere_list, "Savings Account",
                 float(data.get("elsSavingsBal", 0)))
    _add_product(input_obj.product_elsewhere_list, "Investment",
                 float(data.get("elsInvestmentBal", 0)))

    els_crd = float(data.get("elsCreditBal", 0))
    if els_crd > 0:
        _add_product(input_obj.product_elsewhere_list, "Credit Card", -abs(els_crd), {
            "liability_type":                         "Perpetual",
            "liability_rate_per_year":                float(data.get("elsCreditRate", 0.05)),
            "liability_remaining_maturity_in_months": int(data.get("elsCreditMonths", 99999)),
        })

    # ── Project ───────────────────────────────────────────────────────────
    project = InputProject()
    if data.get("hasProject"):
        project.amount_own_funds        = float(data.get("projectOwnFunds", 30_000))
        project.amount_credit           = float(data.get("projectCredit",  200_000))
        project.number_of_credit_takers = 1
        project.type_of_payment         = "Constant"
        project.rate_per_year           = float(data.get("projectRate", 0.025))
        project.maturity_in_months      = int(data.get("projectMonths", 240))
        # Item-11 (counterfactual rent): explicit stated rent takes priority
        # over property-value imputation and also activates the offset for
        # the OTHER segment. Parsed here so the live pipeline reaches the
        # same priority-1 rent source the back-test CSV path already uses
        # (backtest_runner.py sets project.current_monthly_rent directly).
        _current_rent = float(data.get("currentMonthlyRent", 0) or 0)
        if _current_rent > 0:
            project.current_monthly_rent = _current_rent
        # Explicit NBB borrower segment ("FTB" | "OTHER" | "BTL"); validated
        # upstream. Explicit wins over inference (documented in
        # _resolve_borrower_segment); empty string means "infer".
        _borrower = str(data.get("borrowerType") or "").upper().strip()
        if _borrower in ("FTB", "OTHER", "BTL"):
            project.borrower_type = _borrower
        rent = float(data.get("projectRentFuture", 0))
        if rent > 0:
            rent_income = InputIncome()
            rent_income.type             = "RentFuture"
            rent_income.amount           = rent
            # fraction_of_time = 0.0 for passive rental income: it occupies no
            # fraction of the client's earned-income working time.
            # IMPORTANT (S4): if simulator_income.py uses fraction_of_time as a
            # multiplier on the income amount, RentFuture must be handled as a
            # special case that bypasses that multiplication — verify in Layer 3.
            rent_income.fraction_of_time = 0.0
            project.income_list          = [rent_income]
    else:
        project.amount_own_funds        = 0.0
        project.amount_credit           = 0.0
        project.number_of_credit_takers = 1
        project.type_of_payment         = "Constant"
        project.rate_per_year           = 0.025
        project.maturity_in_months      = 240
        project.income_list             = []
    input_obj.project = project

    # ── Expected results snapshots ────────────────────────────────────────
    # Derive snapshot ages from the parameter set rather than hardcoding a fixed list.
    # Age 0 is meaningless for any real client and clutters the timeline; we start at
    # age_of_start (typically 18 or 25) and step in 10-year increments up to the
    # modelled death age (the highest entry in the life-expectancy table).
    _age_start = int(getattr(params, "age_of_start", None) or 25)
    _age_death = Utils.derive_age_of_death(params, fallback=90)
    # Build the decade list, ensuring it includes the death age itself.
    _snapshot_ages = list(range(_age_start, _age_death + 1, 10))
    if _age_death not in _snapshot_ages:
        _snapshot_ages.append(_age_death)

    exp = InputExpectedResults()
    exp.at_age             = _snapshot_ages
    exp.at_event           = ["Retirement", "Death"]
    exp.at_months_from_now = [0, 120, 240, 360]
    input_obj.expected_results = exp

    return input_obj, build_warnings


# ══════════════════════════════════════════════════════════════════════════════
# Simulation runner
# ══════════════════════════════════════════════════════════════════════════════

# Sprint E.2: SCORE_RESCALE_DIVISOR is now loaded from parameters.json at
# startup via Utils.load_from_parameters().  The previous module-level constant
# has been removed.  All references use Utils.SCORE_RESCALE_DIVISOR so the
# institution-configured value (key: ScoreRescaleDivisor in parameters.json)
# is always in effect.  See model/utils.py for the fallback default (100,000)
# and the per-institution calibration note.


def _run_simulation(
    input_obj: Input,
    parameters: "Parameters | None" = None,
    *,
    scenario: "str | None" = None,
    build_warnings: "list[str] | None" = None,
) -> dict:
    """
    Run the three-step ICM simulation and return a rich result dict.

    parameters:     explicit override (used by scenario analysis).
                    When None, uses the institution-specific parameters for the
                    current request (via _get_parameters_for_request), which falls
                    back to the global default PARAMETERS in single-key / dev mode.
    build_warnings: warnings accumulated during _build_input() (e.g. income
                    profession fallbacks) that are appended to modelMeta.warnings
                    so callers can see them in the response.
    """
    if not _PARAMS_OK or PARAMETERS is None:
        raise RuntimeError(
            "_run_simulation called before parameters.json was loaded successfully. "
            "Check server startup logs."
        )
    params = parameters if parameters is not None else _get_parameters_for_request()
    score_divisor = _get_score_rescale_divisor(params)
    audit_fallbacks = []

    input_obj.make_usable()
    input_preprocessed = input_obj.deep_copy()

    simulator             = Simulator()
    output                = Output()
    output_results_acq    = OutputResults()
    output_results_before = OutputResults()
    output_results_after  = OutputResults()

    # Step 1: acquired (back-cast to today)
    input_preprocessed.check_if_own_funds_is_somewhere_and_if_not_add_it()
    input_preprocessed.check_if_future_income_there_and_if_so_move_to_project()
    simulator.get_acquired(input_preprocessed, params, output_results_acq, output)
    input_preprocessed.check_if_acquired_is_somewhere_and_if_not_add_it(
        output_results_acq.total_balance_of_assets or 0.0,
        params,
    )

    # Step 2: before (current situation, forward from today)
    input_before = input_preprocessed.deep_copy()
    simulator.get_client_potential_score(
        input_before, params, output_results_acq,
        output_results_before, output, "Before",
    )

    # Step 3: after (post-project situation)
    input_after = input_preprocessed.deep_copy()
    input_after.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
    input_after.check_if_future_income_there_and_if_so_move_to_income()
    simulator.get_client_potential_score(
        input_after, params, output_results_acq,
        output_results_after, output, "After",
    )
    audit_fallbacks.extend((output_results_before.audit_info or {}).get("taxEngineFallbacks", []))
    audit_fallbacks.extend((output_results_after.audit_info or {}).get("taxEngineFallbacks", []))
    model_warnings = list(build_warnings or [])
    if audit_fallbacks:
        model_warnings.append(
            f"{len(audit_fallbacks)} tax-engine fallback(s) occurred; affected incomes used weight-based approximation."
        )
    model_meta = _build_model_meta(
        params,
        getattr(input_obj, "country", "BE"),
        warnings=model_warnings,
        scenario=scenario,
    )
    model_meta["taxEngineFallbacks"] = audit_fallbacks

    # ── Build timeline ────────────────────────────────────────────────────
    timeline = []
    for r in output.results_list:
        if r.label and r.total_balance_of_assets is not None:
            assets = r.total_balance_of_assets or 0.0
            liabs  = r.total_balance_of_liabilities or 0.0
            timeline.append({
                "label":       r.label,
                "assets":      assets,
                "liabilities": liabs,
                "net":         round(assets + liabs, 2),
                "current":     r.total_balance_of_current_accounts or 0.0,
                "savings":     r.total_balance_of_savings_accounts or 0.0,
                "investments": r.total_balance_of_investments or 0.0,
                "groupIns":    r.total_balance_of_group_insurances_employer or 0.0,
                "score":       (r.score or 0.0) / score_divisor,
            })

    def _fmt(r: OutputResults) -> dict | None:
        if r is None:
            return None
        assets = r.total_balance_of_assets or 0.0
        liabs  = r.total_balance_of_liabilities or 0.0
        # score (net worth rescaled) — kept for backward compatibility.
        # clvScore is the bank's SumOfPotentialProfit accumulator rescaled.
        # For Before/After results, potential_score holds the profit accumulator
        # (set unconditionally in set_from regardless of use_net_balance).
        # For the Acquired result, potential_score holds the pre-amplification
        # Potential accumulator — not meaningful as a CLV index, so we show 0.
        clv_raw = r.potential_score if r.potential_score is not None else 0.0
        clv_score = round(clv_raw / score_divisor, 4) if abs(score_divisor) > 1e-8 else 0.0
        return {
            "score":       round(r.calculate_score_rescaled(score_divisor) or 0.0, 4),
            "clvScore":    clv_score,
            "assets":      assets,
            "liabilities": liabs,
            "net":         round(assets + liabs, 2),
            "current":     r.total_balance_of_current_accounts,
            "savings":     r.total_balance_of_savings_accounts,
            "investments": r.total_balance_of_investments,
            "groupIns":    r.total_balance_of_group_insurances_employer,
        }

    # Wealth projection arrays — wealthBefore, wealthAfter, and wealthDelta are
    # included in the response for frontend charting and scenario comparison.
    # wealthBefore: net worth trajectory without the project (Before series + Acquired)
    # wealthAfter:  net worth trajectory with the project (After series)
    # Each entry: {label, net, age_or_months}
    def _wealth_label_hint(label: str) -> str:
        """Extract a concise age/months hint from a snapshot label for the frontend."""
        m = re.search(r'AtAge(\d+)', label)
        if m:
            return f"Age {m.group(1)}"
        m = re.search(r'AtMonthsFromNow(\d+)', label)
        if m:
            return f"+{m.group(1)}m"
        if 'AtEventRetirement' in label:
            return "Retirement"
        if 'AtEventDeath' in label or label in ('Before', 'After'):
            return "Death/End"
        if 'Acquired' in label:
            return "Today"
        return label

    wealth_before = [
        {
            "label":         t["label"],
            "net":           t["net"],
            "age_or_months": _wealth_label_hint(t["label"]),
        }
        for t in timeline
        if t["label"].startswith("Before") or t["label"] == "Acquired"
    ]
    wealth_after = [
        {
            "label":         t["label"],
            "net":           t["net"],
            "age_or_months": _wealth_label_hint(t["label"]),
        }
        for t in timeline if t["label"].startswith("After")
    ]
    before_final = next(
        (t["net"] for t in reversed(timeline) if t["label"] == "Before"), None
    )
    after_final = next(
        (t["net"] for t in reversed(timeline) if t["label"] == "After"), None
    )
    wealth_delta = (
        round(after_final - before_final, 2)
        if before_final is not None and after_final is not None
        else None
    )

    return {
        "acquired":     _fmt(output_results_acq),
        "before":       _fmt(output_results_before),
        "after":        _fmt(output_results_after),
        "timeline":     timeline,
        "wealthBefore": wealth_before,
        "wealthAfter":  wealth_after,
        "wealthDelta":  wealth_delta,
        "modelMeta":    model_meta,
    }


# ══════════════════════════════════════════════════════════════════════════════
# ENHANCEMENT 02 — Pricing bisection runner
# ══════════════════════════════════════════════════════════════════════════════

def _rate_cache_key(rate: float) -> Decimal:
    """
    Normalise a float rate to an 8-decimal-place Decimal for use as a
    feasible_results cache key inside _run_pricing.

    Plain str(float) is unreliable as a dict key because floating-point
    representation can vary (e.g. str(0.03) vs str(0.030000000000000002)).
    Rounding to 8 decimal places gives ample precision beyond REQUIRED_PRECISION
    (4 places) while guaranteeing that the key stored in the loop and the key
    used in the lookup are always identical.
    """
    return round(Decimal(str(rate)), 8)


def _run_pricing(input_obj: Input, roe_target: float = 0.14, params: "Parameters | None" = None) -> dict:
    """
    Find the highest mortgage rate where ROE <= roe_target via bisection.

    params: pre-resolved Parameters for this request.  Falls back to
            _get_parameters_for_request() when None (backward-compatible default).
    """
    if not _PARAMS_OK or PARAMETERS is None:
        raise RuntimeError(
            "_run_pricing called before parameters.json was loaded successfully. "
            "Check server startup logs."
        )

    # Resolve institution parameters once for this entire pricing run.
    if params is None:
        params = _get_parameters_for_request()
    score_divisor = _get_score_rescale_divisor(params)

    REQUIRED_PRECISION = Decimal("0.0001")
    MAX_ITERATIONS     = 50

    input_obj.make_usable()
    input_preprocessed = input_obj.deep_copy()

    simulator          = Simulator()
    output_acq         = Output()
    results_acq        = OutputResults()

    input_preprocessed.check_if_own_funds_is_somewhere_and_if_not_add_it()
    input_preprocessed.check_if_future_income_there_and_if_so_move_to_project()
    simulator.get_acquired(input_preprocessed, params, results_acq, output_acq)
    input_preprocessed.check_if_acquired_is_somewhere_and_if_not_add_it(
        results_acq.total_balance_of_assets or 0.0,
        params,
    )

    def _make_after_input(inp_pre):
        """Deep-copy the pre-processed input and attach the project as a liability."""
        inp_a = inp_pre.deep_copy()
        inp_a.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        inp_a.check_if_future_income_there_and_if_so_move_to_income()
        return inp_a

    input_after    = _make_after_input(input_preprocessed)

    # Run the Before simulation once — it does not depend on the mortgage rate
    # and does not need to be repeated across bisection iterations.
    # Its potential_score is the bank's baseline profit without the mortgage.
    # Subtracting it from each After iteration's potential_score isolates the
    # incremental contribution of granting the loan, making ROE rate-sensitive
    # so the bisection converges correctly.
    _results_before_pricing = OutputResults()
    simulator.get_client_potential_score(
        input_preprocessed.deep_copy(), params, results_acq,
        _results_before_pricing, Output(), "Before",
    )
    before_potential = _results_before_pricing.potential_score or 0.0

    bi_section     = BiSection()
    iterations     = 0
    converged      = False
    last_results   = OutputResults()
    lowest_not_ok_rate: float | None = None

    feasible_results: dict = {}

    for iteration in range(1, MAX_ITERATIONS + 1):
        iterations      = iteration
        output_iter     = Output()
        results_after_i = OutputResults()

        simulator.get_client_potential_score(
            input_after, params, results_acq,
            results_after_i, output_iter, "After",
        )

        current_rate = float(input_after.project.rate_per_year or 0.0)
        roe  = simulator.get_return_on_equity(input_after, params, results_after_i, before_potential)
        pair = PairXY(
            x=Decimal(str(current_rate)),
            y=(roe <= roe_target),
        )
        bi_section.add_new_result(pair)

        # Only keep results for feasible rates — so we can serve the correct
        # snapshot even when the final iteration overshoots into infeasible territory.
        # Decimal-normalised key avoids float str() ambiguity.
        if roe <= roe_target:
            feasible_results[_rate_cache_key(current_rate)] = results_after_i
        else:
            lowest_not_ok_rate = (
                current_rate if lowest_not_ok_rate is None else min(lowest_not_ok_rate, current_rate)
            )

        if bi_section.has_converged_sufficiently(REQUIRED_PRECISION):
            converged = True
            log.info("Pricing converged after %d iterations.", iterations)
            break

        if iteration >= MAX_ITERATIONS:
            log.warning("Pricing: max iterations (%d) reached without convergence.", MAX_ITERATIONS)
            break

        new_rate = bi_section.suggest_new_x_value()
        input_preprocessed.project.rate_per_year = float(new_rate)
        input_after = _make_after_input(input_preprocessed)

    # ── Best feasible rate ────────────────────────────────────────────────
    # Distinguish three terminal states:
    #   (a) converged                  — bracketed and tightened to precision
    #   (b) max_iterations_reached     — bracketed but did not tighten in time
    #   (c) unbounded_above            — never found an infeasible rate; the
    #                                    bisection upper bound was open and
    #                                    has been walking up via repeated
    #                                    doubling.  In this case the highest
    #                                    "ok" rate is just the last (huge)
    #                                    probe and is NOT a meaningful answer.
    #   (d) no_feasible_rate_found     — never found a feasible rate either
    best_rate_decimal      = bi_section.get_highest_x_that_is_ok()
    bracketed_above        = lowest_not_ok_rate is not None
    bracketed_below        = best_rate_decimal is not None
    is_unbounded_above     = bracketed_below and not bracketed_above and not converged

    if is_unbounded_above:
        # Refuse to surface the doubling probe as the optimum.  Re-run the
        # simulation at the original seed rate so the response still carries
        # a coherent assets/liabilities snapshot for diagnostic purposes,
        # but the optimal_rate_per_year field is reported as null.
        optimal_rate = None
        log.warning(
            "Pricing: unbounded above — no infeasible rate found within %d "
            "iterations (last probe: %.6f). Returning null optimal rate.",
            MAX_ITERATIONS,
            float(best_rate_decimal) if best_rate_decimal is not None else 0.0,
        )
    else:
        optimal_rate = (
            float(best_rate_decimal)
            if best_rate_decimal is not None
            else input_after.project.rate_per_year
        )

    # Recover the simulation snapshot that corresponds to the optimal rate.
    # If it's already cached (common case), use it directly.
    # Otherwise re-run the simulation at the exact optimal rate (rare: only when
    # the feasible_results cache is empty, i.e. no iteration was ever feasible,
    # OR when we are in the unbounded_above branch and want a coherent snapshot).
    # Decimal-normalised keys guarantee the lookup matches the key stored in the loop.
    optimal_key = _rate_cache_key(optimal_rate) if optimal_rate is not None else None
    if optimal_key is not None and optimal_key in feasible_results:
        last_results = feasible_results[optimal_key]
        log.info("Pricing: using cached snapshot for optimal rate %.6f.", optimal_rate)
    elif optimal_rate is not None:
        log.info(
            "Pricing: re-running simulation at optimal rate %.6f to get accurate snapshot.",
            optimal_rate,
        )
        input_preprocessed.project.rate_per_year = optimal_rate
        input_optimal = _make_after_input(input_preprocessed)
        last_results  = OutputResults()
        simulator.get_client_potential_score(
            input_optimal, params, results_acq,
            last_results, Output(), "After",
        )
        input_after = input_optimal
    else:
        # is_unbounded_above branch: keep last_results as the empty
        # OutputResults() initialised above; the response carries
        # optimal_rate_per_year=null and assets/liabs default to 0.0.
        log.info("Pricing: unbounded_above outcome — no rate-specific snapshot recorded.")

    # ── Final ROE at the confirmed optimal rate ───────────────────────────
    if optimal_rate is not None:
        final_roe = simulator.get_return_on_equity(input_after, params, last_results, before_potential)
    else:
        final_roe = 0.0

    assets = last_results.total_balance_of_assets or 0.0
    liabs  = last_results.total_balance_of_liabilities or 0.0

    if is_unbounded_above:
        pricing_outcome = "unbounded_above"
    elif converged:
        pricing_outcome = "converged"
    elif best_rate_decimal is None:
        pricing_outcome = "no_feasible_rate_found"
    else:
        pricing_outcome = "max_iterations_reached"

    optimal_rate_out = round(optimal_rate, 6) if optimal_rate is not None else None
    optimal_rate_display = (
        f"{optimal_rate * 100:.4f} %" if optimal_rate is not None else "N/A"
    )

    return {
        "optimal_rate_per_year": optimal_rate_out,
        "optimal_rate_display":  optimal_rate_display,
        "roe_at_optimal_rate":   round(final_roe, 6) if optimal_rate is not None else None,
        "roe_target":            roe_target,
        "iterations":            iterations,
        "converged":             converged,
        "pricingMeta": {
            "outcome": pricing_outcome,
            "highestFeasibleRate": float(best_rate_decimal) if best_rate_decimal is not None else None,
            "lowestInfeasibleRate": lowest_not_ok_rate,
            "requiredPrecision": float(REQUIRED_PRECISION),
            "maxIterations": MAX_ITERATIONS,
            "feasibleRateFound": best_rate_decimal is not None,
            "incrementalRoeDefinition": "After potential_score - Before potential_score",
        },
        "modelMeta": {
            **_build_model_meta(
                params,
                getattr(input_obj, "country", "BE"),
                warnings=(
                    [
                        f"{len((last_results.audit_info or {}).get('taxEngineFallbacks', []))} tax-engine fallback(s) occurred during pricing simulation."
                    ]
                    if (last_results.audit_info or {}).get("taxEngineFallbacks")
                    else None
                ),
            ),
            "taxEngineFallbacks": (last_results.audit_info or {}).get("taxEngineFallbacks", []),
        },
        # Full After snapshot at the optimal rate — same shape as /simulate's 'after' field.
        # `score`    = net-worth rescaled (kept for backward compatibility).
        # `clvScore` = bank's SumOfPotentialProfit accumulator rescaled. This is the
        #              field the pricing UI should label as "CLV Score" — `score`
        #              contains net worth, not CLV, and labelling it as CLV produced
        #              a wrong user-facing value for every /price call.
        "simulation_after": {
            "score":       round((last_results.calculate_score_rescaled(score_divisor) or 0.0), 4),
            "clvScore":    round(
                ((last_results.potential_score or 0.0) / score_divisor),
                4,
            ) if abs(score_divisor) > 1e-8 else 0.0,
            "assets":      assets,
            "liabilities": liabs,
            "net":         round(assets + liabs, 2),
            "current":     last_results.total_balance_of_current_accounts,
            "savings":     last_results.total_balance_of_savings_accounts,
            "investments": last_results.total_balance_of_investments,
            "groupIns":    last_results.total_balance_of_group_insurances_employer,
        },
    }


# ══════════════════════════════════════════════════════════════════════════════
# ENHANCEMENT 08 — Scenario Analysis (Optimistic / Base / Pessimistic)
# ══════════════════════════════════════════════════════════════════════════════

def _apply_scenario_overrides(base_parameters: "Parameters", scenario: str) -> "Parameters":
    """
    Deep-copy *base_parameters* and apply scenario-specific adjustments.

    scenario: 'optimistic' | 'base' | 'pessimistic'

    Parameter adjustments vs. Base:
    ─────────────────────────────────────────────────────────────────────────
    Dimension                         Pessimistic   Base   Optimistic
    Income growth per year            Base − 0.5%   Base   Base + 0.5%
    Cost-to-live growth per year      Base + 1.0%   Base   Base − 0.5%
    Discount rate per year            Base + 1.0%   Base   Base − 1.0%
    Asset growth rates (product list) Base × 0.7    Base   Base × 1.3
    Life expectancy (age of death)    Base − 5 yr   Base   Base + 5 yr
    ─────────────────────────────────────────────────────────────────────────
    The deep copy is performed via JSON round-trip (to_dict → json → from_dict)
    which is safe because Parameters already has a complete to_dict/from_dict pair.
    """
    # Deep copy via round-trip serialisation — no shared mutable references.
    p = Parameters.from_dict(json.loads(json.dumps(base_parameters.to_dict())))

    if scenario == "base":
        return p  # No modifications — just a clean deep copy.

    if scenario == "optimistic":
        _income_delta   = +0.005   # +0.5 %/yr
        _ctl_delta      = -0.005   # −0.5 %/yr on cost-to-live growth
        _disc_delta     = -0.01    # −1.0 %/yr on discount rate
        _asset_factor   =  1.3     # asset growth rates × 1.3
        _life_delta     = +5.0     # +5 years life expectancy
    elif scenario == "pessimistic":
        _income_delta   = -0.005   # −0.5 %/yr
        _ctl_delta      = +0.01    # +1.0 %/yr on cost-to-live growth
        _disc_delta     = +0.01    # +1.0 %/yr on discount rate
        _asset_factor   =  0.7     # asset growth rates × 0.7
        _life_delta     = -5.0     # −5 years life expectancy
    else:
        raise ValueError(f"Unknown scenario: '{scenario}'. Expected 'optimistic', 'base', or 'pessimistic'.")

    # ── Income growth (per-profession) ────────────────────────────────────
    for prof in p.profession_list:
        if prof.income_growth_per_year is not None:
            prof.income_growth_per_year = max(0.0, prof.income_growth_per_year + _income_delta)

    # ── Cost-to-live minimum growth ───────────────────────────────────────
    if p.cost_to_live_in_month_minimum_growth_per_year is not None:
        p.cost_to_live_in_month_minimum_growth_per_year = max(
            0.0,
            p.cost_to_live_in_month_minimum_growth_per_year + _ctl_delta,
        )

    # ── Discount rate ──────────────────────────────────────────────────────
    if p.discount_rate_per_year is not None:
        p.discount_rate_per_year = max(0.001, p.discount_rate_per_year + _disc_delta)

    # ── Asset product growth rates (growth_per_year only — not liability rates) ──
    for prod in p.product_at_primary_list:
        if prod.growth_per_year is not None:
            prod.growth_per_year = max(0.0, prod.growth_per_year * _asset_factor)
    for prod in p.product_elsewhere_list:
        if prod.growth_per_year is not None:
            prod.growth_per_year = max(0.0, prod.growth_per_year * _asset_factor)

    # ── Life expectancy (all columns in age_list) ─────────────────────────
    for age_entry in p.age_list:
        if age_entry.life_expectancy_male is not None:
            age_entry.life_expectancy_male = max(0.0, age_entry.life_expectancy_male + _life_delta)
        if age_entry.life_expectancy_female is not None:
            age_entry.life_expectancy_female = max(0.0, age_entry.life_expectancy_female + _life_delta)
        if age_entry.life_expectancy is not None:
            age_entry.life_expectancy = max(0.0, age_entry.life_expectancy + _life_delta)

    return p


def _run_scenarios(
    input_obj: Input,
    base_params: "Parameters | None" = None,
    build_warnings: "list[str] | None" = None,
) -> dict:
    """
    Run the simulation three times (pessimistic / base / optimistic) and return
    all three result sets in a single dict.  Used by POST /simulate/scenarios.

    base_params:    pre-resolved Parameters for this request.
    build_warnings: warnings from _build_input() forwarded into each scenario's
                    modelMeta.warnings so callers can see them in the response.
    """
    if not _PARAMS_OK or PARAMETERS is None:
        raise RuntimeError(
            "_run_scenarios called before parameters.json was loaded successfully. "
            "Check server startup logs."
        )

    if base_params is None:
        base_params = _get_parameters_for_request()
    results = {}
    for scenario in ("pessimistic", "base", "optimistic"):
        log.info("Running scenario: %s", scenario)
        params_s = _apply_scenario_overrides(base_params, scenario)
        result_s = _run_simulation(
            input_obj.deep_copy(),
            parameters=params_s,
            scenario=scenario,
            build_warnings=build_warnings,
        )
        results[scenario] = result_s
        log.info("Scenario '%s' complete.", scenario)

    return results


# ══════════════════════════════════════════════════════════════════════════════
# Routes
# ══════════════════════════════════════════════════════════════════════════════

# Root route is defined once in the Static HTML routes section below.
# (Removed duplicate "/" route that was previously here.)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status":               "ok",
        "parameters_loaded":    _PARAMS_OK,
        "institutions_registered": list(_INST_PARAMETERS.keys()) or None,
        "mode": "multi-institution" if _API_KEY_REGISTRY else (
            "single-key" if _LEGACY_API_KEY else "open"
        ),
    })


@app.route("/simulate", methods=["POST"])
def simulate():
    if not _PARAMS_OK:
        return jsonify({"error": "parameters.json not loaded — check server startup logs"}), 500

    data = request.get_json(force=True, silent=True) or {}

    # Resolve parameters once for this request — passed through to _build_input
    # and _run_simulation so neither rebuilds the full parameter object graph.
    params = _get_parameters_for_request()
    errors = validate_simulate_request(data, age_of_start=params.age_of_start or 25)
    if errors:
        log.warning("Validation failed for /simulate (%d error(s)): %s", len(errors), errors)
        return jsonify({"errors": errors}), 400
    if not _has_full_country_model(data.get("country", "BE")):
        return jsonify({"errors": [_country_not_ready_error(data.get("country", "BE"))]}), 400

    try:
        input_obj, build_warnings = _build_input(data, params)
        result = _run_simulation(input_obj, parameters=params, build_warnings=build_warnings)
        return jsonify(result)
    except ValueError as exc:
        # Model-layer constraint violation — surface the message to the caller.
        log.warning("/simulate ValueError: %s", exc)
        return jsonify({"error": str(exc)}), 400
    except TypeError as exc:
        # Unexpected None or wrong type reached the model layer.
        log.error("/simulate TypeError:\n%s", traceback.format_exc())
        return jsonify({
            "error": "A field has an unexpected type. Please check your request body."
        }), 400
    except Exception as exc:
        # Catch-all: log full traceback server-side ONLY; return sanitised message.
        log.error("/simulate unhandled exception:\n%s", traceback.format_exc())
        return jsonify({
            "error": (
                f"Simulation failed: {type(exc).__name__}. "
                "Please check the server logs for details."
            )
        }), 500


# ══ ENHANCEMENT 08: Scenario analysis endpoint ───────────────────────────────


@app.route("/simulate/scenarios", methods=["POST"])
def simulate_scenarios():
    """
    POST /simulate/scenarios

    Run three simultaneous projections of the same client profile:
      • optimistic  — favourable income growth, lower discount rate, longer life
      • base        — identical to /simulate (current parameters)
      • pessimistic — lower income growth, higher costs, shorter life

    Request body: same JSON as /simulate.

    Response:
      optimistic  — full simulation result dict (same shape as /simulate)
      base        — full simulation result dict
      pessimistic — full simulation result dict

    All three runs are sequential (not parallel) to avoid state-sharing issues.
    Typical wall-clock time: 3× the time of a single /simulate call (< 60 s).
    """
    if not _PARAMS_OK:
        return jsonify({"error": "parameters.json not loaded — check server startup logs"}), 500

    data = request.get_json(force=True, silent=True) or {}

    # Resolve parameters once for this request — passed through to _build_input and _run_scenarios.
    params = _get_parameters_for_request()
    errors = validate_simulate_request(data, age_of_start=params.age_of_start or 25)
    if errors:
        log.warning("Validation failed for /simulate/scenarios (%d error(s)): %s", len(errors), errors)
        return jsonify({"errors": errors}), 400
    if not _has_full_country_model(data.get("country", "BE")):
        return jsonify({"errors": [_country_not_ready_error(data.get("country", "BE"))]}), 400

    try:
        input_obj, build_warnings = _build_input(data, params)
        result = _run_scenarios(input_obj, base_params=params, build_warnings=build_warnings)
        return jsonify(result)
    except ValueError as exc:
        log.warning("/simulate/scenarios ValueError: %s", exc)
        return jsonify({"error": str(exc)}), 400
    except TypeError as exc:
        log.error("/simulate/scenarios TypeError:\n%s", traceback.format_exc())
        return jsonify({
            "error": "A field has an unexpected type. Please check your request body."
        }), 400
    except Exception as exc:
        log.error("/simulate/scenarios unhandled exception:\n%s", traceback.format_exc())
        return jsonify({
            "error": (
                f"Scenario simulation failed: {type(exc).__name__}. "
                "Please check the server logs for details."
            )
        }), 500


# ══ ENHANCEMENT 02: Pricing endpoint ─────────────────────────────────────────────


@app.route("/price", methods=["POST"])
def price():
    """
    POST /price

    Find the highest mortgage interest rate satisfying the ROE target.

    Request body: same JSON as /simulate, plus optional:
      roe_target  (float, default 0.14)  — maximum acceptable ROE (e.g. 0.14 = 14%)

    Response:
      optimal_rate_per_year   — highest feasible rate as decimal (e.g. 0.0312)
      optimal_rate_display    — formatted string "3.1200 %"
      roe_at_optimal_rate     — actual ROE at the returned rate
      roe_target              — the target that was used
      iterations              — bisection iterations performed
      converged               — true if bisection converged within 0.01% precision
      simulation_after        — After scenario result at the optimal rate
    """
    if not _PARAMS_OK:
        return jsonify({"error": "parameters.json not loaded — check server startup logs"}), 500

    data = request.get_json(force=True, silent=True) or {}

    # Resolve parameters once for this request — passed through to _build_input and _run_pricing.
    params = _get_parameters_for_request()
    errors = validate_price_request(data, age_of_start=params.age_of_start or 25)
    if errors:
        log.warning("Validation failed for /price (%d error(s)): %s", len(errors), errors)
        return jsonify({"errors": errors}), 400
    if not _has_full_country_model(data.get("country", "BE")):
        return jsonify({"errors": [_country_not_ready_error(data.get("country", "BE"))]}), 400

    roe_target = float(data.get("roe_target", 0.14))

    try:
        input_obj, build_warnings = _build_input(data, params)
        result = _run_pricing(input_obj, roe_target, params=params)
        return jsonify(result)
    except ValueError as exc:
        log.warning("/price ValueError: %s", exc)
        return jsonify({"error": str(exc)}), 400
    except TypeError as exc:
        log.error("/price TypeError:\n%s", traceback.format_exc())
        return jsonify({
            "error": "A field has an unexpected type. Please check your request body."
        }), 400
    except Exception as exc:
        log.error("/price unhandled exception:\n%s", traceback.format_exc())
        return jsonify({
            "error": (
                f"Pricing failed: {type(exc).__name__}. "
                "Please check the server logs for details."
            )
        }), 500



# ══════════════════════════════════════════════════════════════════════════════
# Static file routes — serve everything from frontend/
#
#   /              → frontend/icm_frontend.html
#   /docs          → frontend/icm_docs.html
#   /css/<file>    → frontend/css/<file>      (icm.css, icm_docs.css)
#   /js/<file>     → frontend/js/<file>       (main.js, docs.js, …)
#   /static/<file> → frontend/static/<file>   (images, mp4, m4a)
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/", methods=["GET"])
def serve_frontend():
    """Serve the ICM simulator at the root URL, with a diagnostic fallback."""
    html_path = FRONTEND / "icm_frontend.html"
    if html_path.exists():
        return send_from_directory(str(FRONTEND), "icm_frontend.html")
    return (
        "<h2 style='font-family:monospace;padding:40px'>"
        "ICM server is running &#10003;<br><br>"
        "<span style='font-size:14px;color:#888'>"
        "Place <code>icm_frontend.html</code> in <code>frontend/</code> and refresh.<br><br>"
        "Checks: <a href='/health'>/health</a> &nbsp; <a href='/parameters'>/parameters</a>"
        "</span></h2>"
    )


@app.route("/docs")
def serve_docs():
    """Serve the ICM documentation page at /docs."""
    return send_from_directory(str(FRONTEND), "icm_docs.html")


@app.route("/css/<path:filename>")
def serve_css(filename):
    """Serve CSS files from frontend/css/."""
    return send_from_directory(str(FRONTEND / "css"), filename)


@app.route("/js/<path:filename>")
def serve_js(filename):
    """Serve JS modules from frontend/js/."""
    return send_from_directory(str(FRONTEND / "js"), filename)


@app.route("/static/<path:filename>")
def serve_static(filename):
    """
    Serve static assets (images, video, audio) from frontend/static/.

    Drop files here:
      frontend/static/nicolas.jpeg
      frontend/static/jan.jpeg
      frontend/static/Intertemporal_Capital_Model.mp4
      frontend/static/Pricing_mortgages_by_simulating_your_entire_life.m4a
    """
    return send_from_directory(str(FRONTEND / "static"), filename)


if __name__ == "__main__":
    debug_enabled = os.environ.get("ICM_DEBUG", "").strip().lower() in {"1", "true", "yes", "on"}
    log.info("Starting server on http://localhost:5000")
    log.info("Backend modules loaded from: %s", BACKEND)
    log.info("Frontend assets served from: %s", FRONTEND)
    log.info("Frontend:  http://localhost:5000")
    log.info("Docs:      http://localhost:5000/docs")
    log.info("Health:    http://localhost:5000/health")
    log.info("Debug mode: %s (set ICM_DEBUG=1 to enable)", "on" if debug_enabled else "off")
    app.run(host="0.0.0.0", port=5000, debug=debug_enabled)