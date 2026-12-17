from simplibs.base._constants import FORBIDDEN_NAMES


def test_the_forbidden_names_are_exactly_the_agreed_ones() -> None:
    assert FORBIDDEN_NAMES == frozenset({
        "__init__",
        "__metadata__",
        "meta",
        "__is_constant__",
        "__is_mutable__",
        "__mixins__",
        "_clone",
        "_copy_values",
        "_carry_state",
    })


def test_the_forbidden_names_cannot_be_changed() -> None:
    assert type(FORBIDDEN_NAMES) is frozenset
