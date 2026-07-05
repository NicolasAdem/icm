"""
test_static_professions_fallback.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Guard suite for handover item B5 (resolved 2026-07-04).

Defect protected against (was SILENT): the frontend's STATIC_PROFESSIONS
fallback list (frontend/js/state.js) — used whenever the backend profession
catalog endpoint is unavailable — contained 8 labels (of 11) that resolved
to no profession curve in ANY country, and "LAWYER" additionally failed on
GB. A user picking one of those labels got flat income growth with no
signal in the UI. The fix maps the Belgian bank taxonomy to the synthesised
aggregate archetypes in ProfessionCurveEngine._ALIASES (concrete country
entries always win over aliases, so precision is preserved where a country
pack defines the label itself).

Sync mechanism: this test PARSES frontend/js/state.js at run time — both
the STATIC_PROFESSIONS array and the COUNTRIES_WITH_CURVES set — so any
future edit to the frontend list is automatically re-verified against the
engine. Frontend and engine cannot silently drift apart again.
"""

import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ICM = next(p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists())
_STATE_JS = _ICM / "frontend" / "js" / "state.js"

try:
    import engines.profession_curve_registry as _registry              # type: ignore
    from engines.profession_curve_engine import ProfessionCurveEngine  # type: ignore
    _STACK = True
except ImportError:
    _STACK = False


def _parse_js_string_array(source: str, const_name: str) -> list[str]:
    """Extract a `const NAME = [ 'a', 'b', ... ]` string array from JS."""
    m = re.search(
        re.escape(const_name) + r"\s*=\s*\[(.*?)\]", source, re.DOTALL
    )
    if not m:
        return []
    return re.findall(r"['\"]([^'\"]+)['\"]", m.group(1))


def _parse_js_string_set(source: str, const_name: str) -> list[str]:
    """Extract a `const NAME = new Set([ 'a', ... ])` from JS."""
    m = re.search(
        re.escape(const_name) + r"\s*=\s*new Set\(\[(.*?)\]\)", source, re.DOTALL
    )
    if not m:
        return []
    return re.findall(r"['\"]([^'\"]+)['\"]", m.group(1))


class TestFrontendFallbackParsing(unittest.TestCase):
    """The parser itself must keep working — if state.js is restructured,
    fail loudly rather than silently verifying an empty list."""

    @classmethod
    def setUpClass(cls):
        if not _STATE_JS.exists():
            raise unittest.SkipTest(f"state.js not found at {_STATE_JS}")
        cls.source = _STATE_JS.read_text(encoding="utf-8")
        cls.professions = _parse_js_string_array(cls.source, "STATIC_PROFESSIONS")
        cls.countries = _parse_js_string_set(cls.source, "COUNTRIES_WITH_CURVES")

    def test_static_professions_parsed(self):
        self.assertGreaterEqual(
            len(self.professions), 5,
            "Could not parse STATIC_PROFESSIONS from state.js — the guard "
            "would be verifying nothing. Update the parser in this test to "
            "match the new state.js structure.",
        )

    def test_countries_with_curves_parsed(self):
        self.assertGreaterEqual(
            len(self.countries), 5,
            "Could not parse COUNTRIES_WITH_CURVES from state.js — update "
            "the parser in this test.",
        )


@unittest.skipUnless(_STACK, "profession curve engine not importable")
class TestEveryFallbackEntryResolvesEverywhere(unittest.TestCase):
    """Invariant: every STATIC_PROFESSIONS label resolves to a profession
    curve (concrete, alias, or aggregate) in every country the frontend
    claims curve support for."""

    @classmethod
    def setUpClass(cls):
        if not _STATE_JS.exists():
            raise unittest.SkipTest(f"state.js not found at {_STATE_JS}")
        source = _STATE_JS.read_text(encoding="utf-8")
        cls.professions = _parse_js_string_array(source, "STATIC_PROFESSIONS")
        cls.countries = _parse_js_string_set(source, "COUNTRIES_WITH_CURVES")
        if not cls.professions or not cls.countries:
            raise unittest.SkipTest("state.js parse failed (covered by TestFrontendFallbackParsing)")
        cls.engines = {
            cc: ProfessionCurveEngine(_registry.get_curve_path(cc))
            for cc in cls.countries
        }

    def test_every_label_resolves_in_every_curve_country(self):
        unresolved = []
        for profession in self.professions:
            for cc, engine in self.engines.items():
                with self.subTest(profession=profession, country=cc):
                    ok = engine.has_profession(profession)
                    if not ok:
                        unresolved.append((profession, cc))
                    self.assertTrue(
                        ok,
                        f"Frontend fallback label '{profession}' does not "
                        f"resolve in country {cc}: users picking it get "
                        "silent flat income growth. Add an alias in "
                        "ProfessionCurveEngine._ALIASES or fix the country "
                        "pack.",
                    )

    def test_aggregates_exist_in_every_curve_country(self):
        """The alias strategy relies on the three synthesised aggregates
        being universal — verify that assumption per country."""
        for cc, engine in self.engines.items():
            for agg in ("employee private sector",
                        "employee public sector",
                        "independent"):
                with self.subTest(country=cc, aggregate=agg):
                    self.assertTrue(
                        engine.has_profession(agg),
                        f"Aggregate '{agg}' missing in {cc} — the country "
                        "pack has fewer than 3 constituents for its "
                        "employment type; alias fallbacks will break.",
                    )


if __name__ == "__main__":
    unittest.main()