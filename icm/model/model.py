"""
model.py
-------
Single-import convenience module.  Import everything from here rather than
from the individual model_*.py files.

Usage:
    from model import Input, Parameters, Output, OutputResults, BiSection, ...
"""

from .model_simple import (
    HelpLabel,
    HelpResultsLiability,
    PairXY,
    InputPersonalia,
    InputIncome,
    InputProduct,
    InputProject,
    InputExpectedResults,
)

from .model_parameters import (
    ParametersProfession,
    ParametersIncome,
    ParametersProduct,
    ParametersAge,
    ParametersProfile,
    Parameters,
)

from .model_io import (
    Input,
    OutputResults,
    Output,
)

from .model_bisection import BiSection

__all__ = [
    # Helpers
    "HelpLabel",
    "HelpResultsLiability",
    "PairXY",
    # Input sub-models
    "InputPersonalia",
    "InputIncome",
    "InputProduct",
    "InputProject",
    "InputExpectedResults",
    # Parameters
    "ParametersProfession",
    "ParametersIncome",
    "ParametersProduct",
    "ParametersAge",
    "ParametersProfile",
    "Parameters",
    # Top-level I/O
    "Input",
    "OutputResults",
    "Output",
    # Bisection
    "BiSection",
]