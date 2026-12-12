# 🏗️ `base/metadata/instance_builder` — Building an Instance

**What happens between `Money(...)` and the instance you get back: the checks of the call, the instance
class (made once per combination) and the allocation of the instance.**

A declarative class is a blueprint, and an instance is not built from the blueprint directly. The first
call with a given combination of mixins and switches generates a **new class** for it (`MoneyInstance`),
stores it, and every later call with the same combination reuses it. This package does that, in five
parts, from the front door (`create_instance`) to the namespace of the generated class.

```python
from simplibs.base import InstanceProfile
from simplibs.base.metadata.instance_builder import create_instance
```

The examples below use one small setup: a layer (as in
[A note on what a layer provides](../README_BASE_SIMPLE_BASE.md#a-note-on-what-a-layer-provides)) and two
mixins.

```python
from simplibs.base import SimpleBase, SimpleBaseMetadata, InstanceBase, InstanceProfile, SimpleMixin
from simplibs.base.metadata.instance_builder import create_instance
from simplibs.base.metadata.instance_builder.get_instance_class import get_instance_class
from simplibs.base.metadata.instance_builder.create_instance_class import create_instance_class
from simplibs.base.metadata.instance_builder.build_class_namespace import build_class_namespace
from simplibs.base.metadata.instance_builder.mixin_plan import resolve_mixins

class LayerInstance(InstanceBase):
    __slots__ = ()

    def __init__(self):
        self.init_mixins()

class Process(SimpleBaseMetadata):
    __slots__ = ()

    def build_profile(self, as_atom, mutable):
        return InstanceProfile(as_atom, mutable)

    def instance_base_class(self, profile):
        return type("LayerBase", (LayerInstance,), {"__slots__": (), "__metadata__": self})

class Layer(SimpleBase):
    __slots__ = ()
    __metadata_process__ = Process
    __core_class__ = True

class Money(Layer):
    pass

class Logged(SimpleMixin):
    __slots__ = ()
    _state_slots = ("_log",)

    def init_mixins(self):
        self._log = ["logged"]

class Other(SimpleMixin):
    __slots__ = ()

profile = InstanceProfile(False, True)
```

---

## A note on the path of a call

`Money(mixins=..., as_atom=..., mutable=...)` goes through `SimpleMeta.__call__` into `create_instance`,
which does five things, in this order:

1. checks the call (the class can be called, the switches are `bool`, the `mixins` are valid);
2. asks the metadata of the layer for the [`InstanceProfile`](#instanceprofile);
3. gets the instance class from the cache, or creates it once (`get_instance_class`);
4. allocates the instance with `object.__new__`;
5. calls `instance.__init__()` with no arguments.

## A note on the cache

Each declarative class keeps its own cache in `meta.instance_classes`. The key is the triple
`(mixins, is_atom, mutable)`, so:

* the same combination gives the **same class** every time;
* a different value of `as_atom` or `mutable` gives another class;
* the **order** of the mixins is part of the key: `(A, B)` and `(B, A)` are two classes, because the order
  is a priority and the two instance classes behave differently.

The key holds no `default` or `names_unique`: the profile of an instance is a function of the class and
of the two switches, so `build_profile` of a layer has to return the same facts for the same `as_atom`
and `mutable`, and the node names of a class must not change after it is written.

The cache is protected by one re-entrant lock, with a second look inside it, so two threads that ask for
the same new combination at the same time create the class once.

## A note on the generated class

The instance class is named after the declarative class with the suffix `Instance` (`MoneyInstance`) and made as `type(name, (*mixins, base_class), namespace)`,
so the mixins stand before the base class and win over it. The class carries the `__module__` of the declarative class, so a traceback shows where it was written. The engine writes into its namespace:

| Entry              | Holds                                                           |
|--------------------|-----------------------------------------------------------------|
| `__instantiable__` | `True`; marks it as a runtime class.                            |
| `__is_constant__`  | `profile.is_atom`.                                              |
| `__is_mutable__`   | `profile.mutable`.                                              |
| `__mixins__`       | The mixins of the class, in priority order.                     |
| `__slots__`        | The state slots of the mixins.                                  |
| `init_mixins`      | The combined hook, if any mixin has one.                        |
| the contributions  | The attributes the mixins contribute.                           |

---

## 🧭 Table of Contents

* [`create_instance`](#create_instance)
* [`get_instance_class`](#get_instance_class)
* [`create_instance_class`](#create_instance_class)
* [`build_class_namespace`](#build_class_namespace)
* [`InstanceProfile`](#instanceprofile)
* [Quick reference — all 5 items](#quick-reference--all-5-items)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-metadatainstance_builder--building-an-instance)

---

### `create_instance`

Creates an instance of a declarative class, with the given mixins. It is the border of the engine: it
validates, and everything behind it trusts its input.

**Parameters:**
* `cls` (*type*): The declarative class that was called.
* `mixins` (*tuple*): The mixins to apply. Keyword-only.
* `as_atom` (*bool*): Build an atomic (constant) instance. Keyword-only.
* `mutable` (*bool*): Build a mutable instance. Keyword-only; `True` by default.

**Returns:** A new instance of the generated instance class.

**Raises:** `SimpleInitializationError`, when the class is a core or runtime class, a switch is not a
`bool`, or the mixins are wrong (see [mixin plan](README_BASE_MIXIN_PLAN.md#errors-of-this-package)).

**Example usage:**
```python
instance = create_instance(Money, mixins=(Logged,), as_atom=False)
instance._log                                              # -> ['logged']
type(instance).__name__                                    # -> 'MoneyInstance'
create_instance(Money, mixins=(), as_atom="yes")           # raises BASE_INSTANCE_PARAM_NOT_BOOL_ERROR
create_instance(Layer, mixins=(), as_atom=False)           # raises BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
def create_instance(
    cls,
    *,
    mixins: tuple,
    as_atom: bool,
    mutable: bool = True,
):
    """Create an instance of a declarative class, with the given mixins.

    Args:
        cls: The declarative class that was called.
        mixins: The mixins to apply, as a tuple.
        as_atom: Build an atomic (constant) instance.
        mutable: Build a mutable instance.

    Returns:
        A new instance of the generated instance class.
    """

    # 1. Fast path: plain conditions; the validations run only when one failed
    if (
        cls.is_core_class
        or cls.is_instantiable_class
        or not isinstance(as_atom, bool)
        or not isinstance(mutable, bool)
    ):
        validate_class_is_instantiable(cls)
        validate_param_is_bool("as_atom", as_atom)
        validate_param_is_bool("mutable", mutable)

    # 2. The mixins have a fast path of their own
    validate_mixins_input(cls, mixins)

    # 3. The layer's metadata decides the profile of the instance
    profile = cls.meta.build_profile(as_atom, mutable)

    # 4. The instance class: from the cache, or created once
    instance_cls = get_instance_class(cls, mixins, profile, create_instance_class)

    # 5. Allocate the instance and run the init hooks
    instance = object.__new__(instance_cls)
    instance.__init__()
    return instance
```

</details>

💡 The checks stand as plain conditions first and run the validations only when a condition has failed, so
a correct call pays for the conditions and nothing else.

[▲ Back to top](#-table-of-contents)

---

### `get_instance_class`

Returns the instance class for a combination, creating it once.

**Parameters:**
* `cls` (*type*): The declarative class; its metadata holds the cache.
* `mixins` (*tuple*): The mixins as the caller listed them.
* `profile` (*InstanceProfile*): The profile of the instance.
* `factory` (*Callable*): Called as `factory(cls, mixins, profile)` when the class is not cached yet.

**Returns:** (*type*) The cached or newly created class.

**Example usage:**
```python
calls = []

def factory(cls, mixins, profile):
    calls.append(1)
    return create_instance_class(cls, mixins, profile)

first = get_instance_class(Money, (Other,), profile, factory)
second = get_instance_class(Money, (Other,), profile, factory)
first is second                                            # -> True
len(calls)                                                 # -> 1
```

<details>
<summary>🔍 Under the hood</summary>

```python
import threading


_CREATE_LOCK = threading.RLock()
"""One lock for all caches; an `RLock`, because creating a class can create other classes."""


def get_instance_class(
    cls,
    mixins: tuple,
    profile,
    factory,
):
    """Return the instance class for a combination, creating it once.

    Args:
        cls: The declarative class; its metadata holds the cache.
        mixins: The mixins as the caller listed them.
        profile: The `InstanceProfile` of the instance.
        factory: Called as `factory(cls, mixins, profile)` when the class is not cached yet.

    Returns:
        The cached or newly created class.
    """

    # 1. The cache of this class and its key
    cache = cls.meta.instance_classes
    key = (mixins, profile.is_atom, profile.mutable)

    # 2. Fast path: no lock when the class exists
    instance_cls = cache.get(key)
    if instance_cls is None:
        # 3. Slow path: take the lock
        with _CREATE_LOCK:
            # 3.1 Look again: another thread may have created the class meanwhile
            instance_cls = cache.get(key)
            if instance_cls is None:
                # 3.2 Create the class and store it
                instance_cls = factory(cls, mixins, profile)
                cache[key] = instance_cls

    # 4. The class
    return instance_cls
```

</details>

**Why the lock is an `RLock`.** Creating a class can create other classes, for example the instance base
class of a layer, and the same thread then asks for the lock again.

[▲ Back to top](#-table-of-contents)

---

### `create_instance_class`

Creates the instance class for one combination of mixins and profile.

**Parameters:**
* `cls` (*type*): The declarative class.
* `mixins` (*tuple*): The mixins as the caller listed them.
* `profile` (*InstanceProfile*): The profile of the instance.

**Returns:** (*type*) The new class, named after the declarative class with the suffix `Instance`, with the
mixins in front of the base class.

**Raises:** `SimpleInitializationError`, from the resolving of the mixins.

**Example usage:**
```python
instance_class = create_instance_class(Money, (Logged,), profile)

instance_class.__name__                                    # -> 'MoneyInstance'
[k.__name__ for k in instance_class.__mro__[:3]]           # -> ['MoneyInstance', 'Logged', 'SimpleMixin']
```

<details>
<summary>🔍 Under the hood</summary>

```python
def create_instance_class(
    cls,
    mixins: tuple,
    profile,
) -> type:
    """Create the instance class for one combination of mixins and profile.

    Args:
        cls: The declarative class.
        mixins: The mixins as the caller listed them.
        profile: The `InstanceProfile` of the instance.

    Returns:
        The new class, named `<ClassName>Instance`, with the mixins in front of the base class.
    """

    # 1. The base class of the instance, chosen by the layer's metadata
    base_class = cls.meta.instance_base_class(profile)

    # 2. Resolve the mixins into one plan: order, slots, contributions, hooks
    plan = resolve_mixins(cls, mixins, profile, base_class)

    # 3. The name of the generated class
    class_name = f"{cls.meta.class_name}Instance"

    # 4. The namespace of the generated class
    class_dict = build_class_namespace(class_name, plan, profile)

    # 5. The class reports the module where the declarative class is written
    class_dict["__module__"] = cls.__module__

    # 6. Create the class; the mixins come first, so they win over the base class
    return type(class_name, (*mixins, base_class), class_dict)
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `build_class_namespace`

Builds the namespace dict of a generated instance class.

**Parameters:**
* `class_name` (*str*): The name of the generated class.
* `plan` (*MixinPlan*): The resolved [plan](README_BASE_MIXIN_PLAN.md#mixinplan).
* `profile` (*InstanceProfile*): The profile of the instance.

**Returns:** (*dict*) The dict for `type(name, bases, namespace)`.

**Example usage:**
```python
base_class = Money.meta.instance_base_class(profile)
plan = resolve_mixins(Money, (Logged,), profile, base_class)
namespace = build_class_namespace("MoneyInstance", plan, profile)

namespace["__is_mutable__"]                                # -> True
namespace["__slots__"]                                     # -> ('_log',)
namespace["init_mixins"].__name__                          # -> 'combined_init_mixins'
```

<details>
<summary>🔍 Under the hood</summary>

```python
def build_class_namespace(
    class_name: str,
    plan,
    profile,
) -> dict:
    """Build the namespace dict of a generated instance class.

    Args:
        class_name: Name of the generated class.
        plan: The resolved `MixinPlan`.
        profile: The `InstanceProfile` of the instance.

    Returns:
        The dict for `type(name, bases, namespace)`.
    """

    # 1. Contributions of the mixins, then the markers of the instance class
    class_dict = {
        **plan.contributions,
        "__qualname__": class_name,
        "__instantiable__": True,
        "__is_constant__": profile.is_atom,
        "__is_mutable__": profile.mutable,
        "__mixins__": plan.order,
        "__slots__": plan.state_slots,
    }

    # 2. Combine the `init_mixins` hooks of the mixins into one
    if plan.init_hooks:
        class_dict["init_mixins"] = build_init_chain(plan.init_hooks)

    # 3. The namespace
    return class_dict
```

</details>

💡 The markers are written **after** the contributions, so a contribution that used one of their names
would be replaced without a word. That is why those names are reserved and refused earlier.

[▲ Back to top](#-table-of-contents)

---

### `InstanceProfile`

The facts about one instance that the mixin checks need; a frozen dataclass with slots.

**Fields:**
* `is_atom` (*bool*): The instance is atomic (a constant).
* `mutable` (*bool*): The instance may change.
* `default` (*Any*): The default value of the class; `UNSET` when it has none.
* `names_unique` (*bool*): The node names of the class are unique; `True` by default.

**Example usage:**
```python
profile = InstanceProfile(False, True)

profile.is_atom                                            # -> False
profile.default                                            # -> UNSET
profile.mutable = False                                    # raises FrozenInstanceError
```

<details>
<summary>🔍 Under the hood</summary>

```python
@dataclass(frozen=True, slots=True)
class InstanceProfile:
    """The facts about one instance that the mixin checks need.

    Attributes:
        is_atom: The instance is atomic (a constant).
        mutable: The instance may change.
        default: The default value of the class; `UNSET` when it has none.
        names_unique: The node names of the class are unique.
    """

    is_atom: bool
    mutable: bool
    default: Any = UNSET
    names_unique: bool = True
```

</details>

**Who builds it.** The layer, in `build_profile`; `base` only defines the shape. A layer fills `default` and
`names_unique` from what it knows about the class.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 5 items

| Item                    | Role                                                    | Raises                      |
|-------------------------|---------------------------------------------------------|-----------------------------|
| `create_instance`       | The whole creation of an instance.                      | `SimpleInitializationError` |
| `get_instance_class`    | One class per combination, created once.                | —                           |
| `create_instance_class` | Creates the instance class for one combination.         | `SimpleInitializationError` |
| `build_class_namespace` | The namespace of the generated class.                   | —                           |
| `InstanceProfile`       | The facts about one instance.                           | —                           |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

| Error name                                | Class                       | Wraps       | Raised by         | When                                                                  |
|-------------------------------------------|-----------------------------|-------------|-------------------|-----------------------------------------------------------------------|
| `BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR` | `SimpleInitializationError` | `TypeError` | `create_instance` | The class that was called is a core class or a runtime class.         |
| `BASE_INSTANCE_PARAM_NOT_BOOL_ERROR`      | `SimpleInitializationError` | `TypeError` | `create_instance` | `as_atom` or `mutable` is not a `bool`.                               |

The errors of the mixins are in the [mixin plan](README_BASE_MIXIN_PLAN.md#errors-of-this-package).

[⬅️ Back to main README](../../README.md#-metadatainstance_builder--building-an-instance)
