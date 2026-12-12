from simplibs.base import SimpleBase
from simplibs.base.protocols import SimpleMetaProtocol


def test_a_class_built_by_the_metaclass_has_the_shape_of_the_protocol() -> None:
    class Price(SimpleBase):
        pass

    assert isinstance(Price, SimpleMetaProtocol)


def test_a_plain_class_does_not_have_the_shape() -> None:
    assert not isinstance(int, SimpleMetaProtocol)
