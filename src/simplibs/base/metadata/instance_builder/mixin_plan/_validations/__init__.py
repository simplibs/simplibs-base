# Inners
from .validate_mixins_is_tuple import validate_mixins_is_tuple
from .validate_mixin_is_class import validate_mixin_is_class
from .validate_mixin_is_simple_base_subclass import validate_mixin_is_simple_base_subclass
from .validate_mixins_are_unique import validate_mixins_are_unique
from .raise_mixin_order_inconsistent import raise_mixin_order_inconsistent
from .raise_mixin_not_allowed_for_composite import raise_mixin_not_allowed_for_composite
from .raise_mixin_not_allowed_for_constant import raise_mixin_not_allowed_for_constant
from .raise_mixin_not_allowed_for_immutable import raise_mixin_not_allowed_for_immutable
from .raise_mixin_not_allowed_for_mutable import raise_mixin_not_allowed_for_mutable
from .raise_mixin_requires_unique_names import raise_mixin_requires_unique_names
from .raise_mixin_not_support_default_value_type import raise_mixin_not_support_default_value_type
from .raise_mixin_uses_reserved_names import raise_mixin_uses_reserved_names
from .raise_mixin_slot_collision import raise_mixin_slot_collision
from .raise_mixin_slot_collision_with_base_class import raise_mixin_slot_collision_with_base_class
from .raise_invalid_contribution import raise_invalid_contribution
from .raise_contribution_name_collision import raise_contribution_name_collision


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of the `mixins` argument and the errors of the plan.

## Internal Components Registry

| Component                                    | Type     | Description                                       |
| :------------------------------------------- | :------- | :------------------------------------------------ |
| `validate_mixins_is_tuple`                   | Function | `mixins` is a tuple.                              |
| `validate_mixin_is_class`                    | Function | Each mixin is a class.                            |
| `validate_mixin_is_simple_base_subclass`     | Function | Each mixin derives from `SimpleMixin`.            |
| `validate_mixins_are_unique`                 | Function | No mixin is listed twice.                         |
| `raise_mixin_order_inconsistent`             | Function | The order cannot be linearized.                   |
| `raise_mixin_not_allowed_for_composite`      | Function | A `_constant_only` mixin on a composite.          |
| `raise_mixin_not_allowed_for_constant`       | Function | A `_composite_only` mixin on an atom.             |
| `raise_mixin_not_allowed_for_immutable`      | Function | A `_mutable_only` mixin on an immutable instance. |
| `raise_mixin_not_allowed_for_mutable`        | Function | An `_immutable_only` mixin on a mutable instance. |
| `raise_mixin_requires_unique_names`          | Function | A mixin needs unique names, the tree has none.    |
| `raise_mixin_not_support_default_value_type` | Function | The default value has an unsupported type.        |
| `raise_mixin_uses_reserved_names`            | Function | A mixin uses reserved names.                      |
| `raise_mixin_slot_collision`                 | Function | Two mixins declare one slot.                      |
| `raise_mixin_slot_collision_with_base_class` | Function | A mixin repeats a slot of the base class.         |
| `raise_invalid_contribution`                 | Function | `contribute()` did not return a dict.             |
| `raise_contribution_name_collision`          | Function | A contributed name is already taken.              |
"""
