# Inners
from .base_exception import SimpleBaseError
from .SimpleInitializationError import SimpleInitializationError
from .SimpleDefinitionError import SimpleDefinitionError
from .SimpleRuntimeError import SimpleRuntimeError

__all__ = [
    # root
    "SimpleBaseError",
    # by when the error happens
    "SimpleDefinitionError",
    "SimpleInitializationError",
    "SimpleRuntimeError",
]


_DESIGN_NOTES = """
# Exceptions Sub-Package

## Purpose
The errors of the base family, imported on their own (`from simplibs.base.exceptions import ...`).

## Domain Folder: `__all__`
It is imported on its own, so it defines `__all__`.

## Internal Components Registry

| Component                   | Type   | Description                         |
| :-------------------------- | :----- | :---------------------------------- |
| `SimpleBaseError`           | Class  | Common root of the family's errors. |
| `SimpleInitializationError` | Class  | An instance cannot be created.      |
| `SimpleDefinitionError`     | Class  | A class is written wrongly.         |
| `SimpleRuntimeError`        | Class  | An error of the running framework.  |
| `base_exception`            | Folder | The folder of the root error.       |
"""
