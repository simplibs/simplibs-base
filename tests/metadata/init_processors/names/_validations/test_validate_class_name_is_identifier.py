import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata.init_processors.names._validations import validate_class_name_is_identifier
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    "class_name",
    ["My Class", "1Class", "My-Class", "a.b", ""],
    ids=["space", "leading-digit", "hyphen", "dot", "empty"],
)
def test_validate_class_name_is_identifier_contract(subtests, class_name) -> None:
    exc = assert_exception_function(
        subtests,
        validate_class_name_is_identifier,
        invalid_params=(class_name,),
        valid_params=("MyClass",),
        exception_type=SimpleDefinitionError,
        error_name="BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR",
        label="class name",
        value=class_name,
        problem=(f"The name '{class_name}' is not a valid Python identifier.",),
        expected="A name using only letters, digits, and underscores.",
        how_to_fix=(
            "Remove spaces, hyphens, dots, or other special characters.",
            "Ensure the name does not start with a digit.",
            "If creating classes dynamically via type(name, ...), verify the name first.",
        ),
        context="Identifier validation during metadata name processing.",
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
