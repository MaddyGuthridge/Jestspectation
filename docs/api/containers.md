# Container matchers

## `DictContainingKeys`

::: jestspectation.DictContainingKeys.__init__

```py
>>> import jestspectation as expect
>>> {"name": "Ada", "active": True} == expect.DictContainingKeys({"name"})
True

```

## `DictContainingValues`

::: jestspectation.DictContainingValues.__init__

```py
>>> {"name": "Ada", "city": "Paris"} == expect.DictContainingValues(["Paris"])
True

```

## `DictContainingItems`

::: jestspectation.DictContainingItems.__init__

```py
>>> {"id": 123, "active": True} == expect.DictContainingItems({"id": 123})
True

```

## `ListContaining`

::: jestspectation.ListContaining.__init__

```py
>>> ["blue", "red", "green"] == expect.ListContaining(["green", "blue"])
True

```

## `ListContainingOnly`

::: jestspectation.ListContainingOnly.__init__

```py
>>> [1, 2, 1] == expect.ListContainingOnly([2, 1, 1])
True
>>> [1, 2, 1] == expect.ListContainingOnly([2, 1])
False

```

## `ListOfLength`

::: jestspectation.ListOfLength.__init__

```py
>>> ["red", "green", "blue"] == expect.ListOfLength(3)
True

```

## `SetContaining`

::: jestspectation.SetContaining.__init__

```py
>>> {"read", "write"} == expect.SetContaining({"read"})
True

```

## `ObjectContainingProperties`

::: jestspectation.ObjectContainingProperties.__init__

```py
>>> from types import SimpleNamespace
>>> SimpleNamespace(x=3, y=4) == expect.ObjectContainingProperties({"x"})
True

```

## `ObjectContainingItems`

::: jestspectation.ObjectContainingItems.__init__

```py
>>> SimpleNamespace(x=3, y=4) == expect.ObjectContainingItems({"x": 3})
True

```
