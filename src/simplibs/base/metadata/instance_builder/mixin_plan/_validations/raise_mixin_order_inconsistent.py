from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def raise_mixin_order_inconsistent(
    cls: "SimpleClassLike",
    mixins: tuple,
) -> NoReturn:
    """Raise the error for a mixin order in which a parent is listed before one of its own children.

    Args:
        cls: The declarative class the instance is being built from.
        mixins: The mixins as the caller listed them.
    """

    # 1. The listed order as readable text
    names = ", ".join(m.__name__ for m in mixins)

    # 2. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_ORDER_INCONSISTENT_ERROR",
        label="mixins order",
        expected="Order in which every mixin precedes its own parents",
        value=mixins,
        problem=(
            f"The order ({names}) places a mixin before one of its subclasses.",
            "A mixin must come before its parents; the first mixin has the highest priority.",
        ),
        context=f"create_instance(cls={cls.__name__})",
        how_to_fix=(
            "Put the more specific mixin first, e.g. (Child, Parent), or list only the child.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_order_inconsistent — An Order That Cannot Be Linearized

## Purpose
Raised when `linearize_mixins` finds no valid order, the same situation in which Python's MRO
calculation fails.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_ORDER_INCONSISTENT_ERROR`. The fix is to put the more
specific mixin first, or to list only the child.
"""
