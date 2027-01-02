"""
Matches strings that match a regular expression
"""

import re

from ..__jestspectation_base import JestspectationBase
from ..__util import safe_diff_wrapper


class StringMatchingRegex(JestspectationBase):
    r"""
    Matches strings that match with the given regular expression.

    Examples:

    ```pycon
    >>> from jestspectation import StringMatchingRegex
    >>> "ID: 42 (ready)" == StringMatchingRegex(r"ID: \d+")
    True
    >>> "Item ID: 42" == StringMatchingRegex(r"ID: \d+")
    False

    ```
    """

    def __init__(self, regex: str) -> None:
        """
        Matches strings that match with the given regular expression.

        Args:
            regex (str): regular expression to match against
        """
        self.__raw_regex = regex
        self.__regex = re.compile(regex)

    def __repr__(self) -> str:
        return f"StringMatchingRegex({repr(self.__raw_regex)})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, str):
            return False
        return re.match(self.__regex, other) is not None

    @safe_diff_wrapper
    def get_diff(self, other: object, other_is_lhs: bool) -> list[str]:
        if not isinstance(other, str):
            return [
                "Type mismatch",
                f"Expected object of type str ({repr(self)})",
                f"Received object of type {type(other).__name__} ({other})",
            ]
        else:
            return [
                "Regex failed to match",
                f"Expected {repr(self)}",
                f"Received {repr(other)}",
            ]
