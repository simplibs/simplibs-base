# Inners
from .create_instance import create_instance
from .InstanceProfile import InstanceProfile


_DESIGN_NOTES = """
# Instance Builder Sub-Package

## Purpose
Builds an instance when a declarative class is called: validates the call, finds or creates the instance class, allocates the instance.

## Internal Components Registry

| Component               | Type     | Description                                          |
| :---------------------- | :------- | :--------------------------------------------------- |
| `create_instance`       | Function | The whole creation, called by `SimpleMeta.__call__`. |
| `InstanceProfile`       | Class    | The facts about one instance.                        |
| `create_instance_class` | Function | Creates the instance class for one combination.      |
| `build_class_namespace` | Function | The namespace of the generated class.                |
| `get_instance_class`    | Function | One class per combination, created once.             |
| `mixin_plan`            | Folder   | Resolves the mixins into a plan.                     |
| `_validations`          | Folder   | The checks of the call.                              |

## Layering & Design
`create_instance` is the border: it validates, and everything behind it trusts its input.
"""
