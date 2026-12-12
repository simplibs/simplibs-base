from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_allowed_types_invalid(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for an `_allowed_types` value of an unsupported kind.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR",
        label="_allowed_types",
        expected="UNSET, a type, a non-empty tuple of types, or a union of types.",
        value=cls.__dict__['_allowed_types'],
        problem=(
            f"Mixin '{cls.__name__}' defines '_allowed_types' with an unsupported value.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Use UNSET, int, (int, float) or int | float.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_allowed_types_invalid — Invalid `_allowed_types`

## Purpose
`_allowed_types` is passed to `isinstance`, so it has to be `UNSET`, a type, a tuple of types or a
union of types.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR`. The fix lists the
accepted forms.
"""
