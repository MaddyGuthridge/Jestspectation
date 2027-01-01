# Jestspectation

Pattern matching tools to test complex data structures.

The design is inspired by the `expect` system from JavaScript's Jest testing
framework.

```py
>>> import jestspectation as expect
>>> assert {
...     "a": 1,
...     "b": 2,
...     "c": 3.0,
... } == {
...     "a": 1,
...     "b": expect.Any(int),
...     "c": expect.FloatApprox(2.5, magnitude=0.5)
... }

```

## Documentation

Documentation can be found [on GitHub Pages](https://maddyguthridge.github.io/Jestspectation/).

## Installation

```sh
pip install jestspectation
```

## Usage with Pytest

Run `pytest -p jestspectation.pytest` to explain failed comparisons with
Jestspectation matchers. For example:

```txt
    def test_goodbye():
>       assert 1 == expect.Any(float)
E       assert 1 == Any(float)
E         Type mismatch
E         Expected any object of type float
E         Received 1 (int)
```

These advanced completions can also be used for most standard Python objects
by wrapping the expected values in an `Equals`. For example:

```txt
    def test_lists():
>       assert expect.Equals([1, 2, 3, 4]) == [1, 2, 3, 5, 6]
E       assert [1, 2, 3, 4] == [1, 2, 3, 5, 6]
E         !! [3] 4 == 5
E         ++ [4] 6
```

For nested values, the path points to the difference. For example,
`!! ['users'][0]['id'] 1 == 2` highlights the first user's ID.
`++` marks an extra item and `--` marks a missing one. Use `-v` for the full
comparison and separate expected and received values for scalar mismatches.

To automatically use Jestspectation's diff parsing, you can configure
Jestspectation.

```py
>>> import jestspectation
>>> jestspectation.configure().pytest_all_diffs = True

```
