from typing import TYPE_CHECKING, NoReturn
# Outers
from ..._constants import FORBIDDEN_NAMES
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_slots_contains_forbidden_slot_names(
    cls: "SimpleMixinProtocol",
    slots_set: set[str],
) -> NoReturn:
    """Raise the error for `_state_slots` that contains a name reserved by the system.

    Args:
        cls: The mixin class that is being defined.
        slots_set: The slot names of the mixin.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_FORBIDDEN_SLOT_NAMES_ERROR",
        label="_state_slots",
        expected="_state_slots must not contain names reserved by the Simple system.",
        value=tuple(sorted(FORBIDDEN_NAMES & slots_set)),
        problem=(
            f"Mixin '{cls.__name__}' declares reserved names in '_state_slots':",
            *[f"• {name}" for name in sorted(FORBIDDEN_NAMES & slots_set)],
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Rename the listed slots.",
            "Recommended: prefix mixin slots with '_mx_' or '_mixin_'.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_slots_contains_forbidden_slot_names — Reserved Names in `_state_slots`

## Purpose
The names in `FORBIDDEN_NAMES` belong to the engine and may not be taken by a mixin's state.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_FORBIDDEN_SLOT_NAMES_ERROR`. The fix recommends a
`_mx_` or `_mixin_` prefix.

The offending names are the intersection of the slot names with `FORBIDDEN_NAMES`, sorted for a
stable message.
"""
