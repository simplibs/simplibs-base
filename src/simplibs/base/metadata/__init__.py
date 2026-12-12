# Inners
from .SimpleMeta import SimpleMeta


_DESIGN_NOTES = """
# Metadata Sub-Package

## Purpose
Everything that calculates and holds the metadata of a class and builds its instances.

## Internal Components Registry

| Component          | Type   | Description                                                   |
| :----------------- | :----- | :------------------------------------------------------------ |
| `SimpleMeta`       | Class  | The metaclass.                                                |
| `init_processors`  | Folder | Calculate the names and the blueprint path at class creation. |
| `instance_builder` | Folder | Builds the instance class and the instance on a call.         |
| `_validations`     | Folder | Internal raisers of the metaclass.                            |
"""
