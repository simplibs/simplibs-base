from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class SimpleMixinProtocol(
    Protocol
):
    """The shape of a mixin class: its declaration points and hooks.

    Attributes:
        _state_slots: The instance slots the mixin needs.
        _constant_only: The mixin works for atomic instances only.
        _composite_only: The mixin works for composite instances only.
        _mutable_only: The mixin works for mutable instances only.
        _immutable_only: The mixin works for immutable instances only.
        _requires_unique_names: The mixin needs unique node names.
        _allowed_types: The value types the mixin works with.
        __name__: The class name.
    """

    _state_slots: tuple
    _constant_only: bool
    _composite_only: bool
    _mutable_only: bool
    _immutable_only: bool
    _requires_unique_names: bool
    _allowed_types: Any

    def init_mixins(self) -> None:
        """Initialize the state of the mixin."""
        ...

    @staticmethod
    def contribute(
        blueprint: Any,
        profile: Any,
    ) -> dict:
        """Return the attributes the mixin adds to the instance class."""
        ...

    __name__: str


_DESIGN_NOTES = """
# SimpleMixinProtocol — The Shape of a Mixin

## Purpose
The same points as `SimpleMixin`, as a protocol, so the functions of the plan can annotate a mixin
parameter without importing the class (`SimpleMixin` imports `verify_mixin_definition`, and the plan
imports `SimpleMixin`).
"""
