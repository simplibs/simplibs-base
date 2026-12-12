# Inners
from .linearize_mixins import linearize_mixins
from .check_requirements import check_requirements
from .check_reserved_names import check_reserved_names
from .collect_state_slots import collect_state_slots
from .collect_contributions import collect_contributions


_DESIGN_NOTES = """
# Tools Sub-Package

## Purpose
The steps `resolve_mixins` calls.

## Internal Components Registry

| Component               | Type     | Description                                         |
| :---------------------- | :------- | :-------------------------------------------------- |
| `linearize_mixins`      | Function | One order for the mixins and their parents.         |
| `check_requirements`    | Function | The flags and `_allowed_types` against the profile. |
| `check_reserved_names`  | Function | No mixin uses a reserved name.                      |
| `collect_state_slots`   | Function | The slots of all mixins in one tuple.               |
| `collect_contributions` | Function | The attributes of all mixins in one dict.           |
| `_find_collisions`      | Function | Private: finds the contributed names already taken. |
"""
