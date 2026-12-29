# String matchers

## `StringContaining`

::: jestspectation.StringContaining.__init__

```py
>>> import jestspectation as expect
>>> "File saved: draft.txt" == expect.StringContaining("saved")
True

```

## `LinesLike`

::: jestspectation.LinesLike.__init__

```py
>>> "READY\n\nDONE\n" == expect.LinesLike(["ready", "done"])
True

```

## `TextLike`

::: jestspectation.TextLike.__init__

```py
>>> " DONE! " == expect.TextLike("done", strip=True, ignored_sequences=["!"])
True

```

## `StringMatchingRegex`

::: jestspectation.StringMatchingRegex.__init__

```py
>>> "ID: 42 (ready)" == expect.StringMatchingRegex(r"ID: \d+")
True
>>> "Item ID: 42" == expect.StringMatchingRegex(r"ID: \d+")
False

```
