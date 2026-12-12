# Inners
from .SimpleMixinProtocol import SimpleMixinProtocol
from .SimpleMixinLike import SimpleMixinLike


_DESIGN_NOTES = """
# Mixins Sub-Package

## Purpose
The protocol of a mixin and its alias.

## Internal Components Registry

| Component             | Type     | Description                            |
| :-------------------- | :------- | :------------------------------------- |
| `SimpleMixinProtocol` | Protocol | The shape of a mixin class.            |
| `SimpleMixinLike`     | Alias    | `SimpleMixinProtocol`, for parameters. |
"""
