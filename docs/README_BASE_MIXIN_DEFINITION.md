# 🧰 `SimpleMixin` — Writing a Mixin

**The base every mixin derives from, and the eleven rules that are checked the moment a mixin class is
written.**

A mixin is a small class that adds one capability to the instances of a declarative class. It keeps no
state of its own: it *declares* the state it needs, and the generated instance class creates the real
slots. `SimpleMixin` defines the declaration points the engine reads, and checks every subclass when it
is written, so a broken mixin fails on its own line and not when the first instance is built.

```python
from simplibs.base import SimpleMixin
```

```python
from simplibs.base import SimpleMixin

class Counted(SimpleMixin):
    __slots__ = ()
    _state_slots = ("_count",)

    def init_mixins(self):
        self._count = 0
```

---

## A note on state

A mixin holds nothing in `__slots__`: it must declare its own **empty** `__slots__ = ()`, otherwise its
instances would get a `__dict__`. The state it needs is named in `_state_slots`, and the engine joins the
`_state_slots` of all mixins of an instance into the `__slots__` of the generated class.

## A note on the restriction flags

Five flags say where a mixin may be used. They are plain `bool` class attributes, `False` by default, and
the engine checks them against the instance when it is created.

| Flag                     | The mixin works only …                  | Error when it is used elsewhere                |
|--------------------------|-----------------------------------------|------------------------------------------------|
| `_constant_only`         | on atomic (constant) instances          | `BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR` |
| `_composite_only`        | on composite instances                  | `BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR` |
| `_mutable_only`          | on mutable instances                    | `BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR`  |
| `_immutable_only`        | on immutable instances                  | `BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR`  |
| `_requires_unique_names` | where the node names of the class are unique | `BASE_MIXINS_UNIQUE_NAMES_REQUIRED_ERROR` |

`_allowed_types` is the sixth declaration of this kind: the value types the mixin works with, as a type,
a tuple of types or a union; `UNSET` (the default) means any. It is checked against the **default
value** of the instance, so an instance whose class has no default (`UNSET`) is refused by a mixin that
sets `_allowed_types`.

## A note on `init_mixins`

`init_mixins(self)` initializes the state of the mixin. The engine collects the hooks of all mixins into
one method and runs each hook **once, parents first**, so a hook must not call `super()`; that would run
the parent's hook twice, and the definition check refuses it. The engine reads the hook from the body of
each mixin class, so the default of `SimpleMixin` (which does nothing) is never called; it only shows the
signature. The hook runs only if the instance base
class of the layer calls `init_mixins()` from its `__init__` (see
[A note on what a layer provides](README_BASE_SIMPLE_BASE.md#a-note-on-what-a-layer-provides)).

## A note on copying the state (`_mixin_carry_state`)

A copy (`copy.copy`, `copy.deepcopy`) and an instance derived with new values are built like any new
instance, so `init_mixins` gives them a fresh state. A mixin whose state has to travel adds the optional hook
`_mixin_carry_state(self, source, *, full, memo)`: `full` is `True` for a copy and `False` for a derived
instance, `memo` is that of a deep copy or `None`. The engine runs the hooks **parents first**, so a hook
must not call `super()`. State that is bound to one instance (a cache, a helper that holds the instance)
should have no hook.

## A note on `contribute`

`contribute(blueprint, profile)` is a **static method** that returns a dict of attributes to add to the
instance class. `blueprint` is the declarative class that was called and `profile` is the
[`InstanceProfile`](metadata/README_BASE_INSTANCE_BUILDER.md) of the instance, so the mixin may adapt what
it adds. A contributed name may not be one that another mixin, a `contribute` before it, or the base
class chain already holds.

## A note on reserved names

Nine names belong to the engine, and a mixin may define them neither as an attribute nor as a state slot:

| Name              | Why it is reserved                                                      |
|-------------------|-------------------------------------------------------------------------|
| `__init__`        | The mixins are initialized through `init_mixins`, not through `__init__`. |
| `__metadata__`    | The link from the generated class to its metadata.                      |
| `meta`            | The property that reads that link.                                      |
| `__is_constant__` | A marker the engine writes into every generated class.                  |
| `__is_mutable__`  | A marker the engine writes into every generated class.                  |
| `__mixins__`      | The mixins of the generated class, written by the engine.               |
| `_clone`, `_copy_values`, `_carry_state` | The methods of copying; a mixin that replaced one would break every copy |

The layer's instance base class may reserve more (through `__reserved_names__`); those are checked when an
instance is created, not when the mixin is written.

## A note on what is checked

Only the **own body** of a mixin is checked, never what it inherits. A rule broken by a parent is reported
when the parent is written, and each mixin answers for what it writes itself.

---

## 🧭 Table of Contents

* [`SimpleMixin`](#simplemixin)
* [`verify_mixin_definition`](#verify_mixin_definition)
* [Quick reference — all 2 items](#quick-reference--all-2-items)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-simplemixin--writing-a-mixin)

---

### `SimpleMixin`

The base class of every mixin; defines the declaration points and checks each subclass when it is written.

**Class attributes (declaration points):**
* `__slots__` (*tuple*): `()`.
* `_state_slots` (*tuple[str, ...]*): Names of the instance slots the mixin needs; `()` by default.
* `_constant_only`, `_composite_only`, `_mutable_only`, `_immutable_only`, `_requires_unique_names`
  (*bool*): The restriction flags; `False` by default.
* `_allowed_types` (*type | tuple[type, ...] | UNSET*): The value types the mixin works with; `UNSET` for
  any.

**Methods:**
* `init_mixins(self)`: Initializes the state of the mixin. The default does nothing, and the engine never
  calls it: the hook is taken from the body of each mixin class.
* `contribute(blueprint, profile)` (*staticmethod*): Returns a dict of attributes for the instance class.
  The default returns `{}`, and the engine never calls it: `contribute` is taken from the body of each
  mixin class.

**Raises:** `SimpleDefinitionError`, when a subclass breaks a rule of the definition (see
[Errors](#errors-of-this-package)).

**Example usage:**
```python
from simplibs.base import SimpleMixin

class Labeled(SimpleMixin):
    __slots__ = ()
    _constant_only = True

    @staticmethod
    def contribute(blueprint, profile):
        return {"kind": f"{blueprint.__name__}-{'atom' if profile.is_atom else 'composite'}"}

from simplibs.base import InstanceProfile

Labeled._constant_only                                               # -> True
Labeled.contribute(object, InstanceProfile(True, False))             # -> {'kind': 'object-atom'}
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleMixin:
    """Base class of every mixin.

    A mixin holds no state of its own. It declares the state it needs in `_state_slots`, may restrict
    where it can be used with flags, and may contribute attributes and an initialization hook.
    """

    __slots__ = ()

    _state_slots: tuple = ()

    _constant_only: bool = False
    _composite_only: bool = False
    _mutable_only: bool = False
    _immutable_only: bool = False
    _requires_unique_names: bool = False
    _allowed_types = UNSET

    def __init_subclass__(cls, **kwargs) -> None:
        """Check the definition of every mixin class when it is written."""

        # 1. Let the parents of the class run their own hooks
        super().__init_subclass__(**kwargs)

        # 2. A runtime class (an instance class) is not a mixin definition
        if cls.__dict__.get("__instantiable__", False):
            return

        # 3. Check the rules of a mixin definition
        verify_mixin_definition(cls, SimpleMixin)

    def init_mixins(self) -> None:
        """Initialize the state of the mixin; the default does nothing."""

    @staticmethod
    def contribute(
        blueprint,
        profile,
    ) -> dict:
        """Return the attributes the mixin adds to the instance class; the default adds none."""
        return {}
```

</details>

💡 The check is skipped for the classes the engine generates itself. They carry `__instantiable__` in
their own namespace, and they are not mixin definitions.

[▲ Back to top](#-table-of-contents)

---

### `verify_mixin_definition`

The eleven rules of a mixin definition, called from `SimpleMixin.__init_subclass__`.

**Parameters:**
* `cls` (*type*): The mixin class that was just created.
* `root` (*type*): The class every base of the mixin must derive from (`SimpleMixin`).

**Raises:** `SimpleDefinitionError`, one error per rule.

**The rules, in the order they are checked:**

| # | The rule                                                                         | Error                                                    |
|---|----------------------------------------------------------------------------------|----------------------------------------------------------|
| 1 | The mixin declares its own empty `__slots__`.                                    | `BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR`          |
| 2 | Every base is a mixin as well.                                                   | `BASE_MIXIN_DEFINITION_FOREIGN_BASE_ERROR`               |
| 3 | `_state_slots` is a tuple of unique identifiers…                                 | `BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR`        |
| 3 | …and none of them is a reserved name.                                            | `BASE_MIXIN_DEFINITION_FORBIDDEN_SLOT_NAMES_ERROR`       |
| 4 | No reserved name among the attributes.                                           | `BASE_MIXIN_DEFINITION_FORBIDDEN_ATTRIBUTES_ERROR`       |
| 5 | Every restriction flag that is defined is a `bool`.                              | `BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR`              |
| 6 | `_allowed_types` is `UNSET`, a type, a non-empty tuple of types or a union.      | `BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR`      |
| 7 | `init_mixins` does not call `super()`.                                           | `BASE_MIXIN_DEFINITION_SUPER_IN_INIT_MIXINS_ERROR`       |
| 8 | `contribute` is a `staticmethod`.                                                | `BASE_MIXIN_DEFINITION_CONTRIBUTE_INVALID_ERROR`         |
| 9 | `init_mixins` is a plain function.                                               | `BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR`        |
| 10 | `_mixin_carry_state`, if defined, is a plain function…                          | `BASE_MIXIN_DEFINITION_CARRY_STATE_INVALID_ERROR`        |
| 10 | …that does not call `super()`.                                                   | `BASE_MIXIN_DEFINITION_CARRY_STATE_SUPER_CALL_ERROR`     |
| 11 | No pair of flags excludes the other (`_constant_only` / `_composite_only`, `_mutable_only` / `_immutable_only`). | `BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR` |

**Example usage:**
```python
from simplibs.base import SimpleMixin

class Loose(SimpleMixin):          # rule 1: no `__slots__ = ()`
    pass                           # raises BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
def verify_mixin_definition(
    cls,
    root,
) -> None:
    """Check that a new mixin class follows the definition rules.

    Args:
        cls: The mixin class that was just created.
        root: The class every base of the mixin must derive from (`SimpleMixin`).
    """

    # 1. The mixin declares its own empty `__slots__`
    if cls.__dict__.get("__slots__", None) != ():
        raise_mixin_slots_is_not_defined(cls)

    # 2. Every base is a mixin as well
    if any(not issubclass(base, root) for base in cls.__bases__):
        raise_mixin_has_foreign_base(cls, root)

    # 3. `_state_slots` is a tuple of unique identifiers, none of them reserved
    if "_state_slots" in cls.__dict__:
        state_slots = cls.__dict__["_state_slots"]

        # 3.1 The structure of the tuple
        if (
            not isinstance(state_slots, tuple)
            or not all(isinstance(slot, str) and slot.isidentifier() for slot in state_slots)
            or len(set(state_slots)) != len(state_slots)
        ):
            raise_mixin_slots_contain_invalid_type(cls)

        # 3.2 No reserved name among the slots
        if FORBIDDEN_NAMES.intersection(state_slots):
            raise_mixin_slots_contains_forbidden_slot_names(cls, set(state_slots))

    # 4. No reserved name among the attributes
    if FORBIDDEN_NAMES.intersection(cls.__dict__):
        raise_mixin_dict_contains_forbidden_attributes(cls)

    # 5. Every restriction flag, when defined, is a bool
    for flag in RESTRICTION_FLAGS:
        if flag in cls.__dict__ and not isinstance(cls.__dict__[flag], bool):
            raise_mixin_flag_is_not_bool(cls)

    # 6. `_allowed_types` is `UNSET`, a type, a non-empty tuple of types or a union
    if "_allowed_types" in cls.__dict__:
        allowed = cls.__dict__["_allowed_types"]
        if not (
            allowed is UNSET
            or isinstance(allowed, (type, UnionType))
            or (
                isinstance(allowed, tuple)
                and len(allowed) > 0
                and all(isinstance(item, type) for item in allowed)
            )
            or getattr(allowed, "__origin__", None) is Union
        ):
            raise_mixin_allowed_types_invalid(cls)

    # 7. `init_mixins` does not call `super()`
    if "init_mixins" in cls.__dict__:
        func = cls.__dict__["init_mixins"]
        called_names = getattr(getattr(func, "__code__", None), "co_names", ())
        if "super" in called_names:
            raise_mixin_init_mixins_contains_super_call(cls)

    # 8. `contribute` is a staticmethod
    if "contribute" in cls.__dict__ and not isinstance(cls.__dict__["contribute"], staticmethod):
        raise_mixin_contribute_invalid(cls)

    # 9. `init_mixins` is a plain function
    if "init_mixins" in cls.__dict__ and not isinstance(cls.__dict__["init_mixins"], FunctionType):
        raise_mixin_init_mixins_invalid(cls)

    # 10. No pair of restriction flags excludes the other
    for first, second in CONTRADICTING_FLAGS:
        if (
            (first in cls.__dict__ or second in cls.__dict__)
            and getattr(cls, first, False) is True
            and getattr(cls, second, False) is True
        ):
            raise_mixin_flags_contradict(cls, first, second)
```

</details>

**Why `root` is passed in.** The function cannot import `SimpleMixin`, because `SimpleMixin` imports the
function; the caller hands the class in.

💡 The `super()` rule looks for the name `super` in the code of the hook. It does not see a hook that is
not a plain function; rule 9 makes sure the hook is one. Rule 10 reads the flags with `getattr`, so a flag
inherited from a parent counts, but only when the mixin writes one of the two flags itself.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 2 items

| Item                      | Role                                                       | Raises                  |
|---------------------------|------------------------------------------------------------|-------------------------|
| `SimpleMixin`             | The base of mixins; the declaration points.                | `SimpleDefinitionError` |
| `verify_mixin_definition` | The eleven rules of a mixin definition.                       | `SimpleDefinitionError` |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

All eleven are `SimpleDefinitionError` and wrap `TypeError`; they are raised by `verify_mixin_definition`.

| Error name                                           | Class                   | Wraps       | Raised by                 | When                                                        |
|------------------------------------------------------|-------------------------|-------------|---------------------------|-------------------------------------------------------------|
| `BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR`      | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | The mixin has no `__slots__ = ()` in its own body.          |
| `BASE_MIXIN_DEFINITION_FOREIGN_BASE_ERROR`           | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | A base of the mixin does not derive from `SimpleMixin`.     |
| `BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR`    | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | `_state_slots` is not a tuple of unique identifiers.        |
| `BASE_MIXIN_DEFINITION_FORBIDDEN_SLOT_NAMES_ERROR`   | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | `_state_slots` holds a reserved name.                       |
| `BASE_MIXIN_DEFINITION_FORBIDDEN_ATTRIBUTES_ERROR`   | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | The mixin defines a reserved name as an attribute.          |
| `BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR`          | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | A restriction flag is not a `bool`.                         |
| `BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR`  | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | `_allowed_types` is not `UNSET`, a type, a non-empty tuple or a union. |
| `BASE_MIXIN_DEFINITION_SUPER_IN_INIT_MIXINS_ERROR`   | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | `init_mixins` calls `super()`.                              |
| `BASE_MIXIN_DEFINITION_CONTRIBUTE_INVALID_ERROR`     | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | `contribute` is not a `staticmethod`.                       |
| `BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR`    | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | `init_mixins` is not a plain function.                      |
| `BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR`       | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | Two flags that exclude each other are both `True`.          |
| `BASE_MIXIN_DEFINITION_CARRY_STATE_INVALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | `_mixin_carry_state` is not a plain function. |
| `BASE_MIXIN_DEFINITION_CARRY_STATE_SUPER_CALL_ERROR` | `SimpleDefinitionError` | `TypeError` | `verify_mixin_definition` | `_mixin_carry_state` calls `super()`. |

The errors found when a mixin is **used** are in the [mixin plan](metadata/README_BASE_MIXIN_PLAN.md#errors-of-this-package).

[⬅️ Back to main README](../README.md#-simplemixin--writing-a-mixin)
