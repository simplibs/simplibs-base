import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata.init_processors.names._validations import validate_class_name_has_no_underscores
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("class_name", ["My_Class", "_", "Trailing_", "_Leading"], ids=["middle", "only", "trailing", "leading"])
def test_validate_class_name_has_no_underscores_contract(subtests, class_name) -> None:
    exc = assert_exception_function(
        subtests,
        validate_class_name_has_no_underscores,
        invalid_params=(class_name,),
        valid_params=("MyClass",),
        exception_type=SimpleDefinitionError,
        error_name="BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR",
        label="class name",
        value=class_name,
        problem=("The name contains an underscore (_).",),
        expected="Only alphanumeric characters (A–Z, a–z, 0–9).",
        how_to_fix=(
            "Remove all underscores from the class name.",
            "Use PascalCase (e.g., 'My_Class' → 'MyClass').",
            "Underscores are reserved for internal metadata and generated identifiers.",
        ),
        context="Underscore validation during metadata name processing.",
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
