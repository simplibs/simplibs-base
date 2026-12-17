# 🧱 `simplibs-base`

[![PyPI](https://img.shields.io/pypi/v/simplibs-base)](https://pypi.org/project/simplibs-base/)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](https://github.com/simplibs/simplibs-base/blob/main/LICENSE)
[![tests](https://github.com/simplibs/simplibs-base/actions/workflows/tests.yml/badge.svg)](https://github.com/simplibs/simplibs-base/actions)

**The foundation for classes that describe themselves — and for the libraries that build objects from them.**

A Python library with the engine that every class of the object family stands on. A *declarative class*
is a blueprint: when it is written, its names, its blueprint path and its cache are calculated and
locked; when it is called, the engine resolves the mixins, generates one instance class for that
combination, and hands you an instance. `simplibs-base` holds only that engine and its rules: it creates
no instance by itself, because *what* an instance is belongs to the libraries built on top of it.

```python
from simplibs.base import SimpleBase

class HTTPServer2Go(SimpleBase):
    pass

HTTPServer2Go.meta.name_tuple          # -> ('HTTP', 'Server', '2', 'Go')   (the words of the name)
HTTPServer2Go.meta.name_snake          # -> 'http_server_2_go'
HTTPServer2Go.meta.blueprint_path      # -> 'HTTPServer2Go'
```

> `simplibs-base` is the lowest of four libraries that form one system: `simplibs-constant`,
> `simplibs-object` and `simplibs-mixins` are built on it. Each of them depends only on the libraries below
> it, so a program that needs only constants does not carry the code of objects and mixins. `base` knows
> nothing about the libraries above it.

---

## 🧭 The Core Philosophy

The usual way to build classes that make their own instances is a metaclass here, a mixin there and a
few `__slots__` in between: a mixin that quietly replaces a method of another, two mixins that both claim
the same slot, a class attribute changed halfway through the program, a mixin that is broken and shows it
only when the first instance is built. `simplibs-base` takes those traps seriously:

* **The metadata is calculated once, when the class is written.** Names, blueprint path and the cache of
  instance classes are fields of the class, not something every call works out again.
* **Written once, locked.** A class attribute and every metadata field can be set once; a second write is
  refused with a card, so what a message says about a class is what the class is.
* **A mixin declares, the engine builds.** A mixin keeps no state of its own: it names the slots it needs,
  the flags that say where it fits, and the attributes it adds. The engine puts them together.
* **A broken mixin fails where it is written.** Ten rules are checked the moment a mixin class is
  created, not when the first instance is built.
* **One class per combination.** The same mixins, the same switches, the same class, created once and
  found again. An instance has no `__dict__`, so it cannot grow an attribute nobody declared.
* **A call is checked at the border.** `create_instance` validates the call and the mixins; everything
  behind it trusts its input.
* **The base builds nothing by itself.** It defines the hooks, and a layer on top decides what an instance
  is. Without a layer, calling a class says so, instead of guessing.
* **Every error is a card.** A refused call is a structured
  [`simplibs.exception`](https://pypi.org/project/simplibs-exception/) card that says what was given, what
  was expected and how to fix it, with a name starting with `BASE_`.
* **Layers that only look left.** `base` knows nothing about the libraries built on it, and each of them
  imports only from those below it.

```python
from simplibs.base import SimpleBase

class Bad_Name(SimpleBase):
    pass                          # -> raises: BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR — an underscore is the separator of the snake form

SimpleBase()                      # -> raises: BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR — a core class is a building block, not a blueprint
```

---

## 📦 Installation

```bash
pip install simplibs-base
```

Requires Python 3.11+. Runtime dependencies (installed automatically):
[`simplibs-exception`](https://pypi.org/project/simplibs-exception/) (the structured error cards: `SimpleError`, the base of `SimpleBaseError`) and
[`simplibs-sentinels`](https://pypi.org/project/simplibs-sentinels/) (`UNSET`, the value of a metadata field that has not been written yet).

---

## 🚀 Quick Start in 60 Seconds

### Level 1: Write a class, read its metadata

```python
from simplibs.base import SimpleBase

class MyHTTPClient(SimpleBase):
    pass

MyHTTPClient.meta.class_name       # -> 'MyHTTPClient'
MyHTTPClient.meta.name_tuple       # -> ('My', 'HTTP', 'Client')
MyHTTPClient.meta.name_private     # -> '_my_http_client'
```

### Level 2: Inheritance and the write-once rule

```python
from simplibs.base import SimpleBase

class Money(SimpleBase):
    pass

class Price(Money):
    pass

class Euro(Price):
    pass

Euro.meta.blueprint_path           # -> 'Euro(Price, Money)'
Money.label = "money"
Money.label = "other"              # -> raises: BASE_META_ATTRIBUTE_ALREADY_SET_ERROR — a class attribute is written once
```

### Level 3: Write a mixin

```python
from simplibs.base import SimpleMixin, InstanceProfile

class Labeled(SimpleMixin):
    __slots__ = ()
    _state_slots = ("_label",)
    _constant_only = True

    @staticmethod
    def contribute(blueprint, profile):
        return {"kind": blueprint.__name__.lower()}

Labeled._state_slots                                                       # -> ('_label',)
Labeled.contribute(type("Money", (), {}), InstanceProfile(True, False))    # -> {'kind': 'money'}

class Loose(SimpleMixin):
    pass                           # -> raises: BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR — a mixin declares its own empty `__slots__`
```

### Level 4: A call is checked before anything is built

```python
from simplibs.base import SimpleBase, SimpleMixin

class Money(SimpleBase):
    pass

class Note(SimpleMixin):
    __slots__ = ()

Money(mixins=[Note])               # -> raises: BASE_MIXINS_NOT_TUPLE_ERROR — `mixins` is a tuple
Money(mixins=(Note, Note))         # -> raises: BASE_MIXINS_DUPLICATED_ERROR — a mixin is listed once
Money(as_atom="yes")               # -> raises: BASE_INSTANCE_PARAM_NOT_BOOL_ERROR — a switch is a bool
Money()                            # -> raises: BASE_META_HOOK_NOT_IMPLEMENTED_ERROR — a layer decides what an instance is
```

*(To see an instance appear, a layer is needed; it is shown in the section Building a Layer on `base`, below.)*

---

## 🔬 From a Call to an Instance

```
Money(mixins=…)  ──►  Check  ──►  Profile  ──►  Plan  ──►  Class  ──►  Instance
```

| Phase        | What it does                                                                     | Never does                                  |
|--------------|----------------------------------------------------------------------------------|---------------------------------------------|
| **Check**    | Refuses a call that cannot be built: a bad switch, a bad `mixins`.               | Build anything.                             |
| **Profile**  | Asks the layer for the facts about the instance (atomic? mutable? default?).     | Decide them; that is the layer's job.       |
| **Plan**     | Puts the mixins into one order and collects slots, attributes and init hooks.    | Create a class.                             |
| **Class**    | Generates `MoneyInstance` once per combination and keeps it in the cache.        | Run for a combination it already has.       |
| **Instance** | Allocates the instance and calls its `__init__`.                                 | Know what the instance holds.               |

---

## 🛠️ Architecture & Package Structure

```
src/simplibs/base/
├── SimpleBase.py  SimpleBaseMetadata.py  InstanceBase.py  SimpleMixin.py   ◄── the classes of the root
├── metadata/                     ◄── the metaclass and everything it runs
│   ├── init_processors/          ◄── the names and the blueprint path
│   └── instance_builder/         ◄── building an instance
│       └── mixin_plan/           ◄── from mixins to a plan
├── mixin_definition/             ◄── the rules for writing a mixin
├── exceptions/                   ◄── the errors of the base family
└── protocols/                    ◄── shapes for annotations
```

Folders that start with an underscore (`_constants/`, `_validations/`, `_tools/`) are internal. The root of
the package exports the classes and the `exceptions` module; the shapes for annotations are imported from
`protocols`, and the steps of the metadata from their own folders.

```python
from simplibs.base import SimpleBase, SimpleMixin, SimpleBaseMetadata   # the classes
from simplibs.base.exceptions import SimpleDefinitionError              # the errors
from simplibs.base.protocols import SimpleClassLike                     # the shapes for annotations
```

---

## 🏢 Building a Layer on `base`

`base` creates no instance by itself. A *layer* (`simplibs-constant` and `simplibs-object` are two) gives it
three things, and this is a firm rule, because every layer stands on it:

| A layer provides                                                                                          | Why                                                          |
|-----------------------------------------------------------------------------------------------------------|--------------------------------------------------------------|
| a **core class** derived from `SimpleBase`, with `__core_class__ = True` and its own `__metadata_process__` | the root of the classes users write                          |
| a **metadata process** derived from `SimpleBaseMetadata`, implementing `build_profile` and `instance_base_class` | the two hooks that decide what an instance is           |
| an **instance base class** derived from `InstanceBase`, with a `__metadata__` and an `__init__` that calls `init_mixins()` | `meta` reads `__metadata__`; nothing else runs the mixins' initialization |

`init_mixins` belongs to the mixins: a layer does not override it, and whatever it has to initialize goes
into its own `__init__`, before or after the call of `self.init_mixins()`.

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
money._stamp                       # -> 'ready'
type(money).__name__               # -> 'MoneyInstance'
```

➡️ [README_BASE_SIMPLE_BASE](https://github.com/simplibs/simplibs-base/blob/main/docs/README_BASE_SIMPLE_BASE.md)

---

## 🏛️ `SimpleBase` and `SimpleBaseMetadata` — The declarative side

`SimpleBase` is the root of every declarative class and holds only markers; `SimpleBaseMetadata` is the
write-once record calculated for each of them, and it carries the hooks a layer implements. A marker is read
from a class's **own** `__dict__`, so it is never inherited.

| Class                | Description / Parameters                                                                                       |
|----------------------|----------------------------------------------------------------------------------------------------------------|
| `SimpleBase`         | The root of declarative classes; holds `__metadata__`, `__metadata_process__`, `__core_class__`, `__instantiable__`. |
| `SimpleBaseMetadata` | The metadata of one class: eight write-once fields and three hooks (`owner_class`; hooks: `build_profile(as_atom, mutable)`, `instance_base_class(profile)`, `_process_user_data()`). |

➡️ [README_BASE_SIMPLE_BASE](https://github.com/simplibs/simplibs-base/blob/main/docs/README_BASE_SIMPLE_BASE.md)

---

## 📇 `InstanceBase` — The root of every instance

The class every generated instance class stands on: the link to the metadata, the reserved names, an empty
hook for the mixins, copying and a readable `repr`. It has no `__init__` and no value; the layer adds both.

| Class          | Description / Parameters                                                                          |
|----------------|---------------------------------------------------------------------------------------------------|
| `InstanceBase` | The root of instance classes (`meta`, `init_mixins()`, `__reserved_names__`, `__repr__`, `__str__`, `copy` and `deepcopy`; plain `pickle` is refused). |

➡️ [README_BASE_INSTANCE_BASE](https://github.com/simplibs/simplibs-base/blob/main/docs/README_BASE_INSTANCE_BASE.md)

---

## 🧰 `SimpleMixin` — Writing a mixin

A mixin keeps no state of its own: it declares an empty `__slots__`, the slots it needs in `_state_slots`,
five flags that say where it fits and the types it accepts. The class is checked against eleven rules the
moment it is written.

| Name                      | Description / Parameters                                                                                      |
|---------------------------|---------------------------------------------------------------------------------------------------------------|
| `SimpleMixin`             | The base of mixins: `_state_slots`, the flags `_constant_only`, `_composite_only`, `_mutable_only`, `_immutable_only`, `_requires_unique_names`, `_allowed_types`, and the hooks `init_mixins(self)`, `contribute(blueprint, profile)` and `_mixin_carry_state(self, source, *, full, memo)`. |
| `verify_mixin_definition` | Checks the eleven rules of a mixin definition (`cls`, `root`).                                                   |

➡️ [README_BASE_MIXIN_DEFINITION](https://github.com/simplibs/simplibs-base/blob/main/docs/README_BASE_MIXIN_DEFINITION.md)

---

## 🎛️ `metadata/` — The metaclass

The metaclass calculates the metadata when a class is written, keeps class attributes write-once and turns
a call into the creation of an instance. It is thin on purpose: the work is done by the layer's metadata
process and by `create_instance`.

| Class        | Description / Parameters                                                                                          |
|--------------|-------------------------------------------------------------------------------------------------------------------|
| `SimpleMeta` | The metaclass of declarative classes (`__call__(*, mixins=(), as_atom=False, mutable=True)`; properties `meta`, `is_core_class`, `is_instantiable_class`). |

➡️ [README_BASE_SIMPLE_META](https://github.com/simplibs/simplibs-base/blob/main/docs/metadata/README_BASE_SIMPLE_META.md)

---

## 🔤 `metadata/init_processors/` — The names and the blueprint path

Run once, when a class is written. A class name must be a valid identifier, ASCII only, with no underscore;
a capital letter starts a word and a run of digits is a word of its own.

| Function                   | Description / Parameters                                                                       |
|----------------------------|------------------------------------------------------------------------------------------------|
| `create_names`             | Derives `name_tuple`, `name_snake` and `name_private` from the class name (`owner_class`).      |
| `split_class_name`         | Splits a PascalCase name into words after checking it (`class_name`).                           |
| `calculate_blueprint_path` | Writes the name with its non-core parents: `Euro(Price, Money)` (`cls`).                        |

➡️ [README_BASE_INIT_PROCESSORS](https://github.com/simplibs/simplibs-base/blob/main/docs/metadata/README_BASE_INIT_PROCESSORS.md)

---

## 🏗️ `metadata/instance_builder/` — Building an instance

The path of a call: checks, the profile, the instance class (once per combination, found again in the
cache) and the allocation of the instance. The order of the mixins is part of the cache key.

| Name                    | Description / Parameters                                                                          |
|-------------------------|---------------------------------------------------------------------------------------------------|
| `create_instance`       | The whole creation of an instance (`cls`; keyword-only: `mixins`, `as_atom`, `mutable=True`).      |
| `get_instance_class`    | Returns the class for a combination, creating it once (`cls`, `mixins`, `profile`, `factory`).    |
| `create_instance_class` | Creates the instance class (`MoneyInstance`) for one combination (`cls`, `mixins`, `profile`).    |
| `build_class_namespace` | Builds the namespace of the generated class (`class_name`, `plan`, `profile`).                    |
| `InstanceProfile`       | The facts about one instance (`is_atom`, `mutable`, `default=UNSET`, `names_unique=True`).        |

➡️ [README_BASE_INSTANCE_BUILDER](https://github.com/simplibs/simplibs-base/blob/main/docs/metadata/README_BASE_INSTANCE_BUILDER.md)

---

## 🗺️ `metadata/instance_builder/mixin_plan/` — From mixins to a plan

The mixins and their parents are put into one order (C3), checked against the profile and reduced to a plan:
the order, the slots, the attributes to add and the hooks to run. Most errors of `base` arise here.

| Name                    | Description / Parameters                                                              |
|-------------------------|---------------------------------------------------------------------------------------|
| `MixinPlan`             | The plan: `order`, `state_slots`, `contributions`, `init_hooks`.                      |
| `EMPTY_MIXIN_PLAN`      | The plan for an instance without mixins.                                              |
| `resolve_mixins`        | Builds the plan (`cls`, `mixins`, `profile`, `base_class`).                           |
| `validate_mixins_input` | Checks the `mixins` argument (`cls`, `mixins`).                                       |
| `build_init_chain`      | Combines the init hooks into one method (`init_hooks`).                               |
| `linearize_mixins`      | Puts the mixins and their parents into one order (`cls`, `mixins`).                   |
| `check_requirements`    | Checks the flags and `_allowed_types` against the profile (`cls`, `order`, `profile`). |
| `check_reserved_names`  | Checks that no mixin uses a reserved name (`cls`, `order`, `reserved`).               |
| `collect_state_slots`   | Collects the slots of all mixins (`cls`, `order`, `base_class`).                      |
| `collect_contributions` | Collects the attributes of all mixins (`cls`, `order`, `profile`, `reserved`, `base_class`). |

➡️ [README_BASE_MIXIN_PLAN](https://github.com/simplibs/simplibs-base/blob/main/docs/metadata/README_BASE_MIXIN_PLAN.md)

---

## 🪞 `protocols/` — Shapes for annotations

Names for "something shaped like a class, an instance, a metadata or a mixin", so a signature can say what
a value must offer without importing the class. Every protocol is `@runtime_checkable`, and the check proves
that the names exist, not their types.

| Name                         | Description                                                           |
|------------------------------|-----------------------------------------------------------------------|
| `SimpleBaseProtocol`         | A declarative class: `__metadata__`, `meta`, callable.                |
| `SimpleClassLike`            | Alias of `SimpleBaseProtocol`; the annotation of a class parameter.   |
| `SimpleClassType`            | Alias of `SimpleBaseProtocol`; the same shape seen from the layer above. |
| `InstanceBaseProtocol`       | An instance: markers, `init_mixins()`, `meta`.                        |
| `SimpleInstanceBaseProtocol` | The markers of a generated class: `__is_constant__`, `__is_mutable__`, `__mixins__`. |
| `SimpleMetaProtocol`         | What a class made by `SimpleMeta` offers.                             |
| `SimpleBaseMetadataProtocol` | The eight fields and three hooks of the metadata.                     |
| `SimpleMetadataLike`         | Alias of `SimpleBaseMetadataProtocol`; the annotation of a metadata parameter. |
| `SimpleMixinProtocol`        | The declaration points of a mixin.                                    |
| `SimpleMixinLike`            | Alias of `SimpleMixinProtocol`; the annotation of a mixin parameter.  |
| `MixinsTuple`                | `tuple[SimpleMixinLike, ...]` (module `alias_typings`).               |
| `NamesTuple`                 | `tuple[str, ...]` (module `alias_typings`).                           |
| `NamesSet`                   | `set[str]` (module `alias_typings`).                                  |

➡️ [README_BASE_PROTOCOLS](https://github.com/simplibs/simplibs-base/blob/main/docs/README_BASE_PROTOCOLS.md)

---

## ⚠️ Exceptions

The library defines four classes of its own, and every error of `base` is a structured
[`simplibs.exception`](https://pypi.org/project/simplibs-exception/) card of one of them; the names start
with `BASE_`. The four classes say **when** an error arose: `SimpleBaseError` is the common root of the
base family, `SimpleDefinitionError` is raised when a class is written, `SimpleInitializationError`
when an instance is created, and `SimpleRuntimeError` is defined for the libraries built on `base` (`base`
raises it only when an instance is pickled). The 41 errors below are 21 `SimpleDefinitionError`, 19
`SimpleInitializationError` and 1 `SimpleRuntimeError`.

| Error name | Class | Wraps | Raised when |
|---|---|---|---|
| `BASE_META_FIELD_ALREADY_SET_ERROR` | `SimpleDefinitionError` | `AttributeError` | A field that already holds a value is written again. |
| `BASE_META_HOOK_NOT_IMPLEMENTED_ERROR` | `SimpleInitializationError` | `TypeError` | The layer has not implemented the hook that was called. |
| `BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR` | `SimpleDefinitionError` | `TypeError` | The mixin has no `__slots__ = ()` in its own body. |
| `BASE_MIXIN_DEFINITION_FOREIGN_BASE_ERROR` | `SimpleDefinitionError` | `TypeError` | A base of the mixin does not derive from `SimpleMixin`. |
| `BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `_state_slots` is not a tuple of unique identifiers. |
| `BASE_MIXIN_DEFINITION_FORBIDDEN_SLOT_NAMES_ERROR` | `SimpleDefinitionError` | `TypeError` | `_state_slots` holds a reserved name. |
| `BASE_MIXIN_DEFINITION_FORBIDDEN_ATTRIBUTES_ERROR` | `SimpleDefinitionError` | `TypeError` | The mixin defines a reserved name as an attribute. |
| `BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR` | `SimpleDefinitionError` | `TypeError` | A restriction flag is not a `bool`. |
| `BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `_allowed_types` is not `UNSET`, a type, a non-empty tuple or a union. |
| `BASE_MIXIN_DEFINITION_SUPER_IN_INIT_MIXINS_ERROR` | `SimpleDefinitionError` | `TypeError` | `init_mixins` calls `super()`. |
| `BASE_MIXIN_DEFINITION_CONTRIBUTE_INVALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `contribute` is not a `staticmethod`. |
| `BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `init_mixins` is not a plain function. |
| `BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR` | `SimpleDefinitionError` | `TypeError` | Two flags that exclude each other are both `True`. |
| `BASE_MIXIN_DEFINITION_CARRY_STATE_INVALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `_mixin_carry_state` is not a plain function. |
| `BASE_MIXIN_DEFINITION_CARRY_STATE_SUPER_CALL_ERROR` | `SimpleDefinitionError` | `TypeError` | `_mixin_carry_state` calls `super()`. |
| `BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR` | `SimpleDefinitionError` | `ValueError` | The name is not a valid Python identifier. |
| `BASE_NAMES_CLASS_NAME_NOT_ASCII_ERROR` | `SimpleDefinitionError` | `ValueError` | The name has a non-ASCII character. |
| `BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR` | `SimpleDefinitionError` | `ValueError` | The name contains an underscore. |
| `BASE_META_ATTRIBUTE_ALREADY_SET_ERROR` | `SimpleDefinitionError` | `AttributeError` | A class attribute that is already set is written again. |
| `BASE_META_PROCESS_NOT_SET_ERROR` | `SimpleDefinitionError` | `TypeError` | A class uses `SimpleMeta` and has no `__metadata_process__`. |
| `BASE_META_RESERVED_ATTRIBUTE_ERROR` | `SimpleDefinitionError` | `AttributeError` | A declarative class defines a name the library keeps for itself. |
| `BASE_META_ATTRIBUTE_DELETE_ERROR` | `SimpleDefinitionError` | `AttributeError` | A class attribute is deleted. |
| `BASE_INSTANCE_NOT_PICKLABLE_ERROR` | `SimpleRuntimeError` | `TypeError` | An instance is pickled and nothing makes it picklable. |
| `BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR` | `SimpleInitializationError` | `TypeError` | The class that was called is a core class or a runtime class. |
| `BASE_INSTANCE_PARAM_NOT_BOOL_ERROR` | `SimpleInitializationError` | `TypeError` | `as_atom` or `mutable` is not a `bool`. |
| `BASE_MIXINS_NOT_TUPLE_ERROR` | `SimpleInitializationError` | `TypeError` | `mixins` is not a tuple. |
| `BASE_MIXINS_MIXIN_NOT_CLASS_ERROR` | `SimpleInitializationError` | `TypeError` | An item of `mixins` is not a class. |
| `BASE_MIXINS_MIXIN_NOT_SIMPLE_MIXIN_ERROR` | `SimpleInitializationError` | `TypeError` | An item does not derive from `SimpleMixin`. |
| `BASE_MIXINS_DUPLICATED_ERROR` | `SimpleInitializationError` | `TypeError` | A mixin is listed twice. |
| `BASE_MIXINS_ORDER_INCONSISTENT_ERROR` | `SimpleInitializationError` | `TypeError` | A mixin is listed before one of its subclasses. |
| `BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR` | `SimpleInitializationError` | `TypeError` | A `_constant_only` mixin is used on a composite instance. |
| `BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR` | `SimpleInitializationError` | `TypeError` | A `_composite_only` mixin is used on an atomic instance. |
| `BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR` | `SimpleInitializationError` | `TypeError` | A `_mutable_only` mixin is used on an immutable instance. |
| `BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR` | `SimpleInitializationError` | `TypeError` | An `_immutable_only` mixin is used on a mutable instance. |
| `BASE_MIXINS_UNIQUE_NAMES_REQUIRED_ERROR` | `SimpleInitializationError` | `TypeError` | A `_requires_unique_names` mixin is used where the names are not unique. |
| `BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR` | `SimpleInitializationError` | `TypeError` | The default value is not of a type in `_allowed_types`. |
| `BASE_MIXINS_RESERVED_NAMES_ERROR` | `SimpleInitializationError` | `TypeError` | A mixin, or its contribution, uses a reserved name. |
| `BASE_MIXINS_SLOT_COLLISION_ERROR` | `SimpleInitializationError` | `TypeError` | Two mixins declare the same state slot. |
| `BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR` | `SimpleInitializationError` | `TypeError` | A mixin declares a slot the base class chain already has. |
| `BASE_MIXINS_CONTRIBUTION_NOT_DICT_ERROR` | `SimpleInitializationError` | `TypeError` | `contribute` returns something other than a dict. |
| `BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR` | `SimpleInitializationError` | `TypeError` | A contributed name is already held by another mixin or the base class. |

Each helper README ends with the errors of its own package.

➡️ [README_BASE_EXCEPTIONS](https://github.com/simplibs/simplibs-base/blob/main/docs/README_BASE_EXCEPTIONS.md)

---

## 🔗 Related libraries

* **[`simplibs-constant`](https://pypi.org/project/simplibs-constant/)** — the layer built on `base` that makes atomic instances (`as_atom=True`).
* **[`simplibs-object`](https://pypi.org/project/simplibs-object/)** — the layer built on `base` that makes composite objects.
* **[`simplibs-mixins`](https://pypi.org/project/simplibs-mixins/)** — ready-made mixins written with the declarations of `SimpleMixin`.
* **[`simplibs-exception`](https://pypi.org/project/simplibs-exception/)** — the structured error cards (`SimpleError`, the base of `SimpleBaseError`).
* **[`simplibs-sentinels`](https://pypi.org/project/simplibs-sentinels/)** — `UNSET`, the value of a metadata field that has not been written yet.

---

## ☯️ About simplibs

All libraries in the **simplibs** (Simple Libraries) ecosystem share a common
engineering philosophy:

* **Dyslexia-friendly:**
We actively minimize cognitive load. Code is atomized into small, self-contained units,
files are named directly after the logical task they perform, and explanations describe
*why* something is designed, not just *what* it is.
* **Programmer's Zen:**
Nothing should be missing, and nothing should be superfluous. We value clean execution
paths and robust, understandable code architectures over rushed, messy feature sets.
* **Defensive Style:**
We actively anticipate edge cases and failure modes so that only safe operational paths
remain. Our code is built to degrade gracefully rather than crash unexpectedly.
* **Minimalism:**
Find the most direct path to the goal in as few operational steps as possible without
taking shortcuts on safety, readability, or completeness.
* **Code as Craft:**
Code should be pleasant to look at, readable at a glance, and evoke structural harmony.
We treat software engineering as a precision trade.

---

### 🤝 Contributing & Community

This is an **open-source project** built with love and care. We strongly believe in
community collaboration and welcome any feedback, bug reports, or feature ideas!

* **Want to contribute?** Feel free to open an Issue or submit a Pull Request.
* **Want to get in touch?** If you'd like to discuss the project further, collaborate,
  or just say hello, feel free to open a GitHub Issue or start a Discussion.

---

### 📝 License

This library is released under the **MIT License**. Build great things!

---
