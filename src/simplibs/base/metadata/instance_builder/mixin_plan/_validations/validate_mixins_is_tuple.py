from typing import TYPE_CHECKING
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_mixins_is_tuple(
    cls: "SimpleClassLike",
    mixins: object,
) -> None:
    """Check that the `mixins` argument is a tuple.

    Args:
        cls: The declarative class the instance is being built from.
        mixins: The value passed as `mixins`.
    """

    # 1. Quiet exit for a tuple
    if isinstance(mixins, tuple):
        return

    # 2. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_NOT_TUPLE_ERROR",
        label="mixins",
        expected="Tuple of classes derived from SimpleMixin",
        value=mixins,
        problem=(
            f"Parameter 'mixins' must be a tuple. Received: {mixins!r} ({type(mixins).__name__}).",
        ),
        context=f"create_instance(cls={cls.__name__})",
        how_to_fix=(
            "Pass a tuple, even for a single mixin:",
            "    MyClass(mixins=(MyMixin,))",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_mixins_is_tuple — The Mixins Come as a Tuple

## Purpose
First of four checks of `validate_mixins_input`. A tuple is required, even for one mixin, because
the tuple is part of the cache key of the instance class.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_NOT_TUPLE_ERROR`. The fix shows the one-mixin tuple
`(MyMixin,)`.
"""
