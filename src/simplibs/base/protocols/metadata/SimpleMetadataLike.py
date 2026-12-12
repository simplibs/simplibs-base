# Inners
from .SimpleBaseMetadataProtocol import SimpleBaseMetadataProtocol


SimpleMetadataLike = SimpleBaseMetadataProtocol
"""Alias of `SimpleBaseMetadataProtocol`: an object shaped like the metadata of a class."""


_DESIGN_NOTES = """
# SimpleMetadataLike — Anything Shaped Like Metadata

## Purpose
The name for a parameter that accepts the metadata of any class of the family.

## Notes
- It is an alias, not a new protocol.
- A layer built on `base` gives its own `SimpleMetadataLike` the protocol of its metadata.
"""
