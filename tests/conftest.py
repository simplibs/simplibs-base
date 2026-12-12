from types import SimpleNamespace

import pytest
from simplibs.base import InstanceBase, InstanceProfile, SimpleBase, SimpleBaseMetadata


@pytest.fixture
def layer():
    """A minimal layer built on the engine of `base`: its core class, metadata process and instance base class."""

    class LayerInstanceBase(InstanceBase):
        __slots__ = ("_calls",)

        def __init__(self) -> None:
            self._calls = 1
            self.init_mixins()

    class Process(SimpleBaseMetadata):
        __slots__ = ()

        def build_profile(self, as_atom, mutable):
            return InstanceProfile(as_atom, mutable)

        def instance_base_class(self, profile):
            return type("LayerInstanceBase", (LayerInstanceBase,), {"__slots__": (), "__metadata__": self})

    class Layer(SimpleBase):
        __slots__ = ()
        __metadata_process__ = Process
        __core_class__ = True

    return SimpleNamespace(core=Layer, process=Process, instance_base=LayerInstanceBase)
