# Inners
from .create_names import create_names


_DESIGN_NOTES = """
# Names Sub-Package

## Purpose
The names derived from a class name.

## Internal Components Registry

| Component      | Type     | Description                                          |
| :------------- | :------- | :--------------------------------------------------- |
| `create_names` | Function | The word tuple, the snake form and the private form. |
| `_tools`       | Folder   | `split_class_name`, the step that splits the name.   |
| `_validations` | Folder   | The checks of a class name.                          |
"""
