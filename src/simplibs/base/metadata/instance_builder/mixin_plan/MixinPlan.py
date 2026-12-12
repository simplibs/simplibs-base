from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MixinPlan:
    """What the mixins of one instance add up to.

    Attributes:
        order: The mixins and their parents in priority order.
        state_slots: The slot names for the `__slots__` of the instance class.
        contributions: The attributes the mixins contribute, by name.
        init_hooks: The `init_mixins` functions in the order they run.
    """

    order: tuple
    state_slots: tuple
    contributions: dict
    init_hooks: tuple


_DESIGN_NOTES = """
# MixinPlan — The Result of Resolving the Mixins

## Purpose
Carries everything `build_class_namespace` and `create_instance_class` need from the mixins, in one
object, so the resolving and the building stay separate steps.

## Frozen and Slotted
A plan is built once per new combination and only read afterwards. It is frozen, and `slots=True`
keeps it small.

## The Empty Plan
The plan for no mixins is a ready value, `EMPTY_MIXIN_PLAN`, in `_constants/`.
"""
