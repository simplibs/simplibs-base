# Inners
from .raise_attribute_already_set import raise_attribute_already_set
from .raise_attribute_delete import raise_attribute_delete
from .raise_reserved_attribute import raise_reserved_attribute
from .raise_metadata_process_not_set import raise_metadata_process_not_set


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors raised by `SimpleMeta`.

## Internal Components Registry

| Component                        | Type     | Description                                |
| :------------------------------- | :------- | :----------------------------------------- |
| `raise_attribute_already_set`    | Function | A second write to a class attribute.       |
| `raise_metadata_process_not_set` | Function | A class of the metaclass with no process.  |
"""
