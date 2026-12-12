import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata.init_processors.names._validations import validate_class_name_is_ascii
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("class_name", ["Měna", "Café", "Žluť", "Price€"], ids=["hacek", "acute", "many", "symbol"])
def test_validate_class_name_is_ascii_contract(subtests, class_name) -> None:
    exc = assert_exception_function(
        subtests,
        validate_class_name_is_ascii,
        invalid_params=(class_name,),
        valid_params=("Mena",),
        exception_type=SimpleDefinitionError,
        error_name="BASE_NAMES_CLASS_NAME_NOT_ASCII_ERROR",
        label="class name",
        value=class_name,
        problem=("The name contains non-ASCII characters.",),
        expected="Only basic ASCII characters (A–Z, a–z, 0–9).",
        how_to_fix=(
            "Remove accents, hooks, and diacritics.",
            "Convert localized letters to plain ASCII (e.g., 'Měna' → 'Mena').",
            "If the name was created dynamically, verify the input string first.",
        ),
        context="ASCII validation during metadata name processing.",
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
