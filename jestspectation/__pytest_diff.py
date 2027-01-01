"""Explain failing comparisons by following the mismatched values."""

import reprlib
from collections.abc import Iterator
from itertools import zip_longest

from .__containers import DictContainingItems, ListContaining
from .__equals import Equals
from .__jestspectation_base import JestspectationBase
from .__util import indent_lines, sub_diff_delegate


def _list_edits(
    expected: list, actual: list
) -> Iterator[tuple[int | None, int | None]]:
    """Pair indices in changed regions, using None for a missing side."""
    start = 0
    m, n = len(expected), len(actual)
    while start < min(m, n) and expected[start] == actual[start]:
        start += 1
    while m > start and n > start and expected[m - 1] == actual[n - 1]:
        m -= 1
        n -= 1

    # Match by equality, not hashes or repr. Keep large unrelated lists
    # linear rather than building an unbounded edit-distance matrix.
    rows, cols = m - start, n - start
    if not rows or not cols or (rows + 1) * (cols + 1) > 65_536:
        yield from zip_longest(range(start, m), range(start, n))
        return

    cost = [[0] * (cols + 1) for _ in range(rows + 1)]
    cost[rows] = list(range(cols, -1, -1))
    for i in reversed(range(rows)):
        cost[i][cols] = rows - i
        for j in reversed(range(cols)):
            if expected[start + i] == actual[start + j]:
                cost[i][j] = cost[i + 1][j + 1]
            else:
                cost[i][j] = 1 + min(
                    cost[i + 1][j + 1], cost[i + 1][j], cost[i][j + 1]
                )

    i = j = 0
    while i < rows or j < cols:
        # Prefer a replacement over an equally good delete/insert.
        if i < rows and j < cols and expected[start + i] == actual[start + j]:
            i += 1
            j += 1
        elif i < rows and j < cols and cost[i][j] == 1 + cost[i + 1][j + 1]:
            yield start + i, start + j
            i += 1
            j += 1
        elif i < rows and cost[i][j] == 1 + cost[i + 1][j]:
            yield start + i, None
            i += 1
        else:
            yield None, start + j
            j += 1


def explain(
    expected: object,
    actual: object,
    other_is_lhs: bool,
    verbose: bool,
    path: str = "",
) -> list[str]:
    """Show one comparison, then just the paths that explain the mismatch."""
    if isinstance(actual, JestspectationBase) and not isinstance(
        expected, JestspectationBase
    ):
        expected, actual = actual, expected
        other_is_lhs = not other_is_lhs
    if type(expected) is Equals:
        expected = expected._value
    if path and expected == actual:
        return []

    def child(key: object, wanted: object, got: object) -> list[str]:
        return explain(wanted, got, other_is_lhs, verbose, f"{path}[{key!r}]")

    lines: list[str] = []
    if type(expected) is list and isinstance(actual, list):
        for i, j in _list_edits(expected, actual):
            if i is None:
                assert j is not None
                lines.append(f"++ {path}[{j}] {actual[j]!r}")
            elif j is None:
                lines.append(f"-- {path}[{i}] {expected[i]!r}")
            else:
                lines.extend(child(j, expected[i], actual[j]))
    elif (
        type(expected) is dict or type(expected) is DictContainingItems
    ) and isinstance(actual, dict):
        items = (
            dict(expected._get_items())
            if isinstance(expected, DictContainingItems)
            else expected
        )
        for key, value in items.items():
            if key in actual:
                lines.extend(child(key, value, actual[key]))
            else:
                lines.append(f"-- {path}[{key!r}] {value!r}")
        if isinstance(expected, dict):
            for key, value in actual.items():
                if key not in items:
                    lines.append(f"++ {path}[{key!r}] {value!r}")
    elif type(expected) is ListContaining and isinstance(actual, list):
        for item in expected._get_items():
            if item in actual:
                continue
            # Only point into an unordered list when the keys identify a
            # single candidate. Other items need not match this expectation.
            if type(item) is DictContainingItems:
                properties = dict(item._get_items())
                candidates = [
                    i
                    for i, obj in enumerate(actual)
                    if isinstance(obj, dict)
                    and properties.keys() <= obj.keys()
                ]
                if len(candidates) == 1:
                    i = candidates[0]
                    lines.extend(child(i, item, actual[i]))
                    continue
                description = f"DictContainingItems({properties!r})"
            else:
                description = repr(item)
            prefix = f"{path} " if path else ""
            lines.append(f"-- {prefix}{description}")
    else:
        diff = sub_diff_delegate(expected, actual, other_is_lhs, indent=False)
        if not diff:
            return []
        if (
            not verbose
            and type(expected) is type(actual)
            and type(expected) in (str, int, float, bool, bytes, complex)
        ):
            diff = diff[:1]
        if path:
            return [f"!! {path} {diff[0]}", *indent_lines(diff[1:], 3)]
        return diff

    if path:
        return lines
    lhs, rhs = (actual, expected) if other_is_lhs else (expected, actual)
    render = repr if verbose else reprlib.repr
    return [f"{render(lhs)} == {render(rhs)}", *lines]
