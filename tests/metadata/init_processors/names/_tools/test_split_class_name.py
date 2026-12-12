import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata.init_processors.names._tools import split_class_name

WORDS = [
    ("HTTPServer2Go", ("HTTP", "Server", "2", "Go")),
    ("Vec2d", ("Vec", "2", "d")),
    ("Vec2D", ("Vec", "2", "D")),
    ("Point3D", ("Point", "3", "D")),
    ("Sha256sum", ("Sha", "256", "sum")),
    ("A12b", ("A", "12", "b")),
    ("IOError", ("IO", "Error")),
    ("ABc", ("A", "Bc")),
    ("A", ("A",)),
    ("a", ("a",)),
    ("Price", ("Price",)),
    ("price", ("price",)),
    ("ABC", ("ABC",)),
    ("SimpleConstant", ("Simple", "Constant")),
    ("XMLHttpRequest", ("XML", "Http", "Request")),
]

REFUSED = [
    ("", "BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR"),
    ("1Price", "BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR"),
    ("My Class", "BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR"),
    ("Měna", "BASE_NAMES_CLASS_NAME_NOT_ASCII_ERROR"),
    ("My_Class", "BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR"),
    ("_Price", "BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR"),
]


@pytest.mark.parametrize(("class_name", "expected"), WORDS, ids=[row[0] for row in WORDS])
def test_a_class_name_is_split_into_words_and_numbers(class_name, expected) -> None:
    assert split_class_name(class_name) == expected


@pytest.mark.parametrize(("class_name", "expected"), WORDS, ids=[row[0] for row in WORDS])
def test_the_words_put_together_give_the_class_name_again(class_name, expected) -> None:
    assert "".join(split_class_name(class_name)) == class_name


def test_the_result_is_a_tuple_of_strings() -> None:
    result = split_class_name("PriceList")

    assert type(result) is tuple
    assert all(type(word) is str for word in result)


@pytest.mark.parametrize(("class_name", "error_name"), REFUSED, ids=[row[0] or "empty" for row in REFUSED])
def test_a_name_that_is_not_a_plain_ascii_identifier_without_underscores_is_refused(class_name, error_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        split_class_name(class_name)

    assert caught.value.error_name == error_name
    assert isinstance(caught.value, ValueError)
