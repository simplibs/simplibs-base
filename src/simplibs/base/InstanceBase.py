from typing import TYPE_CHECKING
# Inners
from ._constants import FORBIDDEN_NAMES
# Annotations
if TYPE_CHECKING:
    from .protocols import InstanceBaseProtocol, SimpleMetadataLike


class InstanceBase:
    """Root of every generated instance class.

    Holds the markers and the default behaviour the engine relies on: access to the metadata, an empty
    `init_mixins` hook and a readable `repr`.
    """

    __slots__ = ("__weakref__",)

    __instantiable__ = True
    __reserved_names__ = FORBIDDEN_NAMES

    def init_mixins(self: "InstanceBaseProtocol") -> None:
        """Run the initialization of the mixins; the default does nothing.

        The instance classes that have mixins replace it with a combined hook (`build_init_chain`).
        """

    @property
    def meta(self: "InstanceBaseProtocol") -> "SimpleMetadataLike":
        """The metadata of the declarative class this instance comes from."""
        return self.__class__.__metadata__

    def __repr__(self: "InstanceBaseProtocol") -> str:
        """Show the class name, the blueprint, the value (if any) and the identity."""

        # 1. The parts of the text
        class_name = self.meta.class_name
        blueprint = f"blueprint='{self.meta.blueprint_path}'"
        state = f"value={self._value!r}" if hasattr(self, "_value") else "value=EMPTY"
        hex_id = f"id={hex(id(self))}"

        # 2. Put them together
        return f"<{class_name} {blueprint} {state} {hex_id}>"

    def __str__(self: "InstanceBaseProtocol") -> str:
        """The name of the declarative class."""
        return self.meta.class_name


_DESIGN_NOTES = """
# InstanceBase — The Root of Instance Classes

## Purpose
Gives every generated instance the same small interface, whatever layer it comes from: `meta`,
`init_mixins`, `repr` and `str`.

## State

| Attribute | Role |
| :-------- | :--- |
| `__slots__ = ("__weakref__",)` | No `__dict__`; weak references still work |
| `__instantiable__` | `True`: marks the class as a runtime class, not a declarative one |
| `__reserved_names__` | The names a mixin may not use; `FORBIDDEN_NAMES` unless a subclass sets its own |

## `init_mixins` Does Nothing Here
The method exists so every instance can be asked to initialize its mixins. With mixins, the instance
class gets a combined method that runs each hook once.

## `init_mixins` Belongs to the Mixins
A layer does not override `init_mixins` in its instance base class. With mixins, the generated class
uses the combined hook (or, when no mixin has a hook, the empty default of `SimpleMixin`), so an override
in the instance base class would not be reached. The initialization of the layer itself goes into its
`__init__`, before or after the call of `self.init_mixins()`.

## `repr` Reads `_value` if There Is One
A layer that keeps a value in `_value` shows it in `repr`; otherwise `value=EMPTY` is printed. The class
does not declare `_value`, so the check is `hasattr`.
"""
