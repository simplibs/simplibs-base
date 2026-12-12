# Inners
from .validate_class_name_has_no_underscores import validate_class_name_has_no_underscores
from .validate_class_name_is_ascii import validate_class_name_is_ascii
from .validate_class_name_is_identifier import validate_class_name_is_identifier


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of a class name, used by `split_class_name`.

## Internal Components Registry

| Component                                | Type     | Description                |
| :--------------------------------------- | :------- | :------------------------- |
| `validate_class_name_has_no_underscores` | Function | No underscore in the name. |
| `validate_class_name_is_ascii`           | Function | ASCII characters only.     |
| `validate_class_name_is_identifier`      | Function | A valid Python identifier. |
"""
