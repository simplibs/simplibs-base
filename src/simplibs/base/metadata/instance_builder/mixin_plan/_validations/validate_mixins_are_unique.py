from typing import TYPE_CHECKING
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_mixins_are_unique(
    cls: "SimpleClassLike",
    mixins: tuple,
) -> None:
    """Check that no mixin is listed twice.

    Args:
        cls: The declarative class the instance is being built from.
        mixins: The `mixins` tuple.
    """

    # 1. Quiet exit when every mixin is unique
    if len(set(mixins)) == len(mixins):
        return

    # 2. Find the repeated names
    duplicates = tuple(sorted({m.__name__ for m in mixins if mixins.count(m) > 1}))

    # 3. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_DUPLICATED_ERROR",
        label="mixins",
        expected="Every mixin listed at most once",
        value=mixins,
        problem=(
            f"Duplicated mixins for '{cls.__name__}': {', '.join(duplicates)}.",
        ),
        context=f"create_instance(cls={cls.__name__})",
        how_to_fix=(
            "List each mixin only once.",
            "Mixins inherited from other mixins are added automatically.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_mixins_are_unique — Every Mixin Once

## Purpose
Last check of `validate_mixins_input`. A mixin listed twice would repeat its slots and
contributions; mixins inherited from other mixins are added automatically, so there is never a
reason to list one twice.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_DUPLICATED_ERROR`. The fix says to list each mixin once.
"""
