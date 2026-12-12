from typing import TYPE_CHECKING
# Outers
from .....exceptions import SimpleInitializationError
from .....SimpleMixin import SimpleMixin
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def validate_mixin_is_simple_base_subclass(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
) -> None:
    """Check that one mixin derives from `SimpleMixin`.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: One class from the `mixins` tuple.
    """

    # 1. Quiet exit for a subclass of SimpleMixin
    if issubclass(mixin, SimpleMixin):
        return

    # 2. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_MIXIN_NOT_SIMPLE_MIXIN_ERROR",
        label="mixin",
        expected="Subclass of SimpleMixin",
        value=mixin,
        problem=(
            f"Class '{mixin.__name__}' does not inherit from SimpleMixin and cannot be used as a mixin for '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Ensure the mixin inherits from SimpleMixin.",
            "Example:",
            "    class MyMixin(SimpleMixin):",
            "        __slots__ = ()\n",
            "If the class is not intended to be a mixin, do not pass it in 'mixins'.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_mixin_is_simple_base_subclass — A Mixin Derives From SimpleMixin

## Purpose
Third check of `validate_mixins_input`. Only a `SimpleMixin` subclass has passed
`verify_mixin_definition`, so only it is safe to assemble into an instance class.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_MIXIN_NOT_SIMPLE_MIXIN_ERROR`. The fix shows a minimal
mixin with `__slots__ = ()`.
"""
