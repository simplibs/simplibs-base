from typing import Any, Protocol, runtime_checkable, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from .SimpleBaseMetadataProtocol import SimpleBaseMetadataProtocol
    from ..alias_typings import MixinsTuple


@runtime_checkable
class SimpleMetaProtocol(
    Protocol
):
    """The shape of a class whose metaclass is `SimpleMeta`.

    Attributes:
        __metadata__: The metadata of the class.
    """

    __metadata__: "SimpleBaseMetadataProtocol"

    @property
    def meta(self) -> "SimpleBaseMetadataProtocol":
        """The metadata of the class."""
        ...

    def __call__(
        self,
        *,
        mixins: "MixinsTuple" = (),
        as_atom: bool = False,
        mutable: bool = True,
    ) -> Any:
        """Create an instance."""
        ...

    def __str__(self) -> str:
        """The class name."""
        ...

    def __repr__(self) -> str:
        """The class by its blueprint path."""
        ...


_DESIGN_NOTES = """
# SimpleMetaProtocol — The Shape of the Metaclass's Classes

## Purpose
What a class created by `SimpleMeta` offers: metadata, a call that creates an instance, and `str` and
`repr`. `SimpleBaseProtocol` extends it.
"""
