from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_not_allowed_for_mutable(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for an `_immutable_only` mixin applied to a mutable instance.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The mixin marked `_immutable_only=True`.
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR",
        label="_immutable_only",
        expected="Mixin usable only for immutable instances",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' is marked as _immutable_only=True and "
            f"cannot be applied to mutable class '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only when creating immutable instances (mutable=False).",
            "Example:",
            "    MyClass(mixins=(MyMixin,), mutable=False)\n",
            "If the mixin should support mutable instances, remove the flag:",
            "    _immutable_only = False",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_not_allowed_for_mutable — An Immutable-Only Mixin on a Mutable Instance

## Purpose
The mirror of `raise_mixin_not_allowed_for_immutable`: a mixin for immutable instances only was
combined with one created with `mutable=True`.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR`. The fix names the flag to
remove if the mixin should work for mutable instances too.
"""
