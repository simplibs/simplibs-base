from typing import Protocol, runtime_checkable, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ..alias_typings import MixinsTuple


@runtime_checkable
class SimpleInstanceBaseProtocol(
    Protocol
):
    """The shape of an instance made by `create_instance`: the markers of its generated class.

    Attributes:
        __is_constant__: The instance is atomic.
        __is_mutable__: The instance may change.
        __mixins__: The mixins of the instance class, in the order of the plan.
    """

    __is_constant__: bool
    __is_mutable__: bool
    __mixins__: "MixinsTuple"


_DESIGN_NOTES = """
# SimpleInstanceBaseProtocol — The Markers of a Generated Class

## Purpose
Names the three attributes that `build_class_namespace` writes into every generated instance class,
so the layers can annotate `self` and read them.
"""
