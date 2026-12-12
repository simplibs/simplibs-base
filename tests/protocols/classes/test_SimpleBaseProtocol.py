from simplibs.base import SimpleBase
from simplibs.base.protocols import SimpleBaseProtocol


def test_a_declared_class_has_the_shape_of_the_protocol() -> None:
    class Price(SimpleBase):
        pass

    assert isinstance(Price, SimpleBaseProtocol)
    assert isinstance(SimpleBase, SimpleBaseProtocol)


def test_a_plain_class_does_not_have_the_shape() -> None:
    assert not isinstance(int, SimpleBaseProtocol)
    assert not isinstance(object(), SimpleBaseProtocol)
