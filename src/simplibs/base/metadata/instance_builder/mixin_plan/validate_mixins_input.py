# Outers
from ....SimpleMixin import SimpleMixin
# Inners
from ._validations import (
    validate_mixins_is_tuple,
    validate_mixin_is_class,
    validate_mixin_is_simple_base_subclass,
    validate_mixins_are_unique,
)


def validate_mixins_input(
    cls,
    mixins,
) -> None:
    """Check the `mixins` argument and every mixin in it.

    Args:
        cls: The declarative class that was called.
        mixins: The value passed as `mixins`.
    """

    # 1. Fast path: plain conditions; the validations run only when one failed
    if (
        not isinstance(mixins, tuple)
        or any(
            not isinstance(mixin, type) or not issubclass(mixin, SimpleMixin)
            for mixin in mixins
        )
        or len(set(mixins)) != len(mixins)
    ):
        # 2. The argument is a tuple
        validate_mixins_is_tuple(cls, mixins)

        # 3. Every item is a class derived from SimpleMixin
        for mixin in mixins:
            validate_mixin_is_class(cls, mixin)
            validate_mixin_is_simple_base_subclass(cls, mixin)

        # 4. No mixin is listed twice
        validate_mixins_are_unique(cls, mixins)


_DESIGN_NOTES = """
# validate_mixins_input — The Border for `mixins`

## Purpose
Groups the four checks of the `mixins` argument, in an order where each can rely on the previous:
the tuple first, then each item (a class before a subclass of `SimpleMixin`, because `issubclass`
fails on a non-class), and the uniqueness last.

## Runs on Every Call
`create_instance` calls it before the instance class is looked up in the cache. The cache key is
built from `mixins`, so the argument has to be valid first.

## Fast Path
Valid input is the usual case, so one chain of plain conditions decides first and the four checks run
only when it failed. The order of the chain matters: a non-tuple ends it before the items are read, and
a non-class item ends it before `set(mixins)` would need to hash it.
"""
