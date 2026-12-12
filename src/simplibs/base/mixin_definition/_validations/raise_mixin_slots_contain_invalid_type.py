from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_slots_contain_invalid_type(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for `_state_slots` that is not a tuple of unique identifier strings.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR",
        label="_state_slots",
        expected="_state_slots must be a tuple of unique valid identifier strings.",
        value=cls.__dict__['_state_slots'],
        problem=(
            f"Mixin '{cls.__name__}' defines '_state_slots' with an invalid structure.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Use a tuple of unique strings, e.g. _state_slots = ('_history', '_cursor').",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_slots_contain_invalid_type — Invalid `_state_slots`

## Purpose
`_state_slots` becomes part of `__slots__`, so each item has to be a unique, valid attribute name.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR`. The fix shows a correct
tuple.
"""
