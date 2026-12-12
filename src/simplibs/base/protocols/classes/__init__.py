# Inners
from .SimpleBaseProtocol import SimpleBaseProtocol
from .SimpleClassLike import SimpleClassLike
from .SimpleClassType import SimpleClassType


_DESIGN_NOTES = """
# Classes Sub-Package

## Purpose
The protocol of a declarative class and its aliases.

## Internal Components Registry

| Component            | Type     | Description                                                                    |
| :------------------- | :------- | :----------------------------------------------------------------------------- |
| `SimpleBaseProtocol` | Protocol | The shape of a declarative class.                                              |
| `SimpleClassLike`    | Alias    | `SimpleBaseProtocol`, for parameters that accept anything shaped like a class. |
| `SimpleClassType`    | Alias    | `SimpleBaseProtocol`, for the type of a class.                                 |
"""
