# Inners
from . import alias_typings
from .classes import SimpleBaseProtocol, SimpleClassLike, SimpleClassType
from .instance import InstanceBaseProtocol, SimpleInstanceBaseProtocol
from .metadata import (
    SimpleBaseMetadataProtocol,
    SimpleMetadataLike,
    SimpleMetaProtocol,
)
from .mixins import SimpleMixinLike, SimpleMixinProtocol

__all__ = [
    # aliases — short names for tuples and sets
    "alias_typings",
    # classes — the shape of a declarative class
    "SimpleBaseProtocol",
    "SimpleClassLike",
    "SimpleClassType",
    # instance — the shape of an instance
    "InstanceBaseProtocol",
    "SimpleInstanceBaseProtocol",
    # metadata — the shape of the metaclass's classes and their metadata
    "SimpleBaseMetadataProtocol",
    "SimpleMetadataLike",
    "SimpleMetaProtocol",
    # mixins — the shape of a mixin
    "SimpleMixinLike",
    "SimpleMixinProtocol",
]


_DESIGN_NOTES = """
# Protocols Sub-Package

## Purpose
Protocols and aliases for type annotations, so the functions of the family can describe their parameters without importing the classes (which would make circles).

## Domain Folder: `__all__`
It is imported on its own (`from simplibs.base.protocols import ...`), so it defines `__all__`. The
other libraries of the family import from it.

## Internal Components Registry

| Component       | Type   | Description                                                  |
| :-------------- | :----- | :----------------------------------------------------------- |
| `alias_typings` | Folder | Short names for tuples and sets.                             |
| `classes`       | Folder | The protocol of a declarative class and its aliases.         |
| `instance`      | Folder | The protocols of an instance.                                |
| `metadata`      | Folder | The protocols of the metaclass's classes and their metadata. |
| `mixins`        | Folder | The protocol of a mixin and its alias.                       |
"""
