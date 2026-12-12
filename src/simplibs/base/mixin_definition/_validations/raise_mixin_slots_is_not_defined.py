from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_slots_is_not_defined(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a mixin that does not declare `__slots__ = ()` in its own body.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR",
        label="__slots__",
        expected="Mixin must declare __slots__ = () (empty, own).",
        value=cls.__dict__.get('__slots__', None),
        problem=(
            f"Mixin '{cls.__name__}' does not declare '__slots__ = ()' in its own body.",
            "Mixins hold no state in __slots__; the instance class creates the real slots.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Add __slots__ = () to the mixin body.",
            "Declare instance state through _state_slots = ('_my_slot',).",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_slots_is_not_defined — A Mixin Without Its Own Empty Slots

## Purpose
A mixin holds no state in `__slots__`; the instance class creates the real slots from
`_state_slots`. Without its own empty `__slots__`, instances would get a `__dict__`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR`. The fix shows `__slots__ =
()` and the `_state_slots` declaration.
"""
