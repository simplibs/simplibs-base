# 🎛️ `SimpleMeta` — The Metaclass of the System

**Three jobs in three methods: calculate the metadata when a class is written, keep its attributes
write-once, and turn a call of the class into the creation of an instance.**

`SimpleMeta` is the metaclass of [`SimpleBase`](../README_BASE_SIMPLE_BASE.md#simplebase), so it is the
metaclass of every declarative class. It is deliberately thin: the metadata is calculated by the
`__metadata_process__` of the layer, and the instance is built by
[`create_instance`](README_BASE_INSTANCE_BUILDER.md#create_instance). The metaclass only calls them.

```python
from simplibs.base import SimpleMeta
```

*(You do not use `SimpleMeta` directly. It is exported because a layer may need to name it, for example
in an annotation.)*

---

## A note on the three kinds of class

The metaclass sorts every class it creates into one of three kinds, by two markers read from the class's
**own** `__dict__`:

| Kind                  | Marker                  | Metadata | Can be called | Example                                     |
|-----------------------|-------------------------|----------|---------------|---------------------------------------------|
| **Core class**        | `__core_class__ = True` | none     | no            | `SimpleBase`, the root of a layer           |
| **Runtime class**     | `__instantiable__ = True` | none   | no            | a generated instance class                  |
| **Declarative class** | neither                 | yes      | yes           | `Money`, any class a user writes            |

The markers are not inherited, so each class says for itself which kind it is.

## A note on write-once class attributes

After a class is written, an attribute that is in its own `__dict__` cannot be replaced. The first write
is free, the second raises. `__metadata__` is set once, by the same rule, at the end of `__new__`.

```python
from simplibs.base import SimpleBase

class Money(SimpleBase):
    pass

Money.label = "euro"            # first write: allowed
Money.label = "dollar"          # raises BASE_META_ATTRIBUTE_ALREADY_SET_ERROR
```

---

## A note on what a declarative class may not do

* A class without `__slots__` of its own gets an empty one, so its instances have no `__dict__`. A class that
  needs one (for `functools.cached_property`) declares `__slots__ = ("__dict__",)`.
* The names in `__blueprint_reserved_names__` (such as `__init__` or `init_mixins`) would never take effect,
  so a class that defines one is refused.
* A class attribute cannot be deleted.

## 🧭 Table of Contents

* [`SimpleMeta`](#simplemeta)
* [Quick reference — all 9 members](#quick-reference--all-9-members)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-metadata--the-metaclass)

---

### `SimpleMeta`

The metaclass of the declarative classes.

**Class attributes:**
* `__metadata_process__` (*type | UNSET*): `UNSET`; the layer's root class sets it.
* `__core_class__` (*bool*): `True`; the metaclass is itself a framework class.
* `__instantiable__` (*bool*): `False`.

**Methods:**
* `__new__(mcls, name, bases, namespace)`: creates the class. A core class and a runtime class are
  returned as they are; a declarative class gets `__metadata__ = __metadata_process__(owner_class=cls)`.
* `__setattr__(cls, attr_name, new_value)`: sets a class attribute, but only once.
* `__call__(cls, *, mixins=(), as_atom=False, mutable=True)`: creates an instance. All three arguments are
  keyword-only.
  * `mixins` (*tuple*): The mixins to apply.
  * `as_atom` (*bool*): Create an atomic (constant) instance.
  * `mutable` (*bool*): Create a mutable instance.
* `__repr__(cls)`: `<class SimpleBase (System Base)>` for a class without metadata, otherwise
  `<MoneyBlueprint blueprint='Money'>`.
* `__str__(cls)`: the class name.

**Properties:**
* `meta`: the metadata of the class (`__metadata__`); `UNSET` for a core class.
* `is_core_class`: whether the class itself is marked `__core_class__`.
* `is_instantiable_class`: whether the class itself is marked `__instantiable__`.

**Raises:**
* `SimpleDefinitionError` when a class attribute is written a second time.
* `SimpleDefinitionError` when a class uses `SimpleMeta` and has no `__metadata_process__`.
* Everything that [`create_instance`](README_BASE_INSTANCE_BUILDER.md#errors-of-this-package) raises, on a
  call.

**Example usage:**
```python
from simplibs.base import SimpleBase

class Money(SimpleBase):
    pass

repr(SimpleBase)                  # -> '<class SimpleBase (System Base)>'
repr(Money)                       # -> "<MoneyBlueprint blueprint='Money'>"
str(Money)                        # -> 'Money'
SimpleBase.is_core_class          # -> True
Money.is_core_class               # -> False
Money.meta.class_name             # -> 'Money'
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleMeta(type):
    """Metaclass of the declarative classes.

    It calculates the metadata of each class that is written, locks class attributes after they are
    set, and turns a call of the class into the creation of an instance.
    """

    __metadata_process__ = UNSET
    __core_class__ = True
    __instantiable__ = False

    def __new__(
        mcls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
    ):
        """Create a class and calculate its metadata.

        Args:
            name: The class name.
            bases: The base classes.
            namespace: The class body.
        """

        # 1. Create the class
        cls = super().__new__(mcls, name, bases, namespace)

        # 2. A core class gets no metadata
        if cls.is_core_class:
            return cls

        # 3. A runtime (instance) class gets none either
        if cls.is_instantiable_class:
            return cls

        # 4. A declarative class: the process of its layer calculates the metadata
        metadata_process = cls.__metadata_process__
        if metadata_process is UNSET:
            raise_metadata_process_not_set(cls)
        calculated_metadata = metadata_process(owner_class=cls)
        cls.__metadata__ = calculated_metadata

        # 5. The finished class
        return cls

    def __setattr__(
        cls,
        attr_name: str,
        new_value: Any,
    ) -> None:
        """Set a class attribute, but only once."""

        # 1. An attribute in the own dict is already set
        if attr_name in cls.__dict__:
            raise_attribute_already_set(cls, attr_name, new_value)

        # 2. First write
        super().__setattr__(attr_name, new_value)

    def __repr__(cls) -> str:
        """Show a system base class by name, any other class by its blueprint path."""
        return (
            f"<class {cls.__name__} (System Base)>"
            if cls.meta is UNSET else
            f"<{cls.meta.class_name}Blueprint blueprint='{cls.meta.blueprint_path}'>"
        )

    def __str__(cls) -> str:
        """The class name."""
        return cls.__name__

    def __call__(
        cls,
        *,
        mixins: tuple = (),
        as_atom: bool = False,
        mutable: bool = True,
    ):
        """Create an instance of the class.

        Args:
            mixins: The mixins to apply, as a tuple.
            as_atom: Create an atomic (constant) instance.
            mutable: Create a mutable instance.

        Returns:
            An instance of a generated class built for this combination.
        """
        return create_instance(
            cls,
            mixins=mixins,
            as_atom=as_atom,
            mutable=mutable,
        )

    @property
    def meta(cls):
        """The metadata of the class."""
        return cls.__metadata__

    @property
    def is_core_class(cls) -> bool:
        """Whether the class itself is marked `__core_class__`."""
        return cls.__dict__.get("__core_class__", False)

    @property
    def is_instantiable_class(cls) -> bool:
        """Whether the class itself is marked `__instantiable__`."""
        return cls.__dict__.get("__instantiable__", False)
```

</details>

**Why the metaclass is thin.** The calculation of the metadata belongs to the layer, because each layer
adds its own fields; the creation of an instance belongs to `create_instance`, which is a function and can
be read, tested and replaced on its own. The metaclass is only the place where Python gives us the hooks.

💡 A call with a positional argument, such as `Money(True)`, is refused by Python itself, because
`__call__` takes keyword arguments only.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 9 members

| Member                  | Kind      | Role                                                         |
|-------------------------|-----------|--------------------------------------------------------------|
| `__new__`               | Method    | Creates the class and calculates its metadata.               |
| `__setattr__`           | Method    | Makes class attributes write-once.                           |
| `__delattr__`           | Method    | Refuses to delete a class attribute.                         |
| `__call__`              | Method    | Creates an instance of the class.                            |
| `__repr__`              | Method    | Shows the class by name or by its blueprint path.            |
| `__str__`               | Method    | The class name.                                              |
| `meta`                  | Property  | The metadata of the class.                                   |
| `is_core_class`         | Property  | Whether the class itself is a core class.                    |
| `is_instantiable_class` | Property  | Whether the class itself is a runtime class.                 |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

| Error name                           | Class                   | Wraps            | Raised by                  | When                                          |
|--------------------------------------|-------------------------|------------------|----------------------------|-----------------------------------------------|
| `BASE_META_ATTRIBUTE_ALREADY_SET_ERROR` | `SimpleDefinitionError` | `AttributeError` | `SimpleMeta.__setattr__` | A class attribute that is already set is written again. |
| `BASE_META_PROCESS_NOT_SET_ERROR` | `SimpleDefinitionError` | `TypeError` | `SimpleMeta.__new__` | A class uses `SimpleMeta` and has no `__metadata_process__`. |
| `BASE_META_RESERVED_ATTRIBUTE_ERROR` | `SimpleDefinitionError` | `AttributeError` | `SimpleMeta.__new__` | A declarative class defines a name the library keeps for itself. |
| `BASE_META_ATTRIBUTE_DELETE_ERROR` | `SimpleDefinitionError` | `AttributeError` | `SimpleMeta.__delattr__` | A class attribute is deleted. |

[⬅️ Back to main README](../../README.md#-metadata--the-metaclass)
