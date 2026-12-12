# Inners
from .MixinsTuple import MixinsTuple
from .NamesSet import NamesSet
from .NamesTuple import NamesTuple


_DESIGN_NOTES = """
# Alias Typings Sub-Package

## Purpose
Short names for the tuples and sets that appear in annotations.

## Internal Components Registry

| Component     | Type  | Description               |
| :------------ | :---- | :------------------------ |
| `MixinsTuple` | Alias | A tuple of mixin classes. |
| `NamesSet`    | Alias | A set of names.           |
| `NamesTuple`  | Alias | A tuple of names.         |
"""
