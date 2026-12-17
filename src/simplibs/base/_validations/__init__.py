# Inners
from .raise_instance_not_picklable import raise_instance_not_picklable
from .raise_metadata_is_immutable import raise_metadata_is_immutable
from .raise_metadata_hook_not_implemented import raise_metadata_hook_not_implemented


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors raised by `SimpleBaseMetadata`.

## Internal Components Registry

| Component                             | Type     | Description                            |
| :------------------------------------ | :------- | :------------------------------------- |
| `raise_metadata_is_immutable`         | Function | A second write to a metadata field.    |
| `raise_metadata_hook_not_implemented` | Function | A layer hook that was not implemented. |
"""
