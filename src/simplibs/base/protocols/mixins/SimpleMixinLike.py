# Inners
from .SimpleMixinProtocol import SimpleMixinProtocol


SimpleMixinLike = SimpleMixinProtocol
"""Alias of `SimpleMixinProtocol`: an object shaped like a mixin class."""


_DESIGN_NOTES = """
# SimpleMixinLike — Anything Shaped Like a Mixin

## Purpose
The name for a parameter that accepts a mixin class. The checks of the mixin plan use it, so they describe a
mixin without importing `SimpleMixin` (which would make a circle).

## Notes
- It is an alias, not a new protocol.
"""
