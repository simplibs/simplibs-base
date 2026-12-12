# Inners
from .SimpleBaseProtocol import SimpleBaseProtocol


SimpleClassType = SimpleBaseProtocol
"""Alias of `SimpleBaseProtocol`: the type of a declarative class."""


_DESIGN_NOTES = """
# SimpleClassType — The Type of a Class

## Purpose
The name for the type of a class, as the layer below sees it: the shape every class of the family has.

## Like and Type
In `base` there is no layer below, so `SimpleClassType` names the same protocol as `SimpleClassLike`. A layer
built on `base` points its own `SimpleClassType` at the protocol of the layer under it, and its
`SimpleClassLike` at its own.

## Notes
- It is an alias, not a new protocol.
"""
