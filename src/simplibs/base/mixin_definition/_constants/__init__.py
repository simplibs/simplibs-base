# Inners
from .RESTRICTION_FLAGS import RESTRICTION_FLAGS
from .CONTRADICTING_FLAGS import CONTRADICTING_FLAGS


_DESIGN_NOTES = """
# Constants Sub-Package

## Purpose
The values of the mixin definition rules.

## Internal Components Registry

| Component              | Type     | Description                                    |
| :--------------------- | :------- | :--------------------------------------------- |
| `RESTRICTION_FLAGS`    | Constant | The restriction flags of a mixin.              |
| `CONTRADICTING_FLAGS`  | Constant | The pairs of flags that exclude each other.    |
"""
