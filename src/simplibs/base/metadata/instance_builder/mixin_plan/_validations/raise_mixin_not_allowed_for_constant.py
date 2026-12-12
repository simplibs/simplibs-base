from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_not_allowed_for_constant(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a `_composite_only` mixin applied to an atomic instance.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The mixin marked `_composite_only=True`.
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR",
        label="_composite_only",
        expected="Mixin usable only for composite instances",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' is marked as _composite_only=True and "
            f"cannot be applied to atomic class '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only when creating composite instances (as_atom=False).",
            "Example:",
            "    MyClass(mixins=(MyMixin,), as_atom=False)\n",
            "If the mixin should support atomic instances, remove the flag:",
            "    _composite_only = False",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_not_allowed_for_constant — A Composite-Only Mixin on a Constant

## Purpose
The mirror of `raise_mixin_not_allowed_for_composite`: a mixin for composite instances only was
combined with an atomic one (`as_atom=True`).

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR`. The fix names the flag
to remove if the mixin should work for atoms too.
"""
