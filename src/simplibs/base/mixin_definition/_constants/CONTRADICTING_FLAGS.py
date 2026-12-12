from typing import Final


CONTRADICTING_FLAGS: Final[tuple[tuple[str, str], ...]] = (
    ("_constant_only", "_composite_only"),
    ("_mutable_only", "_immutable_only"),
)
"""Pairs of restriction flags of which a mixin cannot set both to `True`."""


_DESIGN_NOTES = """
# CONTRADICTING_FLAGS — The Pairs That Exclude Each Other

## Purpose
A mixin that is `_constant_only` and `_composite_only` at once, or `_mutable_only` and `_immutable_only`,
can never be used: every instance is refused by one of the two flags. `verify_mixin_definition` walks
these two pairs and refuses such a mixin when it is written, so the mistake does not wait for the first
instance.
"""
