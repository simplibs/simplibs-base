from simplibs.base.protocols.alias_typings import NamesSet


def test_the_alias_stands_for_a_set_of_strings() -> None:
    assert NamesSet == set[str]
