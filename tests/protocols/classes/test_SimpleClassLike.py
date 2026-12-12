from simplibs.base.protocols import SimpleBaseProtocol, SimpleClassLike


def test_the_name_is_another_name_of_the_base_protocol() -> None:
    assert SimpleClassLike is SimpleBaseProtocol
