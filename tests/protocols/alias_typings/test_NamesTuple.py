from simplibs.base.protocols.alias_typings import NamesTuple


def test_the_alias_stands_for_a_tuple_of_strings() -> None:
    assert NamesTuple == tuple[str, ...]
