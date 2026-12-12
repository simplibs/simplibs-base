from typing import Set, Any
from simplibs.sentinels import UNSET
# Inners
from .metadata.init_processors.names import create_names
from .metadata.init_processors.blueprint_path import calculate_blueprint_path
from ._validations import (
    raise_metadata_is_immutable,
    raise_metadata_hook_not_implemented,
)


class SimpleBaseMetadata:
    """The metadata of a declarative class: its names, blueprint path and the cache of instance classes.

    Fields are write-once. A layer derives from this class and implements `build_profile` and
    `instance_base_class`.
    """

    __slots__ = (
        "owner_class",
        "class_name",
        "name_tuple",
        "name_snake",
        "name_private",
        "node_names_set",
        "blueprint_path",
        "instance_classes",
    )

    def __init__(self, owner_class) -> None:
        """Calculate the metadata of one class.

        Args:
            owner_class: The declarative class the metadata belongs to.
        """

        # 1. The class and its name
        self.owner_class = owner_class
        self.class_name = owner_class.__name__

        # 2. The names derived from the class name
        (
            self.name_tuple,
            self.name_snake,
            self.name_private,
        ) = create_names(owner_class)

        # 3. The node names; the class starts with its own name
        self.node_names_set: Set[str] = {self.name_snake}

        # 4. Where the class comes from
        self.blueprint_path = calculate_blueprint_path(owner_class)

        # 5. The cache of instance classes; filled by `get_instance_class`
        self.instance_classes: dict = {}

        # 6. The part a layer adds
        self._process_user_data()

    def _process_user_data(self) -> None:
        """Hook for a layer to calculate its own fields; the default does nothing."""

    def build_profile(
        self,
        as_atom: bool,
        mutable: bool,
    ):
        """Hook: build the `InstanceProfile` of an instance; a layer implements it."""
        raise_metadata_hook_not_implemented(self.owner_class, "build_profile")

    def instance_base_class(self, profile):
        """Hook: choose the base class of the instance class; a layer implements it."""
        raise_metadata_hook_not_implemented(self.owner_class, "instance_base_class")

    def __setattr__(
        self,
        attr_name: str,
        new_value: Any,
    ) -> None:
        """Set a field, but only once: a field that no longer holds `UNSET` is locked."""

        # 1. A field that already has a value is locked
        current_value = getattr(self, attr_name, UNSET)
        if current_value is not UNSET:
            raise_metadata_is_immutable(
                attr_name,
                current_value,
                new_value,
                self.owner_class,
            )

        # 2. First write
        super().__setattr__(attr_name, new_value)


_DESIGN_NOTES = """
# SimpleBaseMetadata — What the System Knows About a Class

## Purpose
One object per declarative class, calculated once when the class is written and read ever after. It is
the single place for the names and the cache of a class.

## State

| Field | Holds |
| :---- | :---- |
| `owner_class` | The declarative class |
| `class_name` | Its `__name__` |
| `name_tuple` | The words of the class name |
| `name_snake` | The words joined with underscores, lower case |
| `name_private` | `name_snake` with a leading underscore |
| `node_names_set` | The node names of the class; starts as `{name_snake}` |
| `blueprint_path` | The class with its non-core parents, as text |
| `instance_classes` | The cache of generated instance classes |

## Write-Once Fields
`__setattr__` lets a field be written only while it holds `UNSET` (or does not exist yet). A second
write raises an error, so the metadata cannot drift after it was calculated. The cache dict is not
replaced; its content changes, which is allowed.

## Hooks for the Layers
`_process_user_data` runs last in the constructor, so a layer can read all base fields in it.
`build_profile` and `instance_base_class` have no default: the base alone cannot create instances, and
calling them raises `raise_metadata_hook_not_implemented`.
"""
