# 🪞 `base/protocols` — Shapes for Annotations

**Names for "something shaped like a class, an instance, a metadata or a mixin" — so a function can
describe its parameter without importing the class.**

`protocols/` holds the types that the functions of `base` (and of the libraries built on it) write in
their signatures. Each name describes a *shape*: the attributes and methods a value must have. None of
them does any work, and none of them raises anything.

```python
from simplibs.base.protocols import SimpleClassLike, SimpleMixinLike
from simplibs.base.protocols.alias_typings import MixinsTuple
```

*(The root of `protocols` exports ten names and the module `alias_typings`; the three aliases of tuples
and sets are imported through that module, [below](#alias_typings--short-names-for-tuples-and-sets).)*

---

## A note on why protocols and not classes

`SimpleMixin` imports the check of a mixin definition, and the mixin plan imports `SimpleMixin`; a
function of the plan that wrote `mixin: SimpleMixin` in its signature would close the circle. A protocol
has no import to close it: the signature says what the value must offer, and the real class is never
named. The same holds for the metaclass, the metadata and the instance.

## A note on `Like` and `Type`

`SimpleClassLike` names the protocol of **its own layer**, and `SimpleClassType` the protocol of **the
layer below**. In `base` there is no layer below, so both are the same protocol,
`SimpleBaseProtocol`. A library built on `base` points its own `Like` at its own protocol and its
`Type` at the one of the layer under it. The same pair exists for the metadata
(`SimpleMetadataLike`).

## A note on what the runtime check proves

Every protocol is `@runtime_checkable`, so `isinstance` works. It checks that the **names exist**, not
that their values have the right types. A class with a `__metadata__` and a `meta` passes for
`SimpleBaseProtocol` whether or not it was made by `SimpleMeta`.

---

## 🧭 Table of Contents

* [`classes/` — the shape of a declarative class](#classes--the-shape-of-a-declarative-class)
* [`instance/` — the shape of an instance](#instance--the-shape-of-an-instance)
* [`metadata/` — the shape of the metaclass's classes and of their metadata](#metadata--the-shape-of-the-metaclasss-classes-and-of-their-metadata)
* [`mixins/` — the shape of a mixin](#mixins--the-shape-of-a-mixin)
* [`alias_typings/` — short names for tuples and sets](#alias_typings--short-names-for-tuples-and-sets)
* [Quick reference — all 13 names](#quick-reference--all-13-names)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-protocols--shapes-for-annotations)

---

## `classes/` — the shape of a declarative class

| Name                  | Kind     | Description                                                              |
|-----------------------|----------|--------------------------------------------------------------------------|
| `SimpleBaseProtocol`  | Protocol | A class with `__metadata__` and `meta`, callable with `mixins=`, `as_atom=`, `mutable=`. |
| `SimpleClassLike`     | Alias    | `SimpleBaseProtocol`; the annotation of a class parameter in `base`.     |
| `SimpleClassType`     | Alias    | `SimpleBaseProtocol`; the same protocol seen from the layer above.       |

`SimpleBaseProtocol` extends `SimpleMetaProtocol` and narrows `meta` to `SimpleMetadataLike`.

[▲ Back to top](#-table-of-contents)

---

## `instance/` — the shape of an instance

| Name                          | Kind     | Description                                                                                          |
|-------------------------------|----------|------------------------------------------------------------------------------------------------------|
| `InstanceBaseProtocol`        | Protocol | An instance: `__instantiable__`, `__reserved_names__`, `init_mixins()`, `meta` and its class.       |
| `SimpleInstanceBaseProtocol`  | Protocol | The markers of a generated class: `__is_constant__`, `__is_mutable__`, `__mixins__`.                 |

`InstanceBaseProtocol` annotates `self` in `InstanceBase` and in the mixins, and its `__class__` is a
`SimpleClassLike`, so `self.__class__.__metadata__` type-checks.

[▲ Back to top](#-table-of-contents)

---

## `metadata/` — the shape of the metaclass's classes and of their metadata

| Name                          | Kind     | Description                                                                                       |
|-------------------------------|----------|---------------------------------------------------------------------------------------------------|
| `SimpleMetaProtocol`          | Protocol | What a class made by `SimpleMeta` offers: `__metadata__`, `meta`, a call that creates an instance, `str`, `repr`. |
| `SimpleBaseMetadataProtocol`  | Protocol | The eight fields of the metadata and its three hooks (`_process_user_data`, `build_profile`, `instance_base_class`). |
| `SimpleMetadataLike`          | Alias    | `SimpleBaseMetadataProtocol`; the annotation of a metadata parameter.                             |

A library built on `base` gives its own `SimpleMetadataLike` the protocol of its own metadata.

[▲ Back to top](#-table-of-contents)

---

## `mixins/` — the shape of a mixin

| Name                  | Kind     | Description                                                                                  |
|-----------------------|----------|----------------------------------------------------------------------------------------------|
| `SimpleMixinProtocol` | Protocol | The declaration points of `SimpleMixin` (`_state_slots`, five flags, `_allowed_types`), `init_mixins`, `contribute` and `__name__`. |
| `SimpleMixinLike`     | Alias    | `SimpleMixinProtocol`; the annotation of a mixin parameter in the mixin plan.                |

[▲ Back to top](#-table-of-contents)

---

## `alias_typings/` — short names for tuples and sets

| Name           | Defined as                       | Description                                              |
|----------------|----------------------------------|----------------------------------------------------------|
| `MixinsTuple`  | `tuple[SimpleMixinLike, ...]`    | The tuple of mixin classes passed as `mixins=`.          |
| `NamesTuple`   | `tuple[str, ...]`                | A tuple of names, such as the words of a class name.     |
| `NamesSet`     | `set[str]`                       | A set of names, such as the node names of a class.       |

`alias_typings` is a module of `protocols`, and the root exports it as a module:
`from simplibs.base.protocols.alias_typings import MixinsTuple`, or `alias_typings.MixinsTuple` after
`from simplibs.base.protocols import alias_typings`. They are `TypeAlias` names, not classes, so they
exist for the type checker only.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 13 names

| Group            | Protocols | Aliases of a protocol | Type aliases | Names                                                                                              |
|------------------|-----------|-----------------------|--------------|----------------------------------------------------------------------------------------------------|
| `classes/`       | 1         | 2                     | 0            | `SimpleBaseProtocol`, `SimpleClassLike`, `SimpleClassType`                                          |
| `instance/`      | 2         | 0                     | 0            | `InstanceBaseProtocol`, `SimpleInstanceBaseProtocol`                                                |
| `metadata/`      | 2         | 1                     | 0            | `SimpleMetaProtocol`, `SimpleBaseMetadataProtocol`, `SimpleMetadataLike`                            |
| `mixins/`        | 1         | 1                     | 0            | `SimpleMixinProtocol`, `SimpleMixinLike`                                                            |
| `alias_typings/` | 0         | 0                     | 3            | `MixinsTuple`, `NamesTuple`, `NamesSet`                                                             |
| **Total**        | **6**     | **4**                 | **3**        | **13**                                                                                             |

**Example usage:**
```python
from simplibs.base import SimpleBase, SimpleMixin
from simplibs.base.protocols import SimpleBaseProtocol, SimpleMixinProtocol

class Money(SimpleBase):
    pass

class Note(SimpleMixin):
    __slots__ = ()

isinstance(Money, SimpleBaseProtocol)        # -> True
isinstance(Note, SimpleMixinProtocol)        # -> True
isinstance(int, SimpleBaseProtocol)          # -> False
```

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

It raises no errors of its own: protocols are only read by the type checker, and `isinstance` against
them never raises.

[⬅️ Back to main README](../README.md#-protocols--shapes-for-annotations)
