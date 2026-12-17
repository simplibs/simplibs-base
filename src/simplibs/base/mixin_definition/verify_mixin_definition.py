from typing import Union
from types import FunctionType, UnionType
from simplibs.sentinels import UNSET
# Outers
from .._constants import FORBIDDEN_NAMES
# Inners
from ._constants import RESTRICTION_FLAGS, CONTRADICTING_FLAGS
from ._validations import (
    raise_mixin_slots_is_not_defined,
    raise_mixin_has_foreign_base,
    raise_mixin_slots_contain_invalid_type,
    raise_mixin_slots_contains_forbidden_slot_names,
    raise_mixin_dict_contains_forbidden_attributes,
    raise_mixin_flag_is_not_bool,
    raise_mixin_allowed_types_invalid,
    raise_mixin_init_mixins_contains_super_call,
    raise_mixin_contribute_invalid,
    raise_mixin_init_mixins_invalid,
    raise_mixin_flags_contradict,
    raise_mixin_carry_state_invalid,
    raise_mixin_carry_state_contains_super_call,
)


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

    # 10. `_mixin_carry_state` is a plain function that does not call `super()`
    if "_mixin_carry_state" in cls.__dict__:
        func = cls.__dict__["_mixin_carry_state"]
        if not isinstance(func, FunctionType):
            raise_mixin_carry_state_invalid(cls)
        if "super" in func.__code__.co_names:
            raise_mixin_carry_state_contains_super_call(cls)

    # 11. No pair of restriction flags excludes the other
    for first, second in CONTRADICTING_FLAGS:
        if (
            (first in cls.__dict__ or second in cls.__dict__)
            and getattr(cls, first, False) is True
            and getattr(cls, second, False) is True
        ):
            raise_mixin_flags_contradict(cls, first, second)


_DESIGN_NOTES = """
# verify_mixin_definition — The Rules for Writing a Mixin

## Purpose
Called from `SimpleMixin.__init_subclass__`, so a mixin that breaks a rule fails when its class is
written, not later when an instance is built. Each rule has its own error, with a fix.

## Why `root` Is Passed In
The function cannot import `SimpleMixin` itself: `SimpleMixin` imports this function, and that would
be a circle. The caller hands the class in.

## Only the Own Body Is Checked
The checks read `cls.__dict__`, not inherited attributes. A rule broken by a parent is reported when
the parent is defined, and each mixin answers for what it writes itself.

## Plain Conditions
The checks stand here as conditions, and the `raise_…` functions have none: the caller decides when
to raise. The code runs once per mixin class, at definition time, so it is not on a hot path.

## The `super()` Check
A hook that calls `super()` would run a parent's `init_mixins` twice, because the engine already
runs every hook once. The check looks for the name `super` in the code object of the function. It
does not see a hook that is not a plain function; rule 9 makes sure the hook is one.

## Rules 9 and 10
Rule 9 refuses an `init_mixins` that is a `staticmethod`, a `classmethod` or anything else but a plain
function, because the engine calls the hook with the instance. Rule 10 refuses a mixin that sets both
flags of a pair that exclude each other (`CONTRADICTING_FLAGS`). It reads the flags with `getattr`, so a
flag inherited from a parent counts, but only when the mixin writes one of the two flags itself: a pair
that a parent already breaks was reported when the parent was defined.
"""
