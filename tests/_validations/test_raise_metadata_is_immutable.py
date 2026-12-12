import pytest
from simplibs.base._validations import raise_metadata_is_immutable
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function

OWNER = type("Alpha", (), {})


@pytest.mark.parametrize(
    ("attr_name", "current_value", "new_value"),
    [
        ("class_name", "Price", "Other"),
        ("name_tuple", ("Price",), ()),
        ("blueprint_path", None, "x"),
        ("instance_classes", {}, {1: 2}),
    ],
    ids=["text", "tuple", "none-held", "dict"],
)
def test_raise_metadata_is_immutable_contract(subtests, attr_name, current_value, new_value) -> None:
    owner_class = OWNER
    class_name = "Alpha"

    exc = assert_exception_function(
        subtests,
        raise_metadata_is_immutable,
        invalid_params=(attr_name, current_value, new_value, owner_class),
        exception_type=SimpleDefinitionError,
        error_name="BASE_META_FIELD_ALREADY_SET_ERROR",
        label="metadata field",
        value=new_value,
        problem=(
            f"The field '{attr_name}' is already initialized.",
            f"Current value: {repr(current_value)}",
        ),
        expected="Metadata fields are write-once.",
        how_to_fix=(
            "Do not overwrite initialized metadata fields.",
            "Only fields holding UNSET may be assigned.",
            "If you need dynamic state, use a dedicated cache slot.",
        ),
        context=f"Attempted overwrite inside metadata of class '{class_name}'.",
        exception=AttributeError,
        verbose=False,
    )

    assert isinstance(exc, AttributeError)
