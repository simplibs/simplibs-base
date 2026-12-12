# Inners
from .SimpleMetaProtocol import SimpleMetaProtocol
from .SimpleBaseMetadataProtocol import SimpleBaseMetadataProtocol
from .SimpleMetadataLike import SimpleMetadataLike


_DESIGN_NOTES = """
# Metadata Sub-Package

## Purpose
The protocols of the metaclass's classes and of their metadata.

## Internal Components Registry

| Component                    | Type     | Description                                   |
| :--------------------------- | :------- | :-------------------------------------------- |
| `SimpleMetaProtocol`         | Protocol | The shape of a class made by `SimpleMeta`.    |
| `SimpleBaseMetadataProtocol` | Protocol | The shape of the metadata.                    |
| `SimpleMetadataLike`         | Alias    | `SimpleBaseMetadataProtocol`, for parameters. |
"""
