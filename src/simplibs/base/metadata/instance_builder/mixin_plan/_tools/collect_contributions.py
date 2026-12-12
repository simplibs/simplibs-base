# Outers
from .._validations import (
    raise_invalid_contribution,
    raise_mixin_uses_reserved_names,
    raise_contribution_name_collision,
)
# Inners
from ._find_collisions import _find_collisions


def collect_contributions(
    cls,
    order: tuple,
    profile,
    reserved: frozenset,
    base_class: type,
) -> dict:
    """Collect the attributes contributed by all mixins into one dict.

    Args:
        cls: The declarative class, passed to every `contribute`.
        order: The mixins in priority order.
        profile: The `InstanceProfile`, passed to every `contribute`.
        reserved: The reserved names.
        base_class: The base class of the instance.

    Returns:
        One dict of attribute names and values for the class namespace.
    """

    # 1. The result, and who contributed which name
    result = {}
    owners = {}

    # 2. From the last mixin to the first (parents before children), so a collision is reported on the later one
    for mixin in reversed(order):
        # 2.1 A mixin without `contribute` adds nothing
        contribute = mixin.__dict__.get("contribute")
        if contribute is None:
            continue

        # 2.2 Ask the mixin for its attributes
        data = contribute.__func__(cls, profile)

        # 2.3 The answer must be a dict
        if not isinstance(data, dict):
            raise_invalid_contribution(cls, mixin, data)

        # 2.4 It may not use a reserved name
        clash = reserved.intersection(data)
        if clash:
            raise_mixin_uses_reserved_names(cls, mixin, clash)

        # 2.5 It may not replace an attribute that already exists
        collisions = _find_collisions(data, order, base_class, owners)
        if collisions:
            raise_contribution_name_collision(cls, mixin, collisions)

        # 2.6 Remember the owner and add the attributes
        owners.update(dict.fromkeys(data, mixin.__name__))
        result.update(data)

    # 3. The contributions
    return result


_DESIGN_NOTES = """
# collect_contributions — What the Mixins Add to the Class

## Purpose
Each mixin may add attributes through `contribute(blueprint, profile)`, a static method that sees
the class and the profile and returns a dict. This function calls them all and merges the results.

## No Silent Overwriting
A name that already exists as an attribute or a state slot of a mixin, of the base class or of another
contribution is an error (`raise_contribution_name_collision`), and it lists who already holds each name.
`_find_collisions` searches the mixins first and the base class MRO after them.

The mixins are asked from the last to the first, so the parents contribute before their children: a
collision between them is reported on the child, and the parent is named as the holder.

## `contribute.__func__`
`contribute` is taken from `mixin.__dict__`, where it is a `staticmethod` object, and `__func__` is
the plain function. `verify_mixin_definition` guarantees it is a `staticmethod`.
"""
