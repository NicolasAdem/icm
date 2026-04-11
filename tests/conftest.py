"""
conftest.py — pytest session bootstrap for ICM test suite.

Adds every directory that contains importable ICM modules to sys.path
*before* pytest begins collecting tests.  This means the try/import
guards in each test file succeed and the simulation tests run instead
of being skipped.

Paths added (all absolute, each inserted only once):

  <project_root>/               → resolves  icm.backend.engines.tax.*
                                   (required by all 11 tax engine test files,
                                    which use the fully-qualified
                                    icm.backend.engines.tax.tax_engine_xx form)
  <project_root>/icm/           → resolves  model.*  and  simulators.*
  <project_root>/icm/backend/   → resolves  backend.simulators.*,
                                             backend.model.*,
                                             data.currency_middleware
  <project_root>/icm/backend/simulators/ → resolves bare-name imports:
                                              simulator,
                                              simulator_finances_of_person,
                                              simulator_life_of_person,
                                              simulator_income,
                                              simulator_cost_to_live,
                                              simulator_product
  <project_root>/icm/backend/engines/   → resolves  input_validator
  <project_root>/icm/backend/engines/tax/ → resolves bare-name imports:
                                              tax_engine_be  (and peers)
                                              when imported without the
                                              icm.backend.engines.tax prefix
"""

import sys
from pathlib import Path

# FIX M34: python-dotenv is optional — guard the import so its absence doesn't
# prevent pytest from collecting any tests at all.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # No .env support; environment variables must be set externally.

_TESTS_DIR    = Path(__file__).resolve().parent          # icm/tests/
_ICM_ROOT     = _TESTS_DIR.parent                        # icm/
_PROJECT_ROOT = _ICM_ROOT.parent                         # project root (contains icm/)
_BACKEND      = _ICM_ROOT / "backend"                    # icm/backend/
_SIMULATORS   = _BACKEND  / "simulators"                 # icm/backend/simulators/
_ENGINES      = _BACKEND  / "engines"                    # icm/backend/engines/
_TAX          = _ENGINES  / "tax"                        # icm/backend/engines/tax/

for _p in (_PROJECT_ROOT, _ICM_ROOT, _BACKEND, _SIMULATORS, _ENGINES, _TAX):
    if _p.is_dir() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))