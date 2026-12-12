from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_init_mixins_contains_super_call(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for an `init_mixins` hook that calls `super()`.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_SUPER_IN_INIT_MIXINS_ERROR",
        label="init_mixins",
        expected="init_mixins must NOT call super().",
        value=cls.__dict__['init_mixins'],
        problem=(
            f"Mixin '{cls.__name__}' calls super() inside 'init_mixins'.",
            "The engine already runs every init_mixins hook, parents first, exactly once.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Remove the super() call and initialize only the own _state_slots.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_init_mixins_contains_super_call — No `super()` in `init_mixins`

## Purpose
The engine runs every `init_mixins` hook itself, parents first and exactly once. A `super()` call
would run a parent's hook twice.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_SUPER_IN_INIT_MIXINS_ERROR`. The fix says to initialize
only the mixin's own `_state_slots`.
"""
