from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_carry_state_contains_super_call(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a `_mixin_carry_state` that calls `super()`.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_CARRY_STATE_SUPER_CALL_ERROR",
        label="_mixin_carry_state",
        expected="_mixin_carry_state must NOT call super().",
        value=cls.__dict__["_mixin_carry_state"],
        problem=f"Mixin '{cls.__name__}' calls super() inside '_mixin_carry_state'.",
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix="Remove the super() call: the engine runs the hook of every mixin itself, parents first.",
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_carry_state_contains_super_call — No `super()`

## Purpose
`_carry_state` runs the hook of every class itself, parents first; a `super()` call would run a parent's
hook twice.
"""
