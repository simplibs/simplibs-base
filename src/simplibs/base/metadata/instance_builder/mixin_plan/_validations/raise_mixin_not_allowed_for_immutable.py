from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_not_allowed_for_immutable(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a `_mutable_only` mixin applied to an immutable instance.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The mixin marked `_mutable_only=True`.
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR",
        label="_mutable_only",
        expected="Mixin usable only for mutable instances",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' is marked as _mutable_only=True and "
            f"cannot be applied to immutable class '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only when creating mutable instances (mutable=True).",
            "Example:",
            "    MyClass(mixins=(MyMixin,), mutable=True)\n",
            "If the mixin should support immutable instances, remove the flag:",
            "    _mutable_only = False",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_not_allowed_for_immutable — A Mutable-Only Mixin on an Immutable Instance

## Purpose
A mixin that needs to change state was combined with an instance created with `mutable=False`.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR`. The fix names the flag to
remove if the mixin should work for immutable instances too.
"""
