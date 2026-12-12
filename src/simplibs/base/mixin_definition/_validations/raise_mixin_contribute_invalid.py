from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_contribute_invalid(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a `contribute` that is not a `staticmethod`.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_CONTRIBUTE_INVALID_ERROR",
        label="contribute",
        expected="contribute must be a staticmethod(blueprint, profile) -> dict.",
        value=cls.__dict__['contribute'],
        problem=(
            f"Mixin '{cls.__name__}' defines 'contribute' without @staticmethod.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Decorate it: @staticmethod def contribute(blueprint, profile): return {...}",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_contribute_invalid — `contribute` Is a staticmethod

## Purpose
The engine calls `contribute(blueprint, profile)` on the mixin class, with no instance, so it has to
be a `staticmethod`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_CONTRIBUTE_INVALID_ERROR`. The fix shows the decorated
form.
"""
