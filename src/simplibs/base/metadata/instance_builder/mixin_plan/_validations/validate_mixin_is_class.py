from typing import TYPE_CHECKING
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_mixin_is_class(
    cls: "SimpleClassLike",
    mixin: object,
) -> None:
    """Check that one item of `mixins` is a class.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: One item of the `mixins` tuple.
    """

    # 1. Quiet exit for a class
    if isinstance(mixin, type):
        return

    # 2. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_MIXIN_NOT_CLASS_ERROR",
        label="mixin",
        expected="Class derived from SimpleMixin",
        value=mixin,
        problem=(
            f"Object '{mixin!r}' is not a class and cannot be used as a mixin for '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin!r})",
        how_to_fix=(
            "Pass a class, not an instance or other object.",
            "Correct usage:",
            "    MyClass(mixins=(MyMixin,), as_atom=False)",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_mixin_is_class — A Mixin Is a Class

## Purpose
Second check of `validate_mixins_input`. It runs before the subclass check, because `issubclass`
raises a bare `TypeError` for a non-class.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_MIXIN_NOT_CLASS_ERROR`. The fix says to pass a class, not
an instance.
"""
