from typing import Any
from simplibs.sentinels import UNSET
# Inners
from .instance_builder import create_instance
from ._validations import (
    raise_attribute_already_set,
    raise_attribute_delete,
    raise_metadata_process_not_set,
    raise_reserved_attribute,
)


class SimpleMeta(type):
    """Metaclass of the declarative classes.

    It calculates the metadata of each class that is written, locks class attributes after they are
    set, and turns a call of the class into the creation of an instance.
    """

    __metadata_process__ = UNSET
    __core_class__ = True
    __instantiable__ = False

    # Defaults for a class that has no `SimpleBase` behind it
    __blueprint_reserved_names__ = frozenset()
    __declarative_names__ = frozenset()

    def __new__(
        mcls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
    ):
        """Create a class and calculate its metadata.

        Args:
            name: The class name.
            bases: The base classes.
            namespace: The class body.
        """

        # 1. Create the class; without `__slots__` of its own it gets an empty one, so that its
        #    instances have no `__dict__` and a mistyped attribute raises instead of being stored
        namespace = dict(namespace)
        namespace.setdefault("__slots__", ())
        cls = super().__new__(mcls, name, bases, namespace)

        # 2. A core class gets no metadata
        if cls.is_core_class:
            return cls

        # 3. A runtime (instance) class gets none either
        if cls.is_instantiable_class:
            return cls

        # 4. A name the layer keeps for itself would be silently ignored, so it is refused
        for attr_name in namespace:
            if attr_name in cls.__blueprint_reserved_names__:
                raise_reserved_attribute(cls, attr_name)

        # 5. A declarative class: the process of its layer calculates the metadata
        metadata_process = cls.__metadata_process__
        if metadata_process is UNSET:
            raise_metadata_process_not_set(cls)
        calculated_metadata = metadata_process(owner_class=cls)
        cls.__metadata__ = calculated_metadata

        # 6. The finished class
        return cls

    def __setattr__(
        cls,
        attr_name: str,
        new_value: Any,
    ) -> None:
        """Set a class attribute, but only once."""

        # 1. An attribute in the own dict is already set, and a declarative name of a finished
        #    class is closed even when it is only inherited
        if attr_name in cls.__dict__ or (
            "__metadata__" in cls.__dict__ and attr_name in cls.__declarative_names__
        ):
            raise_attribute_already_set(cls, attr_name, new_value)

        # 2. First write
        super().__setattr__(attr_name, new_value)

    def __delattr__(
        cls,
        attr_name: str,
    ) -> None:
        """Refuse to delete a class attribute, which would open it for a second write."""
        raise_attribute_delete(cls, attr_name)

    def __repr__(cls) -> str:
        """Show a system base class by name, any other class by its blueprint path."""
        return (
            f"<class {cls.__name__} (System Base)>"
            if cls.meta is UNSET else
            f"<{cls.meta.class_name}Blueprint blueprint='{cls.meta.blueprint_path}'>"
        )

    def __str__(cls) -> str:
        """The class name."""
        return cls.__name__

    def __call__(
        cls,
        *,
        mixins: tuple = (),
        as_atom: bool = False,
        mutable: bool = True,
    ):
        """Create an instance of the class.

        Args:
            mixins: The mixins to apply, as a tuple.
            as_atom: Create an atomic (constant) instance.
            mutable: Create a mutable instance.

        Returns:
            An instance of a generated class built for this combination.
        """
        return create_instance(
            cls,
            mixins=mixins,
            as_atom=as_atom,
            mutable=mutable,
        )

    @property
    def meta(cls):
        """The metadata of the class."""
        return cls.__metadata__

    @property
    def is_core_class(cls) -> bool:
        """Whether the class itself is marked `__core_class__`."""
        return cls.__dict__.get("__core_class__", False)

    @property
    def is_instantiable_class(cls) -> bool:
        """Whether the class itself is marked `__instantiable__`."""
        return cls.__dict__.get("__instantiable__", False)


_DESIGN_NOTES = """
# SimpleMeta — The Metaclass of the System

## Purpose
Three jobs, each in one method: calculate the metadata when a class is written (`__new__`), keep class
attributes write-once (`__setattr__`), and make a call of the class create an instance (`__call__`).

## Thin
The calculation of the metadata is the job of the `__metadata_process__` of each layer, and the creation
of an instance is `create_instance`. The metaclass only calls them.

## Three Kinds of Class
- **Core classes** (`__core_class__`): the framework's own bases; they get no metadata.
- **Runtime classes** (`__instantiable__`): the generated instance classes; no metadata either.
- **Declarative classes**: everything else; they get metadata and can be called.

The markers are read from the own `__dict__`, so they are not inherited.

## A Class Without a Process
A declarative class gets its metadata from the `__metadata_process__` of its layer. A class that uses the
metaclass directly, with no `SimpleBase` or layer behind it, has none (`UNSET`), and the metaclass says
so with its own error instead of failing on a call of `UNSET`.

## Write-Once Class Attributes
After a class is written, its attributes cannot be replaced. `__metadata__` itself is set once, in
`__new__`, by the same rule.

## `repr`
A class that has no metadata yet (`UNSET`) is a system base and is shown by name; any other class shows
its blueprint path.
"""
