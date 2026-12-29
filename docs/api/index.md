# Basic Matchers

## `Any`

::: jestspectation.Any.__init__

```py
>>> import jestspectation as expect
>>> "Ada" == expect.Any(str)
True

```

## `Anything`

::: jestspectation.Anything.__init__

```py
>>> None == expect.Anything()
True

```

## `FloatApprox`

::: jestspectation.FloatApprox.__init__

```py
>>> 105 == expect.FloatApprox(100, percent=5)
True
>>> 106 == expect.FloatApprox(100, percent=5)
False

```

## `Equals`

::: jestspectation.Equals.__init__

```py
>>> ["tea", "coffee"] == expect.Equals(["tea", "coffee"])
True

```

## `Is`

::: jestspectation.Is.__init__

```py
>>> drinks = ["tea", "coffee"]
>>> drinks == expect.Is(drinks)
True
>>> ["tea", "coffee"] == expect.Is(drinks)
False

```
