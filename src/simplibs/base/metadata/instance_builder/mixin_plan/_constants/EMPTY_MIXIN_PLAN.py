from typing import Final
# Outers
from ..MixinPlan import MixinPlan


EMPTY_MIXIN_PLAN: Final = MixinPlan(
    order=(),
    state_slots=(),
    contributions={},
    init_hooks=(),
)
"""The plan for an instance without mixins."""


_DESIGN_NOTES = """
# EMPTY_MIXIN_PLAN — The Plan for No Mixins

## Purpose
Most instances have no mixins. They share this one plan, and `resolve_mixins` returns it at once, with no
calculation.

## Notes
- It is built from `MixinPlan`, so it lies beside the class and not inside its file.
- `MixinPlan` is frozen, so sharing one object between instances is safe.
"""
