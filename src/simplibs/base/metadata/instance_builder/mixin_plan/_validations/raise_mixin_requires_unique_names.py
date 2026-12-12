from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_requires_unique_names(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a `_requires_unique_names` mixin on a class with repeated node names.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The mixin marked `_requires_unique_names=True`.
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_UNIQUE_NAMES_REQUIRED_ERROR",
        label="_requires_unique_names",
        expected="Class whose node names are unique across the whole tree",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' declares _requires_unique_names=True, but the tree "
            f"of '{cls.__name__}' contains the same node name more than once.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Rename the duplicated nodes so every name in the tree is unique.",
            "Or create the instance without mixins that rely on unique names.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_requires_unique_names — Unique Names Required

## Purpose
The profile of the instance says its node names are not unique (`names_unique=False`), but the mixin
relies on them being unique.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_UNIQUE_NAMES_REQUIRED_ERROR`. The fix is either to rename
the duplicated nodes or to leave the mixin out.
"""
