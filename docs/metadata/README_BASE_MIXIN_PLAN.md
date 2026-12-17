# 🗺️ `base/metadata/instance_builder/mixin_plan` — From Mixins to a Plan

**Turns the tuple of mixins passed to a declarative class into one plan: the order, the slots, the
attributes to add and the hooks to run.**

When a declarative class is called with `mixins=(...)`, the engine first checks the argument, then
resolves the mixins, with their parents, into a [`MixinPlan`](#mixinplan), and only then builds the
instance class from that plan. This package is that middle part. It is where most of the errors of `base`
arise: sixteen of the thirty-three.

```python
from simplibs.base.metadata.instance_builder.mixin_plan import (
    MixinPlan,
    EMPTY_MIXIN_PLAN,
    resolve_mixins,
    validate_mixins_input,
    build_init_chain,
)
```

The examples below build on one small setup: a layer (as in
[A note on what a layer provides](../README_BASE_SIMPLE_BASE.md#a-note-on-what-a-layer-provides)) and two
mixins, `Logged` and `Tagged`, where `Tagged` derives from `Logged`.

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

class Logged(SimpleMixin):
    __slots__ = ()
    _state_slots = ("_log",)

    def init_mixins(self):
        self._log = ["logged"]

class Tagged(Logged):
    __slots__ = ()
    _state_slots = ("_tag",)

    def init_mixins(self):
        self._tag = "tagged"
        self._log.append("tagged")

    @staticmethod
    def contribute(blueprint, profile):
        return {"kind": f"{blueprint.__name__}-{'atom' if profile.is_atom else 'composite'}"}

profile = InstanceProfile(False, True)
base_class = Money.meta.instance_base_class(profile)
```

---

## A note on the order

The mixins and their parents are put into **one order** by the C3 linearization, the same rule Python
uses for the MRO of a class. The order you list the mixins in is a priority: an earlier mixin wins over a
later one, and all mixins win over the instance base class, because the generated class is made as
`type(name, (*mixins, base_class), ...)`. A mixin may never stand before one of its own subclasses; that
is the one order Python cannot make, and it is refused.

## A note on the fast path

`validate_mixins_input` is called for every instance. It first runs a few plain conditions, and only if
one of them fails does it call the individual checks that build an error. A correct call therefore pays
for the conditions only.

## A note on what runs when

For an instance with mixins, the steps run in this order, and the first error stops the whole call:

1. the argument is checked (`validate_mixins_input`);
2. the mixins are put into one order (`linearize_mixins`);
3. the flags and `_allowed_types` are checked against the profile (`check_requirements`);
4. no mixin uses a reserved name (`check_reserved_names`);
5. the slots are collected (`collect_state_slots`);
6. the contributions are collected (`collect_contributions`);
7. the init hooks are collected, parents first, and combined (`build_init_chain`).

An instance **without** mixins skips steps 2 to 7 and gets the ready plan `EMPTY_MIXIN_PLAN`.

---

## 🧭 Table of Contents

* [`MixinPlan`](#mixinplan)
* [`EMPTY_MIXIN_PLAN`](#empty_mixin_plan)
* [`resolve_mixins`](#resolve_mixins)
* [`validate_mixins_input`](#validate_mixins_input)
* [`build_init_chain`](#build_init_chain)
* [`linearize_mixins`](#linearize_mixins)
* [`check_requirements`](#check_requirements)
* [`check_reserved_names`](#check_reserved_names)
* [`collect_state_slots`](#collect_state_slots)
* [`collect_contributions`](#collect_contributions)
* [Quick reference — all 10 items](#quick-reference--all-10-items)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-metadatainstance_buildermixin_plan--from-mixins-to-a-plan)

---

### `MixinPlan`

What the mixins of one instance add up to; a frozen dataclass.

**Fields:**
* `order` (*tuple*): The mixins and their parents in priority order.
* `state_slots` (*tuple*): The slot names for the `__slots__` of the instance class.
* `contributions` (*dict*): The attributes the mixins contribute, by name.
* `init_hooks` (*tuple*): The `init_mixins` functions, in the order they run.

**Example usage:**
```python
plan = resolve_mixins(Money, (Tagged,), profile, base_class)

[mixin.__name__ for mixin in plan.order]       # -> ['Tagged', 'Logged']
plan.state_slots                               # -> ('_tag', '_log')
plan.contributions                             # -> {'kind': 'Money-composite'}
len(plan.init_hooks)                           # -> 2
```

<details>
<summary>🔍 Under the hood</summary>

```python
@dataclass(frozen=True, slots=True)
class MixinPlan:
    """What the mixins of one instance add up to.

    Attributes:
        order: The mixins and their parents in priority order.
        state_slots: The slot names for the `__slots__` of the instance class.
        contributions: The attributes the mixins contribute, by name.
        init_hooks: The `init_mixins` functions in the order they run.
    """

    order: tuple
    state_slots: tuple
    contributions: dict
    init_hooks: tuple
```

</details>

💡 `order` and `init_hooks` run in opposite directions: the order puts the child first (it wins), the hooks
run the parent first (it sets up what the child may use).

[▲ Back to top](#-table-of-contents)

---

### `EMPTY_MIXIN_PLAN`

The plan for an instance without mixins: no order, no slots, no contributions, no hooks.

**Example usage:**
```python
resolve_mixins(Money, (), profile, base_class) is EMPTY_MIXIN_PLAN      # -> True
```

<details>
<summary>🔍 Under the hood</summary>

```python
EMPTY_MIXIN_PLAN: Final = MixinPlan(
    order=(),
    state_slots=(),
    contributions={},
    init_hooks=(),
)
"""The plan for an instance without mixins."""
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `resolve_mixins`

Resolves the mixins of one instance into a [`MixinPlan`](#mixinplan).

**Parameters:**
* `cls` (*type*): The declarative class.
* `mixins` (*tuple*): The mixins as the caller listed them.
* `profile` (*InstanceProfile*): The profile of the instance.
* `base_class` (*type*): The base class of the instance.

**Returns:** (*MixinPlan*) The plan; `EMPTY_MIXIN_PLAN` when there are no mixins.

**Raises:** `SimpleInitializationError`, from any of the steps below.

**Example usage:**
```python
plan = resolve_mixins(Money, (Tagged,), profile, base_class)
plan.state_slots                               # -> ('_tag', '_log')
```

<details>
<summary>🔍 Under the hood</summary>

```python
def resolve_mixins(
    cls,
    mixins: tuple,
    profile,
    base_class: type,
) -> MixinPlan:
    """Resolve the mixins of one instance into a `MixinPlan`.

    Args:
        cls: The declarative class.
        mixins: The mixins as the caller listed them.
        profile: The `InstanceProfile` of the instance.
        base_class: The base class of the instance.

    Returns:
        The plan: order, state slots, contributions and init hooks; `EMPTY_MIXIN_PLAN` when
        there are no mixins.
    """

    # 1. No mixins: nothing to resolve
    if not mixins:
        return EMPTY_MIXIN_PLAN

    # 2. The names the instance base class reserves
    reserved = base_class.__reserved_names__

    # 3. Put the mixins, with their parents, into one order
    order = linearize_mixins(cls, mixins)

    # 4. Check the flags of every mixin against the profile
    check_requirements(cls, order, profile)

    # 5. Check that no mixin uses a reserved name
    check_reserved_names(cls, order, reserved)

    # 6. Collect slots, contributions and hooks into the plan
    return MixinPlan(
        order=order,
        state_slots=collect_state_slots(cls, order, base_class),
        contributions=collect_contributions(cls, order, profile, reserved, base_class),
        init_hooks=tuple(
            mixin.__dict__["init_mixins"]
            for mixin in reversed(order)
            if "init_mixins" in mixin.__dict__
        ),
    )
```

</details>

💡 The init hooks are taken from the **own** `__dict__` of each mixin, so a mixin that does not define
`init_mixins` itself adds no hook, and the hook of its parent is not run twice.

[▲ Back to top](#-table-of-contents)

---

### `validate_mixins_input`

Checks the `mixins` argument and every mixin in it.

**Parameters:**
* `cls` (*type*): The declarative class that was called.
* `mixins` (*tuple*): The value passed as `mixins`.

**Raises:** `SimpleInitializationError` when `mixins` is not a tuple, an item is not a class, an item
does not derive from `SimpleMixin`, or a mixin is listed twice.

**Example usage:**
```python
validate_mixins_input(Money, (Tagged,))         # -> None
validate_mixins_input(Money, [Tagged])          # raises BASE_MIXINS_NOT_TUPLE_ERROR
validate_mixins_input(Money, (Tagged, Tagged))  # raises BASE_MIXINS_DUPLICATED_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
def validate_mixins_input(
    cls,
    mixins,
) -> None:
    """Check the `mixins` argument and every mixin in it.

    Args:
        cls: The declarative class that was called.
        mixins: The value passed as `mixins`.
    """

    # 1. Fast path: plain conditions; the validations run only when one failed
    if (
        not isinstance(mixins, tuple)
        or any(
            not isinstance(mixin, type) or not issubclass(mixin, SimpleMixin)
            for mixin in mixins
        )
        or len(set(mixins)) != len(mixins)
    ):
        # 2. The argument is a tuple
        validate_mixins_is_tuple(cls, mixins)

        # 3. Every item is a class derived from SimpleMixin
        for mixin in mixins:
            validate_mixin_is_class(cls, mixin)
            validate_mixin_is_simple_base_subclass(cls, mixin)

        # 4. No mixin is listed twice
        validate_mixins_are_unique(cls, mixins)
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `build_init_chain`

Combines the init hooks of the mixins into one `init_mixins` method.

**Parameters:**
* `init_hooks` (*tuple*): The `init_mixins` functions, in the order they are to run.

**Returns:** (*Callable*) A function that takes `self` and runs every hook on it.

**Example usage:**
```python
instance = Money(mixins=(Tagged,))
instance._log                                  # -> ['logged', 'tagged']
```

<details>
<summary>🔍 Under the hood</summary>

```python
def build_init_chain(
    init_hooks: tuple,
):
    """Combine the init hooks of the mixins into one `init_mixins` method.

    Args:
        init_hooks: The `init_mixins` functions, in the order they are to run.

    Returns:
        A function that takes `self` and runs every hook on it.
    """

    # 1. The combined method; it closes over the hooks
    def combined_init_mixins(self):
        for init_hook in init_hooks:
            init_hook(self)

    # 2. The method
    return combined_init_mixins
```

</details>

💡 The generated class gets this function as its `init_mixins`, so the layer's `__init__` calls one
method, however many mixins there are.

[▲ Back to top](#-table-of-contents)

---

### `linearize_mixins`

Puts the mixins and their parents into one order.

**Parameters:**
* `cls` (*type*): The declarative class, for the error message.
* `mixins` (*tuple*): The mixins as the caller listed them.

**Returns:** (*tuple*) The classes in priority order, without `object` and `SimpleMixin`.

**Raises:** `SimpleInitializationError` (`BASE_MIXINS_ORDER_INCONSISTENT_ERROR`) when a mixin is listed
before one of its own subclasses.

**Example usage:**
```python
from simplibs.base.metadata.instance_builder.mixin_plan._tools import linearize_mixins

class Plain(SimpleMixin):
    __slots__ = ()

class Left(Plain):
    __slots__ = ()

class Right(Plain):
    __slots__ = ()

[m.__name__ for m in linearize_mixins(Money, (Left, Right))]     # -> ['Left', 'Right', 'Plain']
[m.__name__ for m in linearize_mixins(Money, (Right, Left))]     # -> ['Right', 'Left', 'Plain']
linearize_mixins(Money, (Plain, Left))                           # raises BASE_MIXINS_ORDER_INCONSISTENT_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
def linearize_mixins(
    cls,
    mixins: tuple,
) -> tuple:
    """Put the mixins and their parents into one order (C3 linearization).

    Args:
        cls: The declarative class, for the error message.
        mixins: The mixins as the caller listed them.

    Returns:
        The classes in priority order, without `object` and `SimpleMixin`.
    """

    # 1. One sequence per mixin (its MRO), and the listed order itself
    sequences = [list(mixin.__mro__) for mixin in mixins]
    sequences.append(list(mixins))
    result = []

    # 2. Repeat until every sequence is used up
    while True:
        # 2.1 Drop the sequences that are empty
        sequences = [sequence for sequence in sequences if sequence]
        if not sequences:
            break

        # 2.2 The first head that is in no tail of another sequence
        for sequence in sequences:
            candidate = sequence[0]
            if not any(candidate in other[1:] for other in sequences):
                break
        else:
            raise_mixin_order_inconsistent(cls, mixins)

        # 2.3 Take it, and remove it from the heads
        result.append(candidate)
        for sequence in sequences:
            if sequence[0] is candidate:
                del sequence[0]

    # 3. Leave out `object` and `SimpleMixin`, which add nothing
    return tuple(
        item for item in result
        if item is not object and item is not SimpleMixin
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `check_requirements`

Checks the restriction flags and `_allowed_types` of every mixin against the profile.

**Parameters:**
* `cls` (*type*): The declarative class, for the error message.
* `order` (*tuple*): The mixins in priority order.
* `profile` (*InstanceProfile*): The profile of the instance.

**Raises:** `SimpleInitializationError`, one error for each flag and one for the type of the default.

**Example usage:**
```python
from simplibs.base.metadata.instance_builder.mixin_plan._tools import check_requirements

class OnlyAtoms(SimpleMixin):
    __slots__ = ()
    _constant_only = True

check_requirements(Money, (OnlyAtoms,), InstanceProfile(True, True))     # -> None
check_requirements(Money, (OnlyAtoms,), InstanceProfile(False, True))    # raises BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
def check_requirements(
    cls,
    order: tuple,
    profile,
) -> None:
    """Check the restriction flags and `_allowed_types` of every mixin against the profile.

    Args:
        cls: The declarative class, for the error message.
        order: The mixins in priority order.
        profile: The `InstanceProfile` of the instance.
    """

    # 1. Every mixin in the plan
    for mixin in order:
        # 1.1 A mixin for atoms only, on a composite
        if mixin._constant_only and not profile.is_atom:
            raise_mixin_not_allowed_for_composite(cls, mixin)

        # 1.2 A mixin for composites only, on an atom
        if mixin._composite_only and profile.is_atom:
            raise_mixin_not_allowed_for_constant(cls, mixin)

        # 1.3 A mixin for mutable instances only, on an immutable one
        if mixin._mutable_only and not profile.mutable:
            raise_mixin_not_allowed_for_immutable(cls, mixin)

        # 1.4 A mixin for immutable instances only, on a mutable one
        if mixin._immutable_only and profile.mutable:
            raise_mixin_not_allowed_for_mutable(cls, mixin)

        # 1.5 A mixin that needs unique node names, where they are not
        if mixin._requires_unique_names and not profile.names_unique:
            raise_mixin_requires_unique_names(cls, mixin)

        # 1.6 A mixin that supports certain default types, with another type
        if (
            mixin._allowed_types is not UNSET
            and not isinstance(profile.default, mixin._allowed_types)
        ):
            raise_mixin_not_support_default_value_type(cls, mixin, profile)
```

</details>

💡 The flags are read one by one and not in a loop, because each of them has its own error, with its own
advice for the fix.

[▲ Back to top](#-table-of-contents)

---

### `check_reserved_names`

Checks that no mixin defines a name reserved by the instance base class.

**Parameters:**
* `cls` (*type*): The declarative class, for the error message.
* `order` (*tuple*): The mixins in priority order.
* `reserved` (*frozenset*): The reserved names (`__reserved_names__` of the base class).

**Raises:** `SimpleInitializationError` (`BASE_MIXINS_RESERVED_NAMES_ERROR`) when an attribute or a state
slot of a mixin is reserved.

**Example usage:**
```python
from simplibs.base.metadata.instance_builder.mixin_plan._tools import check_reserved_names

check_reserved_names(Money, (Tagged,), base_class.__reserved_names__)     # -> None
check_reserved_names(Money, (Tagged,), frozenset({"_tag"}))               # raises BASE_MIXINS_RESERVED_NAMES_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
def check_reserved_names(
    cls,
    order: tuple,
    reserved: frozenset,
) -> None:
    """Check that no mixin defines a name reserved by the instance base class.

    Args:
        cls: The declarative class, for the error message.
        order: The mixins in priority order.
        reserved: The reserved names (`__reserved_names__` of the base class).
    """

    # 1. Every mixin in the plan
    for mixin in order:
        # 1.1 Reserved names among its attributes
        clash = reserved.intersection(mixin.__dict__)

        # 1.2 and among its state slots
        clash |= reserved.intersection(mixin.__dict__.get("_state_slots", ()))

        # 1.3 Any clash is an error
        if clash:
            raise_mixin_uses_reserved_names(cls, mixin, clash)
```

</details>

💡 The definition of a mixin is checked against the nine names of `base`. A layer may reserve more names in
its instance base class, and those are caught here, at the moment an instance is created.

[▲ Back to top](#-table-of-contents)

---

### `collect_state_slots`

Collects the state slots of all mixins into one tuple for `__slots__`.

**Parameters:**
* `cls` (*type*): The declarative class, for the error message.
* `order` (*tuple*): The mixins in priority order.
* `base_class` (*type*): The base class of the instance.

**Returns:** (*tuple*) The slot names in order, each once.

**Raises:** `SimpleInitializationError` when two mixins declare the same slot, or a mixin declares a slot
the base class chain already has.

**Example usage:**
```python
from simplibs.base.metadata.instance_builder.mixin_plan._tools import collect_state_slots

collect_state_slots(Money, (Tagged, Logged), base_class)     # -> ('_tag', '_log')
```

<details>
<summary>🔍 Under the hood</summary>

```python
def collect_state_slots(
    cls,
    order: tuple,
    base_class: type,
) -> tuple:
    """Collect the state slots of all mixins into one tuple for `__slots__`.

    Args:
        cls: The declarative class, for the error message.
        order: The mixins in priority order.
        base_class: The base class of the instance.

    Returns:
        The slot names in order, each once.
    """

    # 1. The slots the base class and its parents already have
    taken = set()
    for klass in base_class.__mro__:
        declared = klass.__dict__.get("__slots__", ())
        taken.update((declared,) if isinstance(declared, str) else declared)

    # 2. The slots of the mixins; a dict keeps the order and finds duplicates
    slots = {}
    for mixin in order:
        for slot in mixin.__dict__.get("_state_slots", ()):
            if slot in taken:
                raise_mixin_slot_collision_with_base_class(cls, mixin, slot)
            if slot in slots:
                raise_mixin_slot_collision(cls, mixin, slot)
            slots[slot] = None

    # 3. The slots in order
    return tuple(slots)
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `collect_contributions`

Collects the attributes contributed by all mixins into one dict.

**Parameters:**
* `cls` (*type*): The declarative class, passed to every `contribute`.
* `order` (*tuple*): The mixins in priority order.
* `profile` (*InstanceProfile*): The profile, passed to every `contribute`.
* `reserved` (*frozenset*): The reserved names.
* `base_class` (*type*): The base class of the instance.

**Returns:** (*dict*) One dict of attribute names and values for the namespace of the instance class.

**Raises:** `SimpleInitializationError` when `contribute` does not return a dict, a contribution uses a
reserved name, or a contribution would replace an attribute that already exists.

**Example usage:**
```python
from simplibs.base.metadata.instance_builder.mixin_plan._tools import collect_contributions

collect_contributions(
    Money, (Tagged, Logged), profile, base_class.__reserved_names__, base_class,
)                                                            # -> {'kind': 'Money-composite'}
```

<details>
<summary>🔍 Under the hood</summary>

```python
def collect_contributions(
    cls,
    order: tuple,
    profile,
    reserved: frozenset,
    base_class: type,
) -> dict:
    """Collect the attributes contributed by all mixins into one dict.

    Args:
        cls: The declarative class, passed to every `contribute`.
        order: The mixins in priority order.
        profile: The `InstanceProfile`, passed to every `contribute`.
        reserved: The reserved names.
        base_class: The base class of the instance.

    Returns:
        One dict of attribute names and values for the class namespace.
    """

    # 1. The result, and who contributed which name
    result = {}
    owners = {}

    # 2. From the last mixin to the first (parents before children), so a collision is reported on the later one
    for mixin in reversed(order):
        # 2.1 A mixin without `contribute` adds nothing
        contribute = mixin.__dict__.get("contribute")
        if contribute is None:
            continue

        # 2.2 Ask the mixin for its attributes
        data = contribute.__func__(cls, profile)

        # 2.3 The answer must be a dict
        if not isinstance(data, dict):
            raise_invalid_contribution(cls, mixin, data)

        # 2.4 It may not use a reserved name
        clash = reserved.intersection(data)
        if clash:
            raise_mixin_uses_reserved_names(cls, mixin, clash)

        # 2.5 It may not replace an attribute that already exists
        collisions = _find_collisions(data, order, base_class, owners)
        if collisions:
            raise_contribution_name_collision(cls, mixin, collisions)

        # 2.6 Remember the owner and add the attributes
        owners.update(dict.fromkeys(data, mixin.__name__))
        result.update(data)

    # 3. The contributions
    return result
```

</details>

💡 The mixins are asked from the last to the first, parents before children, so a collision is reported on
the later one. The private helper `_find_collisions` looks for the name in the earlier contributions, in
the attributes and slots of the mixins and in the base class chain.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 10 items

| Item                    | Role                                                   | Raises                      |
|-------------------------|--------------------------------------------------------|-----------------------------|
| `MixinPlan`             | The plan: order, slots, contributions, hooks.          | —                           |
| `EMPTY_MIXIN_PLAN`      | The plan for no mixins.                                | —                           |
| `resolve_mixins`        | Builds the plan from the mixins.                       | `SimpleInitializationError` |
| `validate_mixins_input` | Checks the `mixins` argument.                          | `SimpleInitializationError` |
| `build_init_chain`      | Combines the init hooks into one method.               | —                           |
| `linearize_mixins`      | One order for the mixins and their parents.            | `SimpleInitializationError` |
| `check_requirements`    | The flags and `_allowed_types` against the profile.    | `SimpleInitializationError` |
| `check_reserved_names`  | No reserved name among the attributes and slots.       | `SimpleInitializationError` |
| `collect_state_slots`   | The slots of all mixins in one tuple.                  | `SimpleInitializationError` |
| `collect_contributions` | The attributes of all mixins in one dict.              | `SimpleInitializationError` |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

All sixteen are `SimpleInitializationError` and wrap `TypeError`.

| Error name                                       | Class                       | Wraps       | Raised by               | When                                                                   |
|--------------------------------------------------|-----------------------------|-------------|-------------------------|------------------------------------------------------------------------|
| `BASE_MIXINS_NOT_TUPLE_ERROR`                    | `SimpleInitializationError` | `TypeError` | `validate_mixins_input` | `mixins` is not a tuple.                                               |
| `BASE_MIXINS_MIXIN_NOT_CLASS_ERROR`              | `SimpleInitializationError` | `TypeError` | `validate_mixins_input` | An item of `mixins` is not a class.                                    |
| `BASE_MIXINS_MIXIN_NOT_SIMPLE_MIXIN_ERROR`       | `SimpleInitializationError` | `TypeError` | `validate_mixins_input` | An item does not derive from `SimpleMixin`.                            |
| `BASE_MIXINS_DUPLICATED_ERROR`                   | `SimpleInitializationError` | `TypeError` | `validate_mixins_input` | A mixin is listed twice.                                               |
| `BASE_MIXINS_ORDER_INCONSISTENT_ERROR`           | `SimpleInitializationError` | `TypeError` | `linearize_mixins`      | A mixin is listed before one of its subclasses.                        |
| `BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR`   | `SimpleInitializationError` | `TypeError` | `check_requirements`    | A `_constant_only` mixin is used on a composite instance.              |
| `BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR`   | `SimpleInitializationError` | `TypeError` | `check_requirements`    | A `_composite_only` mixin is used on an atomic instance.               |
| `BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR`    | `SimpleInitializationError` | `TypeError` | `check_requirements`    | A `_mutable_only` mixin is used on an immutable instance.              |
| `BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR`    | `SimpleInitializationError` | `TypeError` | `check_requirements`    | An `_immutable_only` mixin is used on a mutable instance.              |
| `BASE_MIXINS_UNIQUE_NAMES_REQUIRED_ERROR`        | `SimpleInitializationError` | `TypeError` | `check_requirements`    | A `_requires_unique_names` mixin is used where the names are not unique. |
| `BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR`   | `SimpleInitializationError` | `TypeError` | `check_requirements`    | The default value is not of a type in `_allowed_types`.                |
| `BASE_MIXINS_RESERVED_NAMES_ERROR`               | `SimpleInitializationError` | `TypeError` | `check_reserved_names`, `collect_contributions` | A mixin, or its contribution, uses a reserved name. |
| `BASE_MIXINS_SLOT_COLLISION_ERROR`               | `SimpleInitializationError` | `TypeError` | `collect_state_slots`   | Two mixins declare the same state slot.                                |
| `BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR` | `SimpleInitializationError` | `TypeError` | `collect_state_slots` | A mixin declares a slot the base class chain already has.              |
| `BASE_MIXINS_CONTRIBUTION_NOT_DICT_ERROR`        | `SimpleInitializationError` | `TypeError` | `collect_contributions` | `contribute` returns something other than a dict.                      |
| `BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR`  | `SimpleInitializationError` | `TypeError` | `collect_contributions` | A contributed name is already held by another mixin or the base class. |

The errors found when a mixin is **written** are in the [mixin definition](../README_BASE_MIXIN_DEFINITION.md#errors-of-this-package).

[⬅️ Back to main README](../../README.md#-metadatainstance_buildermixin_plan--from-mixins-to-a-plan)
