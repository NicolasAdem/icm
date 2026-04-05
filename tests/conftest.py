"""
conftest.py — pytest session bootstrap for ICM test suite.

Adds every directory that contains importable ICM modules to sys.path
*before* pytest begins collecting tests.  This means the try/import
guards in each test file succeed and the simulation tests run instead
of being skipped.

Paths added (all absolute, each inserted only once):
  <project_root>/icm/           → resolves  model.*  and  engines.*
  <project_root>/icm/backend/   → resolves  backend.simulators.*  and  backend.model.*
                                   (required because simulator_finances_of_person imports
                                    from backend.simulators.simulator_income etc.)
  <project_root>/icm/simulators/ → resolves  simulator,
                                              simulator_finances_of_person,
                                              simulator_life_of_person,
                                              simulator_income,
                                              simulator_cost_to_live,
                                              simulator_product
  <project_root>/icm/engines/   → resolves  tax_engine_be,
                                              input_validator
"""

import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

_TESTS_DIR   = Path(__file__).resolve().parent          # icm/tests/
_ICM_ROOT    = _TESTS_DIR.parent                        # icm/
_BACKEND     = _ICM_ROOT / "backend"                    # icm/backend/
_SIMULATORS  = _ICM_ROOT / "simulators"                 # icm/simulators/
_ENGINES     = _ICM_ROOT / "engines"                    # icm/engines/

for _p in (_ICM_ROOT, _BACKEND, _SIMULATORS, _ENGINES):
    if _p.is_dir() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))