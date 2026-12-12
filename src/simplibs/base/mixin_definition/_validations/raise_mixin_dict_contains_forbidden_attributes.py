from typing import TYPE_CHECKING, NoReturn
# Outers
from ..._constants import FORBIDDEN_NAMES
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_dict_contains_forbidden_attributes(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a mixin that defines a class attribute reserved by the system.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_FORBIDDEN_ATTRIBUTES_ERROR",
        label="class attributes",
        expected="Mixin must not define attributes reserved by the Simple system.",
        value=tuple(sorted(FORBIDDEN_NAMES.intersection(cls.__dict__))),
        problem=(
            f"Mixin '{cls.__name__}' defines reserved class-level attributes:",
            *[f"• {name}" for name in sorted(FORBIDDEN_NAMES.intersection(cls.__dict__))],
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Remove or rename the listed attributes.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_dict_contains_forbidden_attributes — Reserved Class Attributes

## Purpose
The names in `FORBIDDEN_NAMES` (`__init__`, `__metadata__`, `meta` and the markers `__is_constant__`,
`__is_mutable__`, `__mixins__`) belong to the engine and may not be redefined by a mixin.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_FORBIDDEN_ATTRIBUTES_ERROR`. The fix says to remove or
rename the attributes.

The offending names are the intersection of the class `__dict__` with `FORBIDDEN_NAMES`, sorted for
a stable message.
"""
