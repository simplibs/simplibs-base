# Inners
from .raise_mixin_slots_is_not_defined import raise_mixin_slots_is_not_defined
from .raise_mixin_has_foreign_base import raise_mixin_has_foreign_base
from .raise_mixin_slots_contain_invalid_type import raise_mixin_slots_contain_invalid_type
from .raise_mixin_slots_contains_forbidden_slot_names import raise_mixin_slots_contains_forbidden_slot_names
from .raise_mixin_dict_contains_forbidden_attributes import raise_mixin_dict_contains_forbidden_attributes
from .raise_mixin_flag_is_not_bool import raise_mixin_flag_is_not_bool
from .raise_mixin_allowed_types_invalid import raise_mixin_allowed_types_invalid
from .raise_mixin_init_mixins_contains_super_call import raise_mixin_init_mixins_contains_super_call
from .raise_mixin_contribute_invalid import raise_mixin_contribute_invalid
from .raise_mixin_init_mixins_invalid import raise_mixin_init_mixins_invalid
from .raise_mixin_flags_contradict import raise_mixin_flags_contradict
from .raise_mixin_carry_state_contains_super_call import raise_mixin_carry_state_contains_super_call
from .raise_mixin_carry_state_invalid import raise_mixin_carry_state_invalid


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
One raiser per rule of the mixin definition.

## Internal Components Registry

| Component                                         | Type     | Description                            |
| :------------------------------------------------ | :------- | :------------------------------------- |
| `raise_mixin_slots_is_not_defined`                | Function | No own `__slots__ = ()`.               |
| `raise_mixin_has_foreign_base`                    | Function | A base that is not a mixin.            |
| `raise_mixin_slots_contain_invalid_type`          | Function | Invalid `_state_slots`.                |
| `raise_mixin_slots_contains_forbidden_slot_names` | Function | Reserved names in `_state_slots`.      |
| `raise_mixin_dict_contains_forbidden_attributes`  | Function | Reserved class attributes.             |
| `raise_mixin_flag_is_not_bool`                    | Function | A restriction flag that is not a bool. |
| `raise_mixin_allowed_types_invalid`               | Function | Invalid `_allowed_types`.              |
| `raise_mixin_init_mixins_contains_super_call`     | Function | `super()` inside `init_mixins`.        |
| `raise_mixin_contribute_invalid`                  | Function | `contribute` is not a staticmethod.    |
| `raise_mixin_init_mixins_invalid`                 | Function | `init_mixins` is not a plain function. |
| `raise_mixin_flags_contradict`                    | Function | Two flags that exclude each other.     |
"""
