"""
AgeOfRetirement precedence invariant (ε1 freeze verification, 2026-07-20).

Background: config/parameters.json carries a universal-scaffold default of
65, while config/countries/be.json pins the Belgian statutory 66 (since
1 Jan 2025). Both production load paths (app.py request merge and
backtest_runner.load_parameters) resolve default → country, so 66 wins for
BE. The one failure mode is running backtest_runner with a params file that
has no countries/ directory next to it: the loader silently fell back to
the scaffold (65, single-profession list). These tests lock the resolution
on every path and require the fallback to be LOUD.

See docs/DRAWDOWN_VERIFICATION_2026-07-20.md (F1) and
config/FREEZE_MANIFEST.md.
"""
import json
import logging
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BACKTEST_DIR = ROOT / "backend" / "data" / "back-test"
if str(BACKTEST_DIR) not in sys.path:
    sys.path.insert(0, str(BACKTEST_DIR))

from backtest_runner import load_parameters  # noqa: E402


def _load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _strip(raw: dict) -> dict:
    return {k: v for k, v in raw.items()
            if not k.startswith("_") and k != "README"}


def test_app_style_merge_resolves_be_to_66():
    """The app.py request merge (default → country) must yield 66 for BE."""
    default_raw = _load_json(ROOT / "config" / "parameters.json")
    be_raw = _strip(_load_json(ROOT / "config" / "countries" / "be.json"))
    merged = {**default_raw, **be_raw}
    assert merged["AgeOfRetirement"] == 66, (
        "BE effective AgeOfRetirement must be 66 (statutory since 2025); "
        "got the scaffold value — country override is not being applied."
    )


def test_backtest_runner_resolves_be_to_66():
    """backtest_runner.load_parameters on the shipped config must yield 66
    and the full Belgian profession list (not the 1-entry scaffold)."""
    params = load_parameters(ROOT / "config" / "parameters.json", "BE")
    assert params.age_of_retirement == 66
    assert len(params.profession_list) >= 8, (
        "Belgian ProfessionList missing — country merge did not happen."
    )


def test_every_country_file_pins_age_of_retirement():
    """The scaffold default (65) must never leak: every shipped country
    file has to pin its own statutory AgeOfRetirement explicitly."""
    countries_dir = ROOT / "config" / "countries"
    missing = [f.stem for f in sorted(countries_dir.glob("*.json"))
               if "AgeOfRetirement" not in _load_json(f)]
    assert not missing, (
        f"Country files without an explicit AgeOfRetirement (scaffold 65 "
        f"would leak): {missing}"
    )


def test_runner_warns_loudly_when_country_file_missing(tmp_path, caplog):
    """A params file with no countries/ next to it must produce a WARNING
    naming the country — a silent scaffold fallback is how an invalid
    back-test run happens."""
    shutil.copy(ROOT / "config" / "parameters.json", tmp_path / "parameters.json")
    with caplog.at_level(logging.WARNING):
        params = load_parameters(tmp_path / "parameters.json", "BE")
    # Behavior unchanged: fallback still happens (scaffold values) …
    assert params.age_of_retirement == 65
    # … but it must be loud and self-explanatory.
    warnings = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert any("NO COUNTRY FILE" in r.getMessage() and "BE" in r.getMessage()
               for r in warnings), (
        "Missing-country fallback must emit a WARNING that names the "
        "country and states the run is not valid back-test evidence."
    )


def test_make_pilot_params_places_countries_next_to_output(tmp_path):
    """make_pilot_params.build must make countries/ resolvable next to the
    derived file, so the runner's relative resolution merges be.json (66)."""
    mpp = pytest.importorskip("make_pilot_params")
    out = tmp_path / "pilot" / "parameters.json"
    mpp.build(out, {})
    assert (tmp_path / "pilot" / "countries" / "be.json").exists() or (
        (tmp_path / "pilot" / "countries").is_symlink()
    ), "countries/ not resolvable next to derived pilot config"
    params = load_parameters(out, "BE")
    assert params.age_of_retirement == 66
