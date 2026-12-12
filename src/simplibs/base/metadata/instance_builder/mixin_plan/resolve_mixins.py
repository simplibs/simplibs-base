# Inners
from .MixinPlan import MixinPlan
from ._constants import EMPTY_MIXIN_PLAN
from ._tools import (
    linearize_mixins,
    check_requirements,
    check_reserved_names,
    collect_state_slots,
    collect_contributions,
)


def resolve_mixins(
    cls,
    mixins: tuple,
    profile,
    base_class: type,
) -> MixinPlan:
    """Resolve the mixins of one instance into a `MixinPlan`.

    Args:
        cls: The declarative class.
        mixins: The mixins as the caller listed them.
        profile: The `InstanceProfile` of the instance.
        base_class: The base class of the instance.

    Returns:
        The plan: order, state slots, contributions and init hooks; `EMPTY_MIXIN_PLAN` when
        there are no mixins.
    """

    # 1. No mixins: nothing to resolve
    if not mixins:
        return EMPTY_MIXIN_PLAN

    # 2. The names the instance base class reserves
    reserved = base_class.__reserved_names__

    # 3. Put the mixins, with their parents, into one order
    order = linearize_mixins(cls, mixins)

    # 4. Check the flags of every mixin against the profile
    check_requirements(cls, order, profile)

    # 5. Check that no mixin uses a reserved name
    check_reserved_names(cls, order, reserved)

    # 6. Collect slots, contributions and hooks into the plan
    return MixinPlan(
        order=order,
        state_slots=collect_state_slots(cls, order, base_class),
        contributions=collect_contributions(cls, order, profile, reserved, base_class),
        init_hooks=tuple(
            mixin.__dict__["init_mixins"]
            for mixin in reversed(order)
            if "init_mixins" in mixin.__dict__
        ),
    )


_DESIGN_NOTES = """
# resolve_mixins — From a List of Mixins to a Plan

## Purpose
An orchestrator: it keeps only the order of the stages and leaves the work to the functions in
`_tools/`. Each stage raises its own error, so a failure points to one small function.

## Order of the Stages
1. `linearize_mixins` – one order for the mixins and their parents.
2. `check_requirements` and `check_reserved_names` – checks that need only the order.
3. `collect_state_slots`, `collect_contributions` and the init hooks – the content of the plan.

## Init Hooks
The hooks are taken in reversed order, so a parent's `init_mixins` runs before its child's.
"""
