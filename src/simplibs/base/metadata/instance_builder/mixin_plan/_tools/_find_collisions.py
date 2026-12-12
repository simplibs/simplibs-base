def _find_collisions(
    data: dict,
    order: tuple,
    base_class: type,
    owners: dict,
) -> dict:
    """Find the contributed names that are already taken, and by whom.

    Args:
        data: The dict one mixin contributes.
        order: The mixins in priority order.
        base_class: The base class of the instance.
        owners: Names contributed so far, mapped to the mixin that contributed them.

    Returns:
        The colliding names, each mapped to a text naming its holder; empty when there is none.
    """

    # 1. The result
    collisions = {}

    # 2. Check every contributed name
    for name in data:
        # 2.1 Contributed by an earlier `contribute`
        if name in owners:
            collisions[name] = f"contribute of mixin '{owners[name]}'"
            continue

        # 2.2 Held by one of the mixins, as an attribute or as a state slot, otherwise by the base class chain
        holder = next(
            (
                k for k in order
                if name in vars(k) or name in vars(k).get("_state_slots", ())
            ),
            None,
        )
        if holder is None:
            holder = next((k for k in base_class.__mro__ if k is not object and name in vars(k)), None)

        # 2.3 Taken: remember the holder
        if holder is not None:
            collisions[name] = f"'{holder.__name__}'"

    return collisions


_DESIGN_NOTES = """
# _find_collisions — Who Already Holds a Name

## Purpose
Private part of `collect_contributions`: finds which contributed names would replace an existing
attribute, so the error can list every collision and its holder at once.

## Order of the Search
The mixins are searched before the base class chain, so the message names the mixin when both hold a
name. `object` is skipped, because every class has its attributes.

## State Slots Count as Held Names
A state slot of a mixin (`_state_slots`) is not an attribute of the mixin class, but the instance class
gets it as one, and `type()` refuses a namespace entry with the same name as a slot. So the search looks
at the slots of the mixins too, and the collision ends as a card and not as a bare `ValueError`.
"""
