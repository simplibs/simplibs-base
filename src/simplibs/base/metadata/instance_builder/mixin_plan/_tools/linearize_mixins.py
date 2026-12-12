# Outers
from .....SimpleMixin import SimpleMixin
from .._validations import raise_mixin_order_inconsistent


def linearize_mixins(
    cls,
    mixins: tuple,
) -> tuple:
    """Put the mixins and their parents into one order (C3 linearization).

    Args:
        cls: The declarative class, for the error message.
        mixins: The mixins as the caller listed them.

    Returns:
        The classes in priority order, without `object` and `SimpleMixin`.
    """

    # 1. One sequence per mixin (its MRO), and the listed order itself
    sequences = [list(mixin.__mro__) for mixin in mixins]
    sequences.append(list(mixins))
    result = []

    # 2. Repeat until every sequence is used up
    while True:
        # 2.1 Drop the sequences that are empty
        sequences = [sequence for sequence in sequences if sequence]
        if not sequences:
            break

        # 2.2 The first head that is in no tail of another sequence
        for sequence in sequences:
            candidate = sequence[0]
            if not any(candidate in other[1:] for other in sequences):
                break
        else:
            raise_mixin_order_inconsistent(cls, mixins)

        # 2.3 Take it, and remove it from the heads
        result.append(candidate)
        for sequence in sequences:
            if sequence[0] is candidate:
                del sequence[0]

    # 3. Leave out `object` and `SimpleMixin`, which add nothing
    return tuple(
        item for item in result
        if item is not object and item is not SimpleMixin
    )


_DESIGN_NOTES = """
# linearize_mixins — One Order for Many Mixins

## Purpose
Calculates the order the mixins and their parents are applied in, by the same C3 rule Python uses
for a class MRO. It is done by hand because the mixins are not yet bases of a class at this point:
the plan has to know the order before the instance class exists.

## A Conflict Is a Card
An order that cannot be linearized ends in `raise_mixin_order_inconsistent`, a card that names the
mixins, and not in the bare `TypeError` that Python raises for a bad MRO.

## Inconsistent Orders
A parent listed before one of its own children, `(Parent, Child)`, has no valid place. The `for … else`
finds no candidate and `raise_mixin_order_inconsistent` ends the calculation.
"""
