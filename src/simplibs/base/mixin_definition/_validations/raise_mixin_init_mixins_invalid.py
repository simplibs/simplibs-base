from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_init_mixins_invalid(
    cls: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for an `init_mixins` that is not a plain function.

    Args:
        cls: The mixin class that is being defined.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR",
        label="init_mixins",
        expected="init_mixins must be a plain function init_mixins(self) -> None.",
        value=cls.__dict__['init_mixins'],
        problem=(
            f"Mixin '{cls.__name__}' defines 'init_mixins' as something other than a plain function.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Define it with def: def init_mixins(self): ...",
            "A staticmethod, a classmethod, a property or any other object is not run as a hook of the instance.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_init_mixins_invalid — `init_mixins` Is a Plain Function

## Purpose
The engine takes `init_mixins` from the body of the mixin class and calls it with the instance, so it
has to be a plain function. A `staticmethod`, a `classmethod` or a `property` would fail only when the
first instance is built, or run with the wrong arguments.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR`. The fix shows the plain
definition.
"""
