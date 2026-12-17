from copy import deepcopy
from typing import TYPE_CHECKING
# Inners
from ._constants import FORBIDDEN_NAMES
from ._validations import raise_instance_not_picklable
# Annotations
if TYPE_CHECKING:
    from .protocols import InstanceBaseProtocol, SimpleMetadataLike


def _declared_method(instance: "InstanceBaseProtocol", name: str):
    """Find a method that a declarative class (not the library) wrote for its instances, or `None`."""

    # The declarative classes follow `InstanceBase` in the MRO; the core classes end the search
    mro = type(instance).__mro__
    for klass in mro[mro.index(InstanceBase) + 1:-1]:  # without `object`
        if klass.__dict__.get("__core_class__", False):
            break
        if name in klass.__dict__:
            return klass.__dict__[name]
    return None


def _copy_state(instance, memo: dict | None):
    """Copy the attributes as Python does by default, for a layer that does not copy values itself."""
    clone = object.__new__(type(instance))
    if memo is not None:
        memo[id(instance)] = clone

    # `object.__getstate__` gives the `__dict__`, or a pair of the `__dict__` and the slots
    state = object.__getstate__(instance)
    state_dict, slots = state if isinstance(state, tuple) else (state, None)
    attributes = {**(state_dict or {}), **(slots or {})}
    if memo is not None:
        attributes = deepcopy(attributes, memo)
    for name, value in attributes.items():
        object.__setattr__(clone, name, value)
    return clone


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

    def _copy_values(self: "InstanceBaseProtocol", source, memo: dict | None) -> None:
        """Take over the values of `source`; an instance class with values replaces it."""

    def _carry_state(
        self: "InstanceBaseProtocol",
        source,
        *,
        full: bool,
        memo: dict | None,
    ) -> None:
        """Let every mixin take over its state from `source`; a parent's hook runs before its child's.

        Args:
            source: The instance the state comes from.
            full: `True` for a copy, `False` for an instance derived with a new value.
            memo: The memo of a deep copy, or `None`.
        """
        for klass in reversed(type(self).__mro__):
            hook = klass.__dict__.get("_mixin_carry_state")
            if hook is not None:
                hook(self, source, full=full, memo=memo)

    def _clone(self: "InstanceBaseProtocol", memo: dict | None):
        """Build a copy of the whole instance, with inner instances of its own.

        A layer whose instances have a value but which does not implement `_copy_values` gets the
        default copy of Python, so that no value is ever replaced by a default.
        """
        if type(self)._copy_values is InstanceBase._copy_values and hasattr(self, "_value"):
            return _copy_state(self, memo)
        clone = object.__new__(type(self))
        clone.__init__()
        if memo is not None:
            memo[id(self)] = clone
        clone._copy_values(self, memo)
        clone._carry_state(self, full=True, memo=memo)
        return clone

    def __copy__(self: "InstanceBaseProtocol"):
        """A copy that shares no inner instance with the original.

        A `__copy__` written in the declarative class takes precedence.
        """
        user_copy = _declared_method(self, "__copy__")
        if user_copy is not None:
            return user_copy(self)
        return self._clone(None)

    def __deepcopy__(self: "InstanceBaseProtocol", memo: dict):
        """A deep copy of the values and of the state of the mixins.

        A `__deepcopy__` written in the declarative class takes precedence.
        """
        user_deepcopy = _declared_method(self, "__deepcopy__")
        if user_deepcopy is not None:
            return user_deepcopy(self, memo)
        return self._clone(memo)

    def __reduce__(self: "InstanceBaseProtocol"):
        """Refuse to pickle: the instance class is generated and cannot be imported.

        A `__reduce__` written in the declarative class takes precedence.
        """
        user_reduce = _declared_method(self, "__reduce__")
        if user_reduce is not None:
            return user_reduce(self)
        raise_instance_not_picklable(self)

    @property
    def meta(self: "InstanceBaseProtocol") -> "SimpleMetadataLike":
        """The metadata of the declarative class this instance comes from."""
        return self.__class__.__metadata__

    def __repr__(self: "InstanceBaseProtocol") -> str:
        """Show the class name, the blueprint, the value (if any) and the identity.

        A `__repr__` written in the declarative class takes precedence.
        """

        user_repr = _declared_method(self, "__repr__")
        if user_repr is not None:
            return user_repr(self)

        # 1. The parts of the text
        class_name = self.meta.class_name
        blueprint = f"blueprint='{self.meta.blueprint_path}'"
        state = f"value={self._value!r}" if hasattr(self, "_value") else "value=EMPTY"
        hex_id = f"id={hex(id(self))}"

        # 2. Put them together
        return f"<{class_name} {blueprint} {state} {hex_id}>"

    def __str__(self: "InstanceBaseProtocol") -> str:
        """The name of the declarative class, or what its own `__str__` returns."""
        user_str = _declared_method(self, "__str__")
        if user_str is not None:
            return user_str(self)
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
