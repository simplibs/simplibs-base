from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_uses_reserved_names(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
    names: frozenset,
) -> NoReturn:
    """Raise the error for a mixin that uses names reserved by the instance class.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The offending mixin.
        names: The reserved names the mixin uses.
    """

    # 1. Sort the names so the message is stable
    found = tuple(sorted(names))

    # 2. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_RESERVED_NAMES_ERROR",
        label="mixin names",
        expected="Mixin attributes and state slots distinct from names reserved by the instance",
        value=found,
        problem=(
            f"Mixin '{mixin.__name__}' uses names reserved by the instance class of '{cls.__name__}':",
            *[f"• {name}" for name in found],
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Rename the listed attributes, slots or contributed names.",
            "Recommended: prefix mixin names with '_mx_' or '_mixin_'.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_uses_reserved_names — Reserved Names Used by a Mixin

## Purpose
Mixin attributes, state slots and contributed names must not shadow what the instance base class
reserves (`__reserved_names__`). It is raised both for the attributes and slots of a mixin and for
names it contributes.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_RESERVED_NAMES_ERROR`. The fix recommends a `_mx_` or
`_mixin_` prefix for the names of a mixin.
"""
