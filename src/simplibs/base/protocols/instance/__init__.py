# Inners
from .InstanceBaseProtocol import InstanceBaseProtocol
from .SimpleInstanceBaseProtocol import SimpleInstanceBaseProtocol


_DESIGN_NOTES = """
# Instance Sub-Package

## Purpose
The protocols of an instance.

## Internal Components Registry

| Component                    | Type     | Description                                |
| :--------------------------- | :------- | :----------------------------------------- |
| `InstanceBaseProtocol`       | Protocol | The shape of an instance.                  |
| `SimpleInstanceBaseProtocol` | Protocol | The markers of a generated instance class. |
"""
