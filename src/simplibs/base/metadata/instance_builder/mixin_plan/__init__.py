# Inners
from .MixinPlan import MixinPlan
from ._constants import EMPTY_MIXIN_PLAN
from .resolve_mixins import resolve_mixins
from .validate_mixins_input import validate_mixins_input
from .build_init_chain import build_init_chain


_DESIGN_NOTES = """
# Mixin Plan Sub-Package

## Purpose
Turns a tuple of mixins into a plan: one order, the state slots, the contributions and the init hooks.

## Internal Components Registry

| Component               | Type     | Description                                              |
| :---------------------- | :------- | :------------------------------------------------------- |
| `MixinPlan`             | Class    | The plan: order, state slots, contributions, init hooks. |
| `EMPTY_MIXIN_PLAN`      | Constant | The plan for no mixins.                                  |
| `resolve_mixins`        | Function | The orchestrator that builds the plan.                   |
| `validate_mixins_input` | Function | The checks of the `mixins` argument.                     |
| `build_init_chain`      | Function | Combines the init hooks into one method.                 |
| `_constants`            | Folder   | `EMPTY_MIXIN_PLAN`.                                      |
| `_tools`                | Folder   | The steps of `resolve_mixins`.                           |
| `_validations`          | Folder   | The checks and the errors of the plan.                   |
"""
