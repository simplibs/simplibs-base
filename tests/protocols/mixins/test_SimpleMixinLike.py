from simplibs.base.protocols import SimpleMixinLike, SimpleMixinProtocol


def test_the_name_is_another_name_of_the_mixin_protocol() -> None:
    assert SimpleMixinLike is SimpleMixinProtocol
