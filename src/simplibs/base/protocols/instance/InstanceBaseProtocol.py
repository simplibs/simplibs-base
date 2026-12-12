from typing import Protocol, runtime_checkable, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ..metadata import SimpleMetadataLike
    from ..classes import SimpleClassLike


@runtime_checkable
class InstanceBaseProtocol(
    Protocol
):
    """The shape of an instance: its markers, `init_mixins`, `meta` and its class.

    Attributes:
        __instantiable__: Marks a runtime class.
        __reserved_names__: Names a mixin may not use.
    """

    __instantiable__: bool
    __reserved_names__: frozenset

    def init_mixins(self) -> None:
        """Run the initialization of the mixins."""
        ...

    @property
    def meta(self) -> "SimpleMetadataLike":
        """The metadata of the declarative class."""
        ...

    __class__: "SimpleClassLike"


_DESIGN_NOTES = """
# InstanceBaseProtocol — The Shape of an Instance

## Purpose
The annotation of `self` in the methods of `InstanceBase` and of the mixins, so a type checker knows
which attributes an instance has without importing the class.

## `__class__`
Annotated as a declarative class, so `self.__class__.__metadata__` type-checks.
"""
