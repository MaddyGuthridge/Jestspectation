# Logical matchers

Logical matchers can be used to logically combine other matchers.

## `Not`

::: jestspectation.logicals.Not.__init__

```py
>>> import jestspectation as expect
>>> 42 == expect.Not(expect.Any(str))
True

```

## `And`

::: jestspectation.logicals.And.__init__

```py
>>> nonempty_text = expect.And(expect.Any(str), expect.Not(""))
>>> "Paris" == nonempty_text
True

```

## `Or`

::: jestspectation.logicals.Or.__init__

```py
>>> "archived" == expect.Or("ready", "archived")
True

```

## `Xor`

::: jestspectation.logicals.Xor.__init__

```py
>>> mode = expect.Xor(expect.StringContaining("r"), expect.StringContaining("w"))
>>> "r" == mode
True
>>> "rw" == mode
False

```
