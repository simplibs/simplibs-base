# 📇 `InstanceBase` — The Root of Every Instance

**The class every generated instance class stands on: the markers and the small defaults the engine
relies on.**

When a declarative class is called, the engine generates an instance class (see
[`instance_builder`](metadata/README_BASE_INSTANCE_BUILDER.md)). The *base* of that class is chosen by the
layer, and it derives from `InstanceBase`. `InstanceBase` gives it what the engine needs to find again:
the link to its metadata, the list of reserved names, an empty hook for the mixins and a readable `repr`.
It does not hold a value and it has no `__init__`; the layer adds both.

```python
from simplibs.base import InstanceBase
```

---

## A note on what a layer adds

`InstanceBase` is deliberately incomplete. A layer derives from it and adds three things:

* an `__init__` that calls `self.init_mixins()`, because nothing else runs the initialization of the
  mixins;
* a `__metadata__` on the class it returns from `instance_base_class`, because `meta` reads it;
* its own state, if it has any (the `repr` shows a `_value` when the instance has one).

The generated class replaces `init_mixins` with the combined hook of its mixins whenever there is one;
without mixins the empty default stays, and calling it is harmless.

`init_mixins` belongs to the mixins: a layer does not override it in its instance base class, because the
generated class would not reach the override once mixins are present. The initialization of the layer
itself goes into its `__init__`, before or after the call of `self.init_mixins()`.

```python
from simplibs.base import InstanceBase

class WithValue(InstanceBase):
    __slots__ = ("_value",)

    def __init__(self):
        self._value = 5
        self.init_mixins()
```

## A note on the markers of the generated class

`InstanceBase` itself carries `__instantiable__ = True`. The other markers (`__is_constant__`,
`__is_mutable__`, `__mixins__`) are written by the engine into each **generated** class, not into the
base, so they are not found on `InstanceBase`.

---

## 🧭 Table of Contents

* [`InstanceBase`](#instancebase)
* [Quick reference — all 12 members](#quick-reference--all-12-members)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-instancebase--the-root-of-every-instance)

---

### `InstanceBase`

The root of every generated instance class.

**Class attributes:**
* `__slots__` (*tuple*): `("__weakref__",)`; the instances can be weakly referenced, and nothing else is
  held here.
* `__instantiable__` (*bool*): `True`; marks the class as a runtime class.
* `__reserved_names__` (*frozenset[str]*): The names a mixin may not define (`FORBIDDEN_NAMES`). A layer
  may widen the set in its own base class.

**Methods:**
* `init_mixins(self)`: Runs the initialization of the mixins. The default does nothing; a generated class
  with mixins replaces it with the combined hook.
* `__repr__(self)`: `<Money blueprint='Money' value=EMPTY id=0x...>`: the class name, the blueprint path, the
  value if the instance has a `_value` (otherwise `EMPTY`) and the identity.
* `__str__(self)`: The name of the declarative class.
* `__copy__()`, `__deepcopy__(memo)`: A new instance with its own inner instances; the mixins carry their
  state over with `_mixin_carry_state`.
* `__reduce__()`: Raises `BASE_INSTANCE_NOT_PICKLABLE_ERROR`, because the generated class cannot be imported.

A layer whose instances have a value implements `_copy_values`; without it a copy is the default copy of
Python.

A `__repr__`, `__str__`, `__copy__`, `__deepcopy__` or `__reduce__` written in the declarative class takes
precedence, provided the layer puts the declarative class behind `InstanceBase` in the MRO.

**Properties:**
* `meta`: The metadata of the declarative class the instance comes from.

**Example usage:**
```python
from simplibs.base import SimpleBase, SimpleBaseMetadata, InstanceBase, InstanceProfile

class WithValue(InstanceBase):
    __slots__ = ("_value",)

    def __init__(self):
        self._value = 5
        self.init_mixins()

class Process(SimpleBaseMetadata):
    __slots__ = ()

    def build_profile(self, as_atom, mutable):
        return InstanceProfile(as_atom, mutable)

    def instance_base_class(self, profile):
        return type("CoinBase", (WithValue,), {"__slots__": (), "__metadata__": self})

class Layer(SimpleBase):
    __slots__ = ()
    __metadata_process__ = Process
    __core_class__ = True

class Coin(Layer):
    pass

coin = Coin()

str(coin)                                           # -> 'Coin'
coin.meta is Coin.meta                              # -> True
repr(coin).startswith("<Coin blueprint='Coin' value=5 id=")      # -> True
coin.__instantiable__                               # -> True
"meta" in coin.__reserved_names__                   # -> True
```

<details>
<summary>🔍 Under the hood</summary>

```python
class InstanceBase:
    """Root of every generated instance class.

    Holds the markers and the default behaviour the engine relies on: access to the metadata, an empty
    `init_mixins` hook and a readable `repr`.
    """

    __slots__ = ("__weakref__",)

    __instantiable__ = True
    __reserved_names__ = FORBIDDEN_NAMES

    def init_mixins(self: "InstanceBaseProtocol") -> None:
        """Run the initialization of the mixins; the default does nothing.

        The instance classes that have mixins replace it with a combined hook (`build_init_chain`).
        """

    def _copy_values(self: "InstanceBaseProtocol", source, memo: dict | None) -> None:
        """Take over the values of `source`; an instance class with values replaces it."""

    def _carry_state(
        self: "InstanceBaseProtocol",
        source,
        *,
        full: bool,
        memo: dict | None,
    ) -> None:
        """Let every mixin take over its state from `source`; a parent's hook runs before its child's.

        Args:
            source: The instance the state comes from.
            full: `True` for a copy, `False` for an instance derived with a new value.
            memo: The memo of a deep copy, or `None`.
        """
        for klass in reversed(type(self).__mro__):
            hook = klass.__dict__.get("_mixin_carry_state")
            if hook is not None:
                hook(self, source, full=full, memo=memo)

    def _clone(self: "InstanceBaseProtocol", memo: dict | None):
        """Build a copy of the whole instance, with inner instances of its own.

        A layer whose instances have a value but which does not implement `_copy_values` gets the
        default copy of Python, so that no value is ever replaced by a default.
        """
        if type(self)._copy_values is InstanceBase._copy_values and hasattr(self, "_value"):
            return _copy_state(self, memo)
        clone = object.__new__(type(self))
        clone.__init__()
        if memo is not None:
            memo[id(self)] = clone
        clone._copy_values(self, memo)
        clone._carry_state(self, full=True, memo=memo)
        return clone

    def __copy__(self: "InstanceBaseProtocol"):
        """A copy that shares no inner instance with the original.

        A `__copy__` written in the declarative class takes precedence.
        """
        user_copy = _declared_method(self, "__copy__")
        if user_copy is not None:
            return user_copy(self)
        return self._clone(None)

    def __deepcopy__(self: "InstanceBaseProtocol", memo: dict):
        """A deep copy of the values and of the state of the mixins.

        A `__deepcopy__` written in the declarative class takes precedence.
        """
        user_deepcopy = _declared_method(self, "__deepcopy__")
        if user_deepcopy is not None:
            return user_deepcopy(self, memo)
        return self._clone(memo)

    def __reduce__(self: "InstanceBaseProtocol"):
        """Refuse to pickle: the instance class is generated and cannot be imported.

        A `__reduce__` written in the declarative class takes precedence.
        """
        user_reduce = _declared_method(self, "__reduce__")
        if user_reduce is not None:
            return user_reduce(self)
        raise_instance_not_picklable(self)

    @property
    def meta(self: "InstanceBaseProtocol") -> "SimpleMetadataLike":
        """The metadata of the declarative class this instance comes from."""
        return self.__class__.__metadata__

    def __repr__(self: "InstanceBaseProtocol") -> str:
        """Show the class name, the blueprint, the value (if any) and the identity.

        A `__repr__` written in the declarative class takes precedence.
        """

        user_repr = _declared_method(self, "__repr__")
        if user_repr is not None:
            return user_repr(self)

        # 1. The parts of the text
        class_name = self.meta.class_name
        blueprint = f"blueprint='{self.meta.blueprint_path}'"
        state = f"value={self._value!r}" if hasattr(self, "_value") else "value=EMPTY"
        hex_id = f"id={hex(id(self))}"

        # 2. Put them together
        return f"<{class_name} {blueprint} {state} {hex_id}>"

    def __str__(self: "InstanceBaseProtocol") -> str:
        """The name of the declarative class, or what its own `__str__` returns."""
        user_str = _declared_method(self, "__str__")
        if user_str is not None:
            return user_str(self)
        return self.meta.class_name
```

</details>

**Why `__slots__` holds only `__weakref__`.** The generated class builds its real slots from the
`_state_slots` of the mixins, and a layer adds its own. An instance with no `__dict__` is smaller and it
cannot grow an attribute nobody declared.

💡 `meta` is read from the **class** of the instance (`self.__class__.__metadata__`), so every instance of
a declarative class shares one metadata.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 12 members

| Member               | Kind            | Role                                                       |
|----------------------|-----------------|------------------------------------------------------------|
| `__slots__`          | Class attribute | Only `__weakref__`; no state of its own.                   |
| `__instantiable__`   | Class attribute | `True`; marks a runtime class.                             |
| `__reserved_names__` | Class attribute | The names a mixin may not define.                          |
| `init_mixins`        | Method          | The initialization of the mixins; empty by default.        |
| `__repr__`           | Method          | Class name, blueprint, value and identity.                 |
| `__str__`            | Method          | The name of the declarative class.                         |
| `__copy__`, `__deepcopy__` | Method    | A copy with its own inner instances and mixin state.       |
| `__reduce__`         | Method          | Refuses plain `pickle`.                                    |
| `_clone`, `_copy_values`, `_carry_state` | Method | The steps of a copy; a layer implements `_copy_values` when it has values. |
| `meta`               | Property        | The metadata of the declarative class.                     |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

It raises one error of its own, `BASE_INSTANCE_NOT_PICKLABLE_ERROR` (`SimpleRuntimeError`, also a
`TypeError`), when an instance is pickled; the errors of an instance's creation are raised by
[`create_instance`](metadata/README_BASE_INSTANCE_BUILDER.md#errors-of-this-package) before the instance
exists.

[⬅️ Back to main README](../README.md#-instancebase--the-root-of-every-instance)
