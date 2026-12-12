from simplibs.base.protocols import SimpleBaseProtocol, SimpleClassType


def test_the_name_is_another_name_of_the_base_protocol() -> None:
    assert SimpleClassType is SimpleBaseProtocol
