# Inners
from . import exceptions
from .SimpleBase import SimpleBase
from .SimpleBaseMetadata import SimpleBaseMetadata
from .InstanceBase import InstanceBase
from .SimpleMixin import SimpleMixin
from .metadata import SimpleMeta
from .metadata.instance_builder import InstanceProfile

__all__ = [
    # engine — the classes the layers are built from
    "SimpleBase",
    "SimpleMeta",
    "SimpleBaseMetadata",
    "InstanceBase",
    "InstanceProfile",
    "SimpleMixin",
    # domains
    "exceptions",
]


_DESIGN_NOTES = """
# simplibs-base — Package Root

## Purpose
The foundation of the object family: the metaclass, the base classes, the metadata, the mixin base and the shared errors. `constant` and `object` build on it.

## What the Root Exports
The classes of the engine. `SimpleMeta` and `InstanceProfile` live deeper in `metadata/` and are
re-exported here, because the layers import them from the root.

## What the Root Deliberately Does NOT Export
`protocols` is not part of the root: it holds names for type annotations and is imported on its own
(`from simplibs.base.protocols import ...`). `exceptions` is exported as a module, with its own
`__all__`.

## `__all__`
Defined here and in the domain folders `exceptions` and `protocols`.

## Internal Components Registry

| Component            | Type   | Description                                                              |
| :------------------- | :----- | :----------------------------------------------------------------------- |
| `SimpleBase`         | Class  | Root of the declarative classes.                                         |
| `SimpleMeta`         | Class  | Metaclass: metadata, write-once class attributes, creation of instances. |
| `SimpleBaseMetadata` | Class  | Metadata of a class: names, blueprint path, cache.                       |
| `InstanceBase`       | Class  | Root of the generated instance classes.                                  |
| `InstanceProfile`    | Class  | The facts about one instance that the mixin checks need.                 |
| `SimpleMixin`        | Class  | Base of every mixin.                                                     |
| `exceptions`         | Folder | The errors of the base family (own `__all__`).                           |
| `protocols`          | Folder | Protocols and aliases for type annotations (own `__all__`).              |
| `metadata`           | Folder | The metaclass, the name processors and the instance builder.             |
| `mixin_definition`   | Folder | The rules a mixin definition must follow.                                |
| `_constants`         | Folder | `FORBIDDEN_NAMES`, shared by `InstanceBase` and `mixin_definition`.      |
| `_validations`       | Folder | Internal raisers of the metadata classes.                                |
"""
