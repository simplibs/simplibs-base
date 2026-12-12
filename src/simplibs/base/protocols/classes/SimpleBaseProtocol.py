from typing import Protocol, runtime_checkable, TYPE_CHECKING
# Outers
from ..metadata import SimpleMetaProtocol
# Annotations
if TYPE_CHECKING:
    from ..metadata import SimpleMetadataLike


@runtime_checkable
class SimpleBaseProtocol(
    SimpleMetaProtocol,
    Protocol
):
    """The shape of a declarative class: a class with metadata and the `meta` accessor.

    Attributes:
        __metadata__: The metadata calculated when the class was written.
    """

    __metadata__: "SimpleMetadataLike"

    @property
    def meta(self) -> "SimpleMetadataLike":
        """The metadata of the class."""
        ...


_DESIGN_NOTES = """
# SimpleBaseProtocol — The Shape of a Declarative Class

## Purpose
Lets the engine annotate a class parameter (`cls`) without importing the metaclass, which would be a
circle. The functions of `base` receive "something shaped like a declarative class".

## Narrowing `meta`
It extends `SimpleMetaProtocol`, whose `meta` is the base metadata, and narrows it to the metadata
type the annotations in `base` use (`SimpleMetadataLike`).
"""
