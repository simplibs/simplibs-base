from simplibs.sentinels import UNSET
# Inners
from .mixin_definition import verify_mixin_definition


class SimpleMixin:
    """Base class of every mixin.

    A mixin holds no state of its own. It declares the state it needs in `_state_slots`, may restrict
    where it can be used with flags, and may contribute attributes and an initialization hook.
    """

    __slots__ = ()

    _state_slots: tuple = ()

    _constant_only: bool = False
    _composite_only: bool = False
    _mutable_only: bool = False
    _immutable_only: bool = False
    _requires_unique_names: bool = False
    _allowed_types = UNSET

    def __init_subclass__(cls, **kwargs) -> None:
        """Check the definition of every mixin class when it is written."""

        # 1. Let the parents of the class run their own hooks
        super().__init_subclass__(**kwargs)

        # 2. A runtime class (an instance class) is not a mixin definition
        if cls.__dict__.get("__instantiable__", False):
            return

        # 3. Check the rules of a mixin definition
        verify_mixin_definition(cls, SimpleMixin)

    def init_mixins(self) -> None:
        """Initialize the state of the mixin; the default does nothing and the engine never calls it.

        The engine takes the hook from the body of each mixin class; this default only shows the signature.
        """

    @staticmethod
    def contribute(
        blueprint,
        profile,
    ) -> dict:
        """Return the attributes the mixin adds to the instance class; the default adds none.

        The engine takes `contribute` from the body of each mixin class and never calls this default; it
        only shows the signature.
        """
        return {}


_DESIGN_NOTES = """
# SimpleMixin — The Base of Mixins

## Purpose
The common ground of all mixins: it defines the declaration points the engine reads, and checks every
subclass when it is written.

## State

| Attribute | Role |
| :-------- | :--- |
| `_state_slots` | Names of the instance slots the mixin needs; collected by `collect_state_slots` |
| `_constant_only`, `_composite_only` | Restrict the mixin to atomic or to composite instances |
| `_mutable_only`, `_immutable_only` | Restrict the mixin to mutable or to immutable instances |
| `_requires_unique_names` | The mixin needs unique node names |
| `_allowed_types` | The value types the mixin works with; `UNSET` for any |

## Hooks

| Hook | Role |
| :--- | :--- |
| `init_mixins(self)` | Initializes the own slots; the engine runs each hook once, parents first |
| `contribute(blueprint, profile)` | A `staticmethod` that returns a dict of attributes for the instance class |

The engine reads both hooks from the body of each mixin class (`mixin.__dict__`), so the defaults of
`SimpleMixin` are never called; they show the signature to the author of a mixin.

## Why `__init_subclass__`
A broken mixin is reported where it is written, not when the first instance is built. The check is
skipped for generated instance classes, which carry `__instantiable__` in their own namespace.
"""
