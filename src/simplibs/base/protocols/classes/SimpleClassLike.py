# Inners
from .SimpleBaseProtocol import SimpleBaseProtocol


SimpleClassLike = SimpleBaseProtocol
"""Alias of `SimpleBaseProtocol`: an object shaped like a declarative class."""


_DESIGN_NOTES = """
# SimpleClassLike — Anything Shaped Like a Class

## Purpose
The name for a parameter that accepts any declarative class of the family. It is the annotation the functions
of all the libraries use most.

## Like and Type
`Like` names the protocol of its own layer: here `SimpleBaseProtocol`; in `constant` and `object` the
protocol of that layer. `SimpleClassType` is its pair for the layer below.

## Notes
- It is an alias, not a new protocol, so the check is the same as for `SimpleBaseProtocol`.
"""
