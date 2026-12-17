from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_carry_state_invalid(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a `_mixin_carry_state` that is not a plain function.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_CARRY_STATE_INVALID_ERROR",
        label="_mixin_carry_state",
        expected="_mixin_carry_state must be a plain function.",
        value=cls.__dict__["_mixin_carry_state"],
        problem=f"Mixin '{cls.__name__}' defines '_mixin_carry_state' as something other than a plain function.",
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix="Define it with def: def _mixin_carry_state(self, source, *, full, memo): ...",
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_carry_state_invalid — The Hook Is a Function

## Purpose
`_carry_state` calls the hook with the instance, so it has to be a plain function. A wrong object would
fail only at the first copy.
"""
