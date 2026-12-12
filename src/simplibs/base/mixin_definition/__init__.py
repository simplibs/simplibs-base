# Inners
from .verify_mixin_definition import verify_mixin_definition


_DESIGN_NOTES = """
# Mixin Definition Sub-Package

## Purpose
The rules a mixin class must follow, checked when the class is written.

## Internal Components Registry

| Component                 | Type     | Description                                |
| :------------------------ | :------- | :----------------------------------------- |
| `verify_mixin_definition` | Function | Runs all the rules on one mixin class.     |
| `_constants`              | Folder   | `RESTRICTION_FLAGS`.                       |
| `_validations`            | Folder   | One raiser per broken rule.                |
"""
