# 🏛️ `SimpleBase` and `SimpleBaseMetadata` — The Declarative Side

**The root every declarative class stands on, and the write-once record that is calculated for each of
them.**

A *declarative class* is a blueprint: you write it, and later call it to get an instance. `SimpleBase`
is the root of such classes. It holds only markers; the work is done by the metaclass
[`SimpleMeta`](metadata/README_BASE_SIMPLE_META.md) and by `SimpleBaseMetadata`, which calculates the
metadata of every class at the moment the class is written: its names, its blueprint path and the cache
of its instance classes.

```python
from simplibs.base import SimpleBase, SimpleBaseMetadata
```

```python
from simplibs.base import SimpleBase

class Money(SimpleBase):
    pass

Money.meta.class_name        # -> 'Money'
Money.meta.name_snake        # -> 'money'
Money.meta.blueprint_path    # -> 'Money'
```

---

## A note on what `base` alone can do

`base` alone can **write** declarative classes and give each its metadata. It cannot create an instance:
the two hooks that decide what an instance is (`build_profile` and `instance_base_class`) are empty in
`SimpleBaseMetadata`, and calling such a class raises `BASE_META_HOOK_NOT_IMPLEMENTED_ERROR`. A library
built on `base` (a *layer*) fills them in.

## A note on what a layer provides

A layer gives `base` three things:

| It provides                               | Where                                                                            |
|-------------------------------------------|----------------------------------------------------------------------------------|
| a **core class** that derives from `SimpleBase`, with `__core_class__ = True` and its own `__metadata_process__` | the root of the classes users write |
| a **metadata process** that derives from `SimpleBaseMetadata` and implements the two hooks | [below](#simplebasemetadata) |
| an **instance base class** that derives from [`InstanceBase`](README_BASE_INSTANCE_BASE.md), has a `__metadata__`, and whose `__init__` calls `init_mixins()` | what `instance_base_class` returns |

The last point matters: `InstanceBase` has no `__init__`, and the mixins are not allowed to define one,
so the initialization of the mixins runs only if the layer's instance base class calls `init_mixins()`.

The layer does not override `init_mixins` itself; that method belongs to the mixins. Whatever the layer
has to initialize goes into its `__init__`, before or after the call of `self.init_mixins()`.

```python
from simplibs.base import SimpleBase, SimpleBaseMetadata, InstanceBase, InstanceProfile, SimpleMixin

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

class Stamp(SimpleMixin):
    __slots__ = ()
    _state_slots = ("_stamp",)

    def init_mixins(self):
        self._stamp = "ready"

money = Money(mixins=(Stamp,))
money._stamp                     # -> 'ready'
type(money).__name__             # -> 'MoneyInstance'
```

## A note on the markers

`__core_class__` and `__instantiable__` are read from a class's **own** `__dict__`, so they are not
inherited: a subclass of a core class is an ordinary class unless it says otherwise. A core class (such
as `SimpleBase` itself or the root of a layer) gets **no metadata**; its `meta` is `UNSET`.

---

## 🧭 Table of Contents

* [`SimpleBase`](#simplebase)
* [`SimpleBaseMetadata`](#simplebasemetadata)
* [Quick reference — all 2 classes](#quick-reference--all-2-classes)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-simplebase-and-simplebasemetadata--the-declarative-side)

---

### `SimpleBase`

The root of every declarative class; a class that carries the markers and nothing else.

**Class attributes:**
* `__slots__` (*tuple*): `()`; the root holds no state.
* `__metadata__` (*SimpleBaseMetadata | UNSET*): `UNSET` until the metaclass calculates the metadata of a
  class.
* `__metadata_process__` (*type*): The class that calculates the metadata; `SimpleBaseMetadata` here, and a
  layer replaces it.
* `__core_class__` (*bool*): `True`; a framework class, which gets no metadata.
* `__instantiable__` (*bool*): `False`; a declarative class, not a runtime one.

**Example usage:**
```python
from simplibs.base import SimpleBase

class Money(SimpleBase):
    pass

class Price(Money):
    pass

Money.meta.node_names_set         # -> {'money'}
Price.meta.blueprint_path         # -> 'Price(Money)'
SimpleBase.meta                   # -> UNSET   (a core class has no metadata)
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleBase(metaclass=SimpleMeta):
    """Root of every declarative class of the Simple system.

    A layer (constant, object) derives from it and sets its own `__metadata_process__`. The metaclass
    `SimpleMeta` then calculates the metadata of each class that is written.
    """

    __slots__ = ()

    __metadata__ = UNSET
    __metadata_process__ = SimpleBaseMetadata

    __core_class__ = True
    __instantiable__ = False
```

</details>

💡 `SimpleBase` is only a carrier. The metaclass reads its markers; nothing in this class runs.

[▲ Back to top](#-table-of-contents)

---

### `SimpleBaseMetadata`

Calculates and holds the metadata of one declarative class, and defines the hooks a layer implements.

**Constructor:** `SimpleBaseMetadata(owner_class)`
* `owner_class` (*type*): The declarative class the metadata belongs to. The metaclass creates the
  metadata; a program does not.

**Fields** (all write-once):

| Field              | Holds                                                                        |
|--------------------|------------------------------------------------------------------------------|
| `owner_class`      | The declarative class.                                                       |
| `class_name`       | Its name, as written.                                                        |
| `name_tuple`       | The words of the name: `('HTTP', 'Server')`.                                 |
| `name_snake`       | The words joined by underscores, lower case: `'http_server'`.                |
| `name_private`     | The snake form with a leading underscore: `'_http_server'`.                  |
| `node_names_set`   | The node names of the class; starts as `{name_snake}`.                       |
| `blueprint_path`   | The name and its non-core parents: `'Euro(Price, Money)'`.                   |
| `instance_classes` | The cache of generated instance classes, filled on the first call.           |

**Hooks:**
* `_process_user_data()`: a layer calculates its own fields here. The default does nothing.
* `build_profile(as_atom, mutable)`: returns the [`InstanceProfile`](metadata/README_BASE_INSTANCE_BUILDER.md)
  of an instance. A layer implements it.
* `instance_base_class(profile)`: returns the base class of the instance class. A layer implements it.

The names and the path come from the functions of
[`init_processors`](metadata/README_BASE_INIT_PROCESSORS.md).

**Raises:**
* `SimpleDefinitionError` when a field that already holds a value is written again.
* `SimpleInitializationError` when `build_profile` or `instance_base_class` is called and the layer has
  not implemented it.

**Example usage:**
```python
from simplibs.base import SimpleBase, SimpleBaseMetadata

class RichMetadata(SimpleBaseMetadata):
    __slots__ = ("currency",)

    def _process_user_data(self):
        self.currency = "EUR"

class RichBase(SimpleBase):
    __slots__ = ()
    __metadata_process__ = RichMetadata
    __core_class__ = True

class Wallet(RichBase):
    pass

Wallet.meta.currency                 # -> 'EUR'
Wallet.meta.currency = "CZK"         # raises BASE_META_FIELD_ALREADY_SET_ERROR
Wallet.meta.build_profile(False, True)   # raises BASE_META_HOOK_NOT_IMPLEMENTED_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleBaseMetadata:
    """The metadata of a declarative class: its names, blueprint path and the cache of instance classes.

    Fields are write-once. A layer derives from this class and implements `build_profile` and
    `instance_base_class`.
    """

    __slots__ = (
        "owner_class",
        "class_name",
        "name_tuple",
        "name_snake",
        "name_private",
        "node_names_set",
        "blueprint_path",
        "instance_classes",
    )

    def __init__(self, owner_class) -> None:
        """Calculate the metadata of one class.

        Args:
            owner_class: The declarative class the metadata belongs to.
        """

        # 1. The class and its name
        self.owner_class = owner_class
        self.class_name = owner_class.__name__

        # 2. The names derived from the class name
        (
            self.name_tuple,
            self.name_snake,
            self.name_private,
        ) = create_names(owner_class)

        # 3. The node names; the class starts with its own name
        self.node_names_set: Set[str] = {self.name_snake}

        # 4. Where the class comes from
        self.blueprint_path = calculate_blueprint_path(owner_class)

        # 5. The cache of instance classes; filled by `get_instance_class`
        self.instance_classes: dict = {}

        # 6. The part a layer adds
        self._process_user_data()

    def _process_user_data(self) -> None:
        """Hook for a layer to calculate its own fields; the default does nothing."""

    def build_profile(
        self,
        as_atom: bool,
        mutable: bool,
    ):
        """Hook: build the `InstanceProfile` of an instance; a layer implements it."""
        raise_metadata_hook_not_implemented(self.owner_class, "build_profile")

    def instance_base_class(self, profile):
        """Hook: choose the base class of the instance class; a layer implements it."""
        raise_metadata_hook_not_implemented(self.owner_class, "instance_base_class")

    def __setattr__(
        self,
        attr_name: str,
        new_value: Any,
    ) -> None:
        """Set a field, but only once: a field that no longer holds `UNSET` is locked."""

        # 1. A field that already has a value is locked
        current_value = getattr(self, attr_name, UNSET)
        if current_value is not UNSET:
            raise_metadata_is_immutable(
                attr_name,
                current_value,
                new_value,
                self.owner_class,
            )

        # 2. First write
        super().__setattr__(attr_name, new_value)
```

</details>

**Why write-once.** A field that holds `UNSET` may be written; once it has a value it is locked. The
metadata is shared by every instance of the class, and a changed name or path would silently change what
every message says about it.

**What stays changeable.** `instance_classes` is write-once as a *field* (the dict cannot be replaced),
but the dict itself is the cache and is filled as instance classes are created.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 2 classes

| Class                | Role                                                              | Raises                                                      |
|----------------------|-------------------------------------------------------------------|-------------------------------------------------------------|
| `SimpleBase`         | The root of declarative classes; carries the markers.             | —                                                           |
| `SimpleBaseMetadata` | The metadata of a class, and the hooks of a layer.                | `SimpleDefinitionError`, `SimpleInitializationError`        |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

| Error name                              | Class                       | Wraps            | Raised by                        | When                                                                  |
|-----------------------------------------|-----------------------------|------------------|----------------------------------|-----------------------------------------------------------------------|
| `BASE_META_FIELD_ALREADY_SET_ERROR`     | `SimpleDefinitionError`     | `AttributeError` | `SimpleBaseMetadata` (writing a field) | A field that already holds a value is written again.            |
| `BASE_META_HOOK_NOT_IMPLEMENTED_ERROR`  | `SimpleInitializationError` | `TypeError`      | `build_profile`, `instance_base_class` | The layer has not implemented the hook that was called.         |

[⬅️ Back to main README](../README.md#-simplebase-and-simplebasemetadata--the-declarative-side)
