# Outers
from .._validations import raise_mixin_uses_reserved_names


def check_reserved_names(
    cls,
    order: tuple,
    reserved: frozenset,
) -> None:
    """Check that no mixin defines a name reserved by the instance base class.

    Args:
        cls: The declarative class, for the error message.
        order: The mixins in priority order.
        reserved: The reserved names (`__reserved_names__` of the base class).
    """

    # 1. Every mixin in the plan
    for mixin in order:
        # 1.1 Reserved names among its attributes
        clash = reserved.intersection(mixin.__dict__)

        # 1.2 and among its state slots
        clash |= reserved.intersection(mixin.__dict__.get("_state_slots", ()))

        # 1.3 Any clash is an error
        if clash:
            raise_mixin_uses_reserved_names(cls, mixin, clash)


_DESIGN_NOTES = """
# check_reserved_names — Names the Instance Keeps for Itself

## Purpose
`verify_mixin_definition` already checks the mixin against the global `FORBIDDEN_NAMES`. This check
is against the `__reserved_names__` of the concrete instance base class.

## Contributions Are Checked Later
The names that `contribute` returns are not known yet at this point; `collect_contributions` checks
them against the same reserved names.
"""
