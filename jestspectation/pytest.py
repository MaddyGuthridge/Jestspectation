"""
Jestspectation / Pytest

Hooks for Pytest
"""


import pytest

from .__config import configure
from .__equals import Equals
from .__jestspectation_base import JestspectationBase
from .__pytest_diff import explain


def pytest_assertrepr_compare(
    config: pytest.Config,
    op: str,
    left: object,
    right: object,
) -> list[str] | None:
    """
    Override assert expressions
    """
    if op != "==":
        return None

    if isinstance(right, JestspectationBase):
        matcher, other, other_is_lhs = right, left, True
    elif isinstance(left, JestspectationBase):
        matcher, other, other_is_lhs = left, right, False
    elif configure().pytest_all_diffs:
        matcher, other, other_is_lhs = Equals(right), left, True
    else:
        return None

    if not hasattr(config, "get_verbosity"):
        return matcher.get_diff(other, other_is_lhs)
    verbosity = config.get_verbosity(pytest.Config.VERBOSITY_ASSERTIONS)
    return explain(matcher, other, other_is_lhs, verbosity > 0)
