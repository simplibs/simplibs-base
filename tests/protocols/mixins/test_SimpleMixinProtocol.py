from simplibs.base import SimpleMixin
from simplibs.base.protocols import SimpleMixinProtocol


def test_a_mixin_class_has_the_shape_of_the_protocol() -> None:
    class Counter(SimpleMixin):
        __slots__ = ()

    assert isinstance(Counter, SimpleMixinProtocol)
    assert isinstance(SimpleMixin, SimpleMixinProtocol)


def test_an_object_without_the_members_does_not_have_the_shape() -> None:
    assert not isinstance(object(), SimpleMixinProtocol)
    assert not isinstance(int, SimpleMixinProtocol)
