from simplibs.sentinels import UNSET
# Outers
from .._validations import (
    raise_mixin_not_allowed_for_composite,
    raise_mixin_not_allowed_for_constant,
    raise_mixin_not_allowed_for_immutable,
    raise_mixin_not_allowed_for_mutable,
    raise_mixin_requires_unique_names,
    raise_mixin_not_support_default_value_type,
)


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


_DESIGN_NOTES = """
# check_requirements — What a Mixin Asks of the Instance

## Purpose
A mixin may restrict where it can be used with five flags and `_allowed_types`. This function reads
them from every mixin of the plan and compares them with the profile of the instance.

## One Condition, One Error
Each check has its own error, so the message says which restriction was broken. The raisers have no
condition of their own, because the conditions stand here, next to the flags they read.

## Attributes Read Directly
The flags are read as attributes (`mixin._constant_only`), so a value that a parent mixin sets is
also seen. Their types were already checked when the mixin was defined (`verify_mixin_definition`).
"""
