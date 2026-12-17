# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [1.0.0] - 2026-12-17

The first stable release.

### ✨ Added

* Copying: `copy.copy` and `copy.deepcopy` give an instance with its own inner instances; the optional mixin hook `_mixin_carry_state(self, source, *, full, memo)` carries the state of a mixin over, parents first
* A `__repr__`, `__str__`, `__copy__`, `__deepcopy__` or `__reduce__` written in a declarative class takes precedence over the library's
* Error names: `BASE_META_RESERVED_ATTRIBUTE_ERROR`, `BASE_META_ATTRIBUTE_DELETE_ERROR`, `BASE_INSTANCE_NOT_PICKLABLE_ERROR`, `BASE_MIXIN_DEFINITION_CARRY_STATE_INVALID_ERROR`, `BASE_MIXIN_DEFINITION_CARRY_STATE_SUPER_CALL_ERROR`

### 🔄 Changed

* ⚠️ **Breaking:** a class made by `SimpleMeta` without `__slots__` gets an empty one, so instances have no `__dict__`; declare `__slots__ = ("__dict__",)` where one is needed, for example for `functools.cached_property`
* ⚠️ **Breaking:** a declarative class that defines a reserved name (such as `__init__`, `meta` or `init_mixins`) is refused
* ⚠️ **Breaking:** a class attribute of a declarative class cannot be deleted
* ⚠️ **Breaking:** plain `pickle` of an instance raises `BASE_INSTANCE_NOT_PICKLABLE_ERROR`
* ⚠️ **Breaking:** the names `_clone`, `_copy_values` and `_carry_state` are reserved, so a mixin may not define them
* With a layer that implements `_copy_values`, a copy no longer takes over the state of a mixin by itself; a mixin without `_mixin_carry_state` gets the state that `init_mixins` gives
* Error cards with a one-line problem pass it as a string
* A layer copies the values of its instances in `_copy_values`; for a layer that does not implement it (the 0.1.0 releases of `constant` and `object`), a copy keeps behaving as the default copy of Python
* `Development Status` is `5 - Production/Stable`

---

## [0.1.0] - 2026-12-12

### ✨ Added

#### Root classes

* `SimpleBase` — the root of declarative classes; holds only the markers `__metadata__`, `__metadata_process__`, `__core_class__` and `__instantiable__`
* `SimpleBaseMetadata(owner_class)` — the write-once metadata of one class (eight fields: names, blueprint path, node names, cache of instance classes) and the hooks of a layer: `build_profile(as_atom, mutable)`, `instance_base_class(profile)`, `_process_user_data()`
* `InstanceBase` — the root of every generated instance class: `meta`, `init_mixins()`, `__reserved_names__`, `__repr__`, `__str__`
* `SimpleMixin` — the base of mixins: `_state_slots`, the flags `_constant_only`, `_composite_only`, `_mutable_only`, `_immutable_only`, `_requires_unique_names`, `_allowed_types`, and the hooks `init_mixins(self)` and `contribute(blueprint, profile)`; checked against eight rules when a mixin class is written

#### `metadata/`

* `SimpleMeta` — the metaclass of declarative classes: calculates the metadata when a class is written, keeps class attributes write-once and turns `__call__(*, mixins=(), as_atom=False, mutable=True)` into the creation of an instance; properties `meta`, `is_core_class`, `is_instantiable_class`

#### `metadata/init_processors/`

* `create_names(owner_class)` — derives `name_tuple`, `name_snake` and `name_private` from the class name
* `split_class_name(class_name)` — splits a PascalCase class name into words after checking it (identifier, ASCII, no underscore)
* `calculate_blueprint_path(cls)` — writes the name with its non-core parents, such as `Euro(Price, Money)`

#### `metadata/instance_builder/`

* `create_instance(cls, *, mixins, as_atom, mutable=True)` — the whole creation of an instance: the checks, the profile, the cached instance class and the allocation
* `get_instance_class(cls, mixins, profile, factory)` — returns the instance class for a combination from the cache, creating it once (thread-safe)
* `create_instance_class(cls, mixins, profile)` — creates the instance class for one combination, with the mixins in front of the base class
* `build_class_namespace(class_name, plan, profile)` — builds the namespace of the generated class: markers, slots, the combined `init_mixins` and the contributions
* `InstanceProfile(is_atom, mutable, default=UNSET, names_unique=True)` — the facts about one instance that the mixin checks need; a frozen dataclass

#### `metadata/instance_builder/mixin_plan/`

* `MixinPlan` — the plan of the mixins of one instance: `order`, `state_slots`, `contributions`, `init_hooks`
* `EMPTY_MIXIN_PLAN` — the plan for an instance without mixins
* `resolve_mixins(cls, mixins, profile, base_class)` — resolves the mixins into a `MixinPlan`
* `validate_mixins_input(cls, mixins)` — checks the `mixins` argument and every mixin in it
* `build_init_chain(init_hooks)` — combines the init hooks into one `init_mixins` method, parents first
* `linearize_mixins(cls, mixins)` — puts the mixins and their parents into one order (C3)
* `check_requirements(cls, order, profile)` — checks the restriction flags and `_allowed_types` against the profile
* `check_reserved_names(cls, order, reserved)` — checks that no mixin uses a reserved name
* `collect_state_slots(cls, order, base_class)` — collects the state slots of all mixins
* `collect_contributions(cls, order, profile, reserved, base_class)` — collects the attributes contributed by all mixins

#### `mixin_definition/`

* `verify_mixin_definition(cls, root)` — checks the ten rules of a mixin definition; called by `SimpleMixin` for every subclass

#### `protocols/`

* `SimpleBaseProtocol` — A declarative class: `__metadata__`, `meta`, callable
* `SimpleClassLike` — Alias of `SimpleBaseProtocol`; the annotation of a class parameter
* `SimpleClassType` — Alias of `SimpleBaseProtocol`; the same shape seen from the layer above
* `InstanceBaseProtocol` — An instance: markers, `init_mixins()`, `meta`
* `SimpleInstanceBaseProtocol` — The markers of a generated class: `__is_constant__`, `__is_mutable__`, `__mixins__`
* `SimpleMetaProtocol` — What a class made by `SimpleMeta` offers
* `SimpleBaseMetadataProtocol` — The eight fields and three hooks of the metadata
* `SimpleMetadataLike` — Alias of `SimpleBaseMetadataProtocol`; the annotation of a metadata parameter
* `SimpleMixinProtocol` — The declaration points of a mixin
* `SimpleMixinLike` — Alias of `SimpleMixinProtocol`; the annotation of a mixin parameter
* `MixinsTuple` — `tuple[SimpleMixinLike, ...]` (module `alias_typings`)
* `NamesTuple` — `tuple[str, ...]` (module `alias_typings`)
* `NamesSet` — `set[str]` (module `alias_typings`)

#### Exceptions

* The library defines four classes of its own: `SimpleBaseError` (the common root of the base family, derived from `SimpleError`), `SimpleDefinitionError` (raised when a class is written), `SimpleInitializationError` (raised when an instance is created) and `SimpleRuntimeError` (defined for the libraries built on `base`; `base` raises none of it)
* Error names: `BASE_META_FIELD_ALREADY_SET_ERROR`, `BASE_META_HOOK_NOT_IMPLEMENTED_ERROR`, `BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR`, `BASE_MIXIN_DEFINITION_FOREIGN_BASE_ERROR`, `BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR`, `BASE_MIXIN_DEFINITION_FORBIDDEN_SLOT_NAMES_ERROR`, `BASE_MIXIN_DEFINITION_FORBIDDEN_ATTRIBUTES_ERROR`, `BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR`, `BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR`, `BASE_MIXIN_DEFINITION_SUPER_IN_INIT_MIXINS_ERROR`, `BASE_MIXIN_DEFINITION_CONTRIBUTE_INVALID_ERROR`, `BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR`, `BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR`, `BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR`, `BASE_NAMES_CLASS_NAME_NOT_ASCII_ERROR`, `BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR`, `BASE_META_ATTRIBUTE_ALREADY_SET_ERROR`, `BASE_META_PROCESS_NOT_SET_ERROR`, `BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR`, `BASE_INSTANCE_PARAM_NOT_BOOL_ERROR`, `BASE_MIXINS_NOT_TUPLE_ERROR`, `BASE_MIXINS_MIXIN_NOT_CLASS_ERROR`, `BASE_MIXINS_MIXIN_NOT_SIMPLE_MIXIN_ERROR`, `BASE_MIXINS_DUPLICATED_ERROR`, `BASE_MIXINS_ORDER_INCONSISTENT_ERROR`, `BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR`, `BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR`, `BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR`, `BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR`, `BASE_MIXINS_UNIQUE_NAMES_REQUIRED_ERROR`, `BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR`, `BASE_MIXINS_RESERVED_NAMES_ERROR`, `BASE_MIXINS_SLOT_COLLISION_ERROR`, `BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR`, `BASE_MIXINS_CONTRIBUTION_NOT_DICT_ERROR`, `BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR`

#### Typing

* `py.typed` marker — the package ships its type information (declared in `package-data`, so it is part of the built wheel)

#### Documentation

* Main `README.md` with a quick start in four levels, the package structure, a quick reference and the table of error names
* Detailed references in `docs/`: `README_BASE_SIMPLE_BASE` (the declarative classes and the metadata), `README_BASE_INSTANCE_BASE` (the root of instances), `README_BASE_MIXIN_DEFINITION` (writing a mixin), `README_BASE_EXCEPTIONS` (the error classes), `README_BASE_PROTOCOLS` (the shapes for annotations), and in `docs/metadata/`: `README_BASE_SIMPLE_META` (the metaclass), `README_BASE_INIT_PROCESSORS` (names and blueprint path), `README_BASE_INSTANCE_BUILDER` (building an instance), `README_BASE_MIXIN_PLAN` (from mixins to a plan)

#### Tests & CI

* Test suite with 100 % coverage
* GitHub Actions workflow (`.github/workflows/tests.yml`) running the test suite with coverage on Linux, Windows and macOS with Python 3.11, 3.12, 3.13 and 3.14, and a `tests` badge in the README
* `dev` extra: `pytest>=9.0` and `pytest-cov>=5.0`

#### Dependencies

* `simplibs-exception` (1.2.0 or newer) — the structured error cards (`SimpleError`, the base of `SimpleBaseError`)
* `simplibs-sentinels` — `UNSET`, the value of a metadata field that has not been written yet

---

## Legend

* 🔄 **Changed** — modifications to existing functionality
* ✨ **Added** — new features and components
* 🐛 **Fixed** — bug fixes
* 📋 **Improved** — enhancements to existing features
* ⚠️ **Deprecated** — deprecated functionality (not used yet in this project)
* 🗑️ **Removed** — removed functionality (not used yet in this project)
