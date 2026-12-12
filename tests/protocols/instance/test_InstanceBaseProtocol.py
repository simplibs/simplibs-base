from simplibs.base import InstanceBase
from simplibs.base.protocols import InstanceBaseProtocol


def test_an_instance_of_the_instance_base_has_the_shape_of_the_protocol() -> None:
    class Probe(InstanceBase):
        __slots__ = ()
        __metadata__ = object()

    assert isinstance(Probe(), InstanceBaseProtocol)


def test_an_object_without_the_members_does_not_have_the_shape() -> None:
    assert not isinstance(object(), InstanceBaseProtocol)
