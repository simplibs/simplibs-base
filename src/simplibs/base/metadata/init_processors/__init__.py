_DESIGN_NOTES = """
# Init Processors Sub-Package

## Purpose
Functions that `SimpleBaseMetadata` runs once, when a class is written, to fill its fields.

## Internal Components Registry

| Component        | Type   | Description                            |
| :--------------- | :----- | :------------------------------------- |
| `names`          | Folder | The names derived from the class name. |
| `blueprint_path` | Folder | The blueprint path of a class.         |

## Layering & Design
Each folder is imported on its own; the sub-package re-exports nothing.
"""
