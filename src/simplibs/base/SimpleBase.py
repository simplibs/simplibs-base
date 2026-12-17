from simplibs.sentinels import UNSET
# Inners
from ._constants import FORBIDDEN_NAMES
from .metadata import SimpleMeta
from .SimpleBaseMetadata import SimpleBaseMetadata


class SimpleBase(metaclass=SimpleMeta):
    """Root of every declarative class of the Simple system.

    A layer (constant, object) derives from it and sets its own `__metadata_process__`. The metaclass
    `SimpleMeta` then calculates the metadata of each class that is written.
    """

    __slots__ = ()

    __metadata__ = UNSET
    __metadata_process__ = SimpleBaseMetadata

    __core_class__ = True
    __instantiable__ = False

    # Names a declarative class may not define, and the names closed for writing once it is finished
    __blueprint_reserved_names__ = FORBIDDEN_NAMES | {"init_mixins"}
    __declarative_names__ = frozenset()


_DESIGN_NOTES = """
# SimpleBase — The Root of Declarative Classes

## Purpose
The class every declarative class stands on. It only holds markers; the logic is in the metaclass
(`SimpleMeta`) and in the metadata process (`SimpleBaseMetadata`).

## State

| Attribute | Role |
| :-------- | :--- |
| `__slots__ = ()` | No state of its own |
| `__metadata__` | `UNSET` until the metaclass calculates the metadata of a class |
| `__metadata_process__` | The class that calculates the metadata; a layer replaces it |
| `__core_class__` | `True`: a framework class, which gets no metadata of its own |
| `__instantiable__` | `False`: a declarative class, not a runtime one |

## Markers Are Read From the Own `__dict__`
`__core_class__` and `__instantiable__` are read from `cls.__dict__`, so a subclass of a core class is
not a core class by inheritance. Each class says for itself.
"""
