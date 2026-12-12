from typing import Final


RESTRICTION_FLAGS: Final[tuple[str, ...]] = (
    "_constant_only",
    "_composite_only",
    "_mutable_only",
    "_immutable_only",
    "_requires_unique_names",
)
"""Names of the boolean flags with which a mixin restricts where it can be used."""


_DESIGN_NOTES = """
# RESTRICTION_FLAGS — The Flags of a Mixin

## Purpose
One list of the five flags, so the definition check (`verify_mixin_definition`) and its error
(`raise_mixin_flag_is_not_bool`) walk the same names. `check_requirements` reads the flags one by
one, because each one has its own error.
"""
