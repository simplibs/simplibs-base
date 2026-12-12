# Inners
from .FORBIDDEN_NAMES import FORBIDDEN_NAMES


_DESIGN_NOTES = """
# Constants Sub-Package

## Purpose
The values that the logic of `base` shares between its folders.

## Internal Components Registry

| Component         | Type     | Description                                                              |
| :---------------- | :------- | :----------------------------------------------------------------------- |
| `FORBIDDEN_NAMES` | Constant | Names a mixin may not define; read by `InstanceBase` and `mixin_definition`. |
"""
