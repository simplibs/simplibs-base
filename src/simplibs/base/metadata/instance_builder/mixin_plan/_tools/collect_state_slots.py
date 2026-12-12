# Outers
from .._validations import raise_mixin_slot_collision, raise_mixin_slot_collision_with_base_class


def collect_state_slots(
    cls,
    order: tuple,
    base_class: type,
) -> tuple:
    """Collect the state slots of all mixins into one tuple for `__slots__`.

    Args:
        cls: The declarative class, for the error message.
        order: The mixins in priority order.
        base_class: The base class of the instance.

    Returns:
        The slot names in order, each once.
    """

    # 1. The slots the base class and its parents already have
    taken = set()
    for klass in base_class.__mro__:
        declared = klass.__dict__.get("__slots__", ())
        taken.update((declared,) if isinstance(declared, str) else declared)

    # 2. The slots of the mixins; a dict keeps the order and finds duplicates
    slots = {}
    for mixin in order:
        for slot in mixin.__dict__.get("_state_slots", ()):
            if slot in taken:
                raise_mixin_slot_collision_with_base_class(cls, mixin, slot)
            if slot in slots:
                raise_mixin_slot_collision(cls, mixin, slot)
            slots[slot] = None

    # 3. The slots in order
    return tuple(slots)


_DESIGN_NOTES = """
# collect_state_slots — One `__slots__` for All Mixins

## Purpose
A mixin declares its state in `_state_slots` and has an empty `__slots__` itself. The instance class
needs all of those slots in its own `__slots__`, and this function builds that tuple.

## Two Collisions
A slot may not repeat one of the base class chain (`raise_mixin_slot_collision_with_base_class`),
nor one of another mixin (`raise_mixin_slot_collision`). The base class `__slots__` may be a single
string, so it is wrapped into a tuple before it is read.
"""
