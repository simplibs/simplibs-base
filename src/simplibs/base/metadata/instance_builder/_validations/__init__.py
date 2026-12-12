# Inners
from .validate_class_is_instantiable import validate_class_is_instantiable
from .validate_param_is_bool import validate_param_is_bool


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of `create_instance`.

## Internal Components Registry

| Component                        | Type     | Description                             |
| :------------------------------- | :------- | :-------------------------------------- |
| `validate_class_is_instantiable` | Function | Only a declarative class can be called. |
| `validate_param_is_bool`         | Function | `as_atom` and `mutable` are real bools. |
"""
