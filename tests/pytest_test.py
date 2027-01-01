"""
Tests / Pytest test

Wow this is so meta
"""

from unittest.mock import Mock

import pytest

from jestspectation import (
    DictContainingItems,
    Equals,
    ListContaining,
    ListContainingOnly,
    configure,
)
from jestspectation.pytest import pytest_assertrepr_compare


def test_get_diff():
    assert pytest_assertrepr_compare(
        None,  # type: ignore
        "==",
        Equals(2),
        1,
    ) == [
        "2 == 1",
        "Value mismatch",
        "Expected 2",
        "Received 1",
    ]


def test_get_diff_reverse():
    assert pytest_assertrepr_compare(
        None,  # type: ignore
        "==",
        1,
        Equals(2),
    ) == [
        "1 == 2",
        "Value mismatch",
        "Expected 2",
        "Received 1",
    ]


def test_incompatible():
    """
    Test when we are given an operation that is unsupported by Jestspectation
    """
    assert (
        pytest_assertrepr_compare(
            None,  # type: ignore
            "<=",
            1,
            Equals(2),
        )
        is None
    )


def explain(left, right, verbosity=0):
    config = Mock(spec=pytest.Config)
    config.get_verbosity.return_value = verbosity
    result = pytest_assertrepr_compare(config, "==", left, right)
    assert result is not None
    return result


def test_scalar_verbosity():
    assert explain(1, Equals(2)) == ["1 == 2"]
    assert explain(1, Equals(2), 2) == Equals(2).get_diff(1, True)
    assert "Type mismatch" in explain(Equals(1), "1")


def test_nested_path():
    expected = Equals({"users": [{"name": "Ada", "id": 1}]})
    actual = {"users": [{"name": "Ada", "id": 2}]}
    assert explain(expected, actual)[1:] == ["!! ['users'][0]['id'] 1 == 2"]
    assert explain(actual, expected)[1:] == ["!! ['users'][0]['id'] 2 == 1"]
    assert "   Expected 1" in explain(actual, expected, 1)


@pytest.mark.parametrize(
    ("expected", "actual", "change"),
    [
        ([1, 2, 3], [1, 0, 2, 3], "++ [1] 0"),
        ([1, 0, 2, 3], [1, 2, 3], "-- [1] 0"),
        ([1, 1], [1], "-- [1] 1"),
        ([{"a": 1}], [None, {"a": 1}], "++ [0] None"),
        ({"a": 1}, {"a": 1, "b": 2}, "++ ['b'] 2"),
        ({"a": 1, "b": 2}, {"a": 1}, "-- ['b'] 2"),
    ],
)
def test_extra_and_missing(expected, actual, change):
    assert explain(Equals(expected), actual)[1:] == [change]
    assert explain(actual, Equals(expected))[1:] == [change]


def test_nested_matcher_in_unordered_list():
    expected = ListContaining(
        [DictContainingItems({"tux": ListContainingOnly(["foo"])})]
    )
    actual = ["extra but fine", {"tux": ["bad!"], "extra": 1}]
    details = "\n".join(explain(actual, expected)[1:])
    assert "[1]['tux']" in details
    assert "-- 'foo'" in details
    assert "!! 'bad!'" in details
    assert "extra" not in details


def test_ambiguous_candidates():
    expected = ListContaining([DictContainingItems({"id": 1})])
    details = explain([{"id": 2}, {"id": 3}], expected)[1:]
    assert details == ["-- DictContainingItems({'id': 1})"]


def test_all_diffs(monkeypatch):
    monkeypatch.setattr(configure(), "pytest_all_diffs", True)
    assert explain([2], [1]) == ["[2] == [1]", "!! [0] 2 == 1"]


def test_multiple_insertions_in_unhashable_list():
    expected = [{"id": i} for i in range(4)]
    actual = [expected[0], {}, *expected[1:3], None, expected[3]]
    assert explain(Equals(expected), actual)[1:] == [
        "++ [1] {}",
        "++ [4] None",
    ]
    assert explain(Equals(actual), expected)[1:] == [
        "-- [1] {}",
        "-- [4] None",
    ]


def test_extra_item_before_nested_matcher():
    expected = Equals([DictContainingItems({"id": 2}), {"id": 3}])
    actual = [None, {"id": 2, "extra": True}, {"id": 4}]
    assert explain(actual, expected)[1:] == [
        "++ [0] None",
        "!! [2]['id'] 4 == 3",
    ]


def test_nested_matcher_ignores_additional_keys():
    actual = {"users": [{"id": 2, "extra": True}]}
    expected = Equals({"users": [DictContainingItems({"id": 1})]})
    assert explain(actual, expected)[1:] == ["!! ['users'][0]['id'] 2 == 1"]


def test_all_diffs_with_matcher_on_left(monkeypatch):
    monkeypatch.setattr(configure(), "pytest_all_diffs", True)
    expected = [DictContainingItems({"id": 2})]
    actual = [{"id": 3, "extra": True}]
    assert explain(expected, actual)[1:] == ["!! [0]['id'] 2 == 3"]


def test_large_list():
    values = list(range(1_000))
    assert explain(Equals(values), [-1, *values])[1:] == ["++ [0] -1"]
    changed = [-1, *values[1:-1], -2]
    result = explain(Equals(values), changed)
    assert "..." in result[0]
    assert len(result[0]) < 100
    assert explain(Equals(values), changed, 2)[0] == f"{values} == {changed}"
    assert result[1:] == [
        "!! [0] 0 == -1",
        "!! [999] 999 == -2",
    ]


def test_unhandled_comparison(monkeypatch):
    monkeypatch.setattr(configure(), "pytest_all_diffs", False)
    assert pytest_assertrepr_compare(Mock(), "==", 1, 2) is None


def test_missing_matcher_keeps_its_contents():
    item = DictContainingItems({"tux": ListContainingOnly(["foo"])})
    expected = ListContaining(["present", "missing", item])
    details = explain(["present"], expected)[1:]
    assert details == [
        "-- 'missing'",
        "-- DictContainingItems({'tux': ListContainingOnly(['foo'])})",
    ]


def test_assertion_verbosity():
    config = Mock(spec=pytest.Config)
    config.get_verbosity.return_value = 1
    assert pytest_assertrepr_compare(config, "==", Equals(1), 2) == [
        "1 == 2",
        "Value mismatch",
        "Expected 1",
        "Received 2",
    ]
    config.get_verbosity.assert_called_once_with(
        pytest.Config.VERBOSITY_ASSERTIONS
    )
