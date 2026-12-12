from typing import TYPE_CHECKING, NoReturn
from simplibs.sentinels import UNSET
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_not_support_default_value_type(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
    profile,
) -> NoReturn:
    """Raise the error for a mixin whose `_allowed_types` do not cover the class's default value.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The offending mixin.
        profile: The instance profile; its `default` is the value that failed.
    """

    # 1. Read the offending default and the allowed types
    default_value = profile.default
    allowed_types = mixin._allowed_types

    # 2. What is wrong: the class has no default at all, or a default of another type
    if default_value is UNSET:
        problem = (
            f"Mixin '{mixin.__name__}' declares _allowed_types={allowed_types}, "
            f"but class '{cls.__name__}' has no default value.",
        )
    else:
        problem = (
            f"Mixin '{mixin.__name__}' declares _allowed_types={allowed_types}, "
            f"but the default value of class '{cls.__name__}' is "
            f"{default_value!r} ({type(default_value).__name__}).",
        )

    # 3. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR",
        label="_allowed_types",
        expected=f"Default value of type {allowed_types}",
        value=default_value,
        problem=problem,
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only with classes whose default value matches the allowed types.",
            "Or widen the mixin: _allowed_types = (int, str)",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_not_support_default_value_type — Default Value of an Unsupported Type

## Purpose
A mixin declares which value types it works with (`_allowed_types`), and the default value of the
class is of another type.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR`. The fix is to use the
mixin only with a matching class, or to widen `_allowed_types`.

## A Class Without a Default
A mixin with `_allowed_types` needs a default value to check, so a class whose default is `UNSET` is
refused as well. The card says that the class has no default value, instead of naming the type of `UNSET`.
"""
