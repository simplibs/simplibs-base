import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata.init_processors.names import create_names

CASES = [
    ("Price", ("Price",), "price", "_price"),
    ("SimpleConstant", ("Simple", "Constant"), "simple_constant", "_simple_constant"),
    ("HTTPServer2Go", ("HTTP", "Server", "2", "Go"), "http_server_2_go", "_http_server_2_go"),
    ("Vec2D", ("Vec", "2", "D"), "vec_2_d", "_vec_2_d"),
]


@pytest.mark.parametrize(("class_name", "name_tuple", "name_snake", "name_private"), CASES, ids=[row[0] for row in CASES])
def test_the_three_names_come_from_the_class_name(class_name, name_tuple, name_snake, name_private) -> None:
    owner = type(class_name, (), {})

    assert create_names(owner) == (name_tuple, name_snake, name_private)


def test_a_class_with_an_invalid_name_is_refused_by_the_name_rules() -> None:
    owner = type("Bad_Name", (), {})

    with pytest.raises(SimpleDefinitionError) as caught:
        create_names(owner)

    assert caught.value.error_name == "BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR"
