from typing import Protocol, runtime_checkable, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ..classes import SimpleClassLike
    from ..alias_typings import NamesTuple, NamesSet
    from ...metadata.instance_builder import InstanceProfile


@runtime_checkable
class SimpleBaseMetadataProtocol(
    Protocol
):
    """The shape of the metadata of a declarative class.

    Attributes:
        owner_class: The declarative class.
        class_name: Its name.
        name_tuple: The words of the class name.
        name_snake: The words joined with underscores, lower case.
        name_private: `name_snake` with a leading underscore.
        node_names_set: The node names of the class.
        blueprint_path: The class with its non-core parents, as text.
        instance_classes: The cache of generated instance classes.
    """

    owner_class: "SimpleClassLike"
    class_name: str
    name_tuple: "NamesTuple"
    name_snake: str
    name_private: str
    node_names_set: "NamesSet"
    blueprint_path: str
    instance_classes: dict

    def _process_user_data(self) -> None:
        """Hook for a layer to calculate its own fields."""
        ...

    def build_profile(
        self,
        as_atom: bool,
        mutable: bool,
    ) -> "InstanceProfile":
        """Hook: build the profile of an instance."""
        ...

    def instance_base_class(self, profile: "InstanceProfile") -> type:
        """Hook: choose the base class of the instance class."""
        ...


_DESIGN_NOTES = """
# SimpleBaseMetadataProtocol — The Shape of the Metadata

## Purpose
The fields and hooks of `SimpleBaseMetadata` as a protocol, for annotations that must not import the
class. Its fields are listed in the notes of `SimpleBaseMetadata`.
"""
