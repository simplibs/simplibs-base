from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_mixin_not_allowed_for_composite(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
) -> NoReturn:
    """Raise the error for a `_constant_only` mixin applied to a composite instance.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The mixin marked `_constant_only=True`.
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR",
        label="_constant_only",
        expected="Mixin usable only for atomic (constant) instances",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' is marked as _constant_only=True and "
            f"cannot be applied to composite class '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only when creating atomic instances (as_atom=True).",
            "Example:",
            "    MyClass(mixins=(MyMixin,), as_atom=True)\n",
            "If the mixin should support composite instances, remove the flag:",
            "    _constant_only = False",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_not_allowed_for_composite — A Constant-Only Mixin on a Composite

## Purpose
One of five usage errors of `check_requirements`: a mixin that declares itself for atomic instances
only was combined with a composite one (`as_atom=False`).

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR`. The fix names the flag
to remove if the mixin should work for composites too.
"""
