from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_slot_collision_with_base_class(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
    slot_name: str,
) -> NoReturn:
    """Raise the error for a state slot that already exists in the instance base class.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The offending mixin.
        slot_name: The colliding slot name.
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR",
        label="_state_slots",
        expected="Mixin state slots distinct from the __slots__ layout of the instance base class",
        value=slot_name,
        problem=(
            f"Mixin '{mixin.__name__}' declares state slot '{slot_name}', "
            f"which already exists in the instance base class of '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            f"Rename or remove slot '{slot_name}' in mixin '{mixin.__name__}'.",
            f"Example:  _state_slots = ('_{mixin.__name__.lower()}_{slot_name.lstrip('_')}',)",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_slot_collision_with_base_class — A Mixin Slot Already in the Base Class

## Purpose
A slot declared twice in a class hierarchy wastes memory and hides the first one, so a mixin may not
repeat a slot of the instance base class.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR`. The fix suggests
renaming or removing the slot.
"""
