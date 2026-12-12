from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_invalid_contribution(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
    data: object,
) -> NoReturn:
    """Raise the error for a mixin whose `contribute()` returned something other than a dict.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The offending mixin.
        data: What `contribute()` returned.
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_CONTRIBUTION_NOT_DICT_ERROR",
        label="contribute() result",
        expected="contribute(blueprint, profile) returning a dict of attributes",
        value=data,
        problem=(
            f"Mixin '{mixin.__name__}' contribute() returned {type(data).__name__} instead of dict.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Return a dict mapping attribute names to values (properties, methods, constants).",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_invalid_contribution — A Contribution That Is Not a Dict

## Purpose
`contribute(blueprint, profile)` hands the instance class its attributes as a dict; anything else
cannot be merged into the class namespace.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_CONTRIBUTION_NOT_DICT_ERROR`. The fix says to return a dict
of attribute names and values.
"""
