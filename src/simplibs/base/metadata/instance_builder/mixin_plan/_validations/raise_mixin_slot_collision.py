from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_slot_collision(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
    slot_name: str,
) -> NoReturn:
    """Raise the error for a state slot already declared by another mixin.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The offending mixin.
        slot_name: The colliding slot name.
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_SLOT_COLLISION_ERROR",
        label="_state_slots",
        expected="Unique _state_slots names across all applied mixins",
        value=slot_name,
        problem=(
            f"Mixin '{mixin.__name__}' declares state slot '{slot_name}', "
            f"which is already declared by another mixin applied to '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            f"Rename slot '{slot_name}' in mixin '{mixin.__name__}'.",
            "Example:",
            f"    _state_slots = ('_{mixin.__name__.lower()}_{slot_name.lstrip('_')}',)",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_slot_collision — Two Mixins, One State Slot

## Purpose
Every mixin declares its own `_state_slots`, and all of them end up in one `__slots__` of the
instance class, so a name can be declared once.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_SLOT_COLLISION_ERROR`. The fix suggests a slot name
prefixed with the mixin name.
"""
