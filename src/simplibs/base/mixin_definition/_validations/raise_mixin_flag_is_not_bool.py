from typing import TYPE_CHECKING, NoReturn
# Outers
from .._constants import RESTRICTION_FLAGS
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_flag_is_not_bool(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a restriction flag whose value is not a `bool`.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. Collect every flag with a wrong value
    invalid_items = tuple(
        (flag, cls.__dict__[flag])
        for flag in RESTRICTION_FLAGS
        if flag in cls.__dict__ and not isinstance(cls.__dict__[flag], bool)
    )

    # 2. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR",
        label="mixin flags",
        expected="All mixin flags must be boolean (True/False).",
        value=invalid_items,
        problem=(
            f"Mixin '{cls.__name__}' defines flags with invalid types:",
            *[f"• {name} = {value!r}" for name, value in invalid_items],
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Set each flag to True or False, or remove it from the mixin.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_flag_is_not_bool — Restriction Flags Are Booleans

## Purpose
The flags in `RESTRICTION_FLAGS` are read as plain conditions in `check_requirements`; a non-bool
value would change their meaning silently.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR`. The fix says to set each flag to
`True` or `False`, or to remove it.
"""
