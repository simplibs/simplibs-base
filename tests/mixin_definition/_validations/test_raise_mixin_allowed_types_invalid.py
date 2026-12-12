import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_allowed_types_invalid
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("allowed", ["int", 5, [int], (int, "x")], ids=["text", "number", "list", "tuple-with-text"])
def test_raise_mixin_allowed_types_invalid_contract(subtests, allowed) -> None:
    cls = type("Probe", (), {"_allowed_types": allowed})

    exc = assert_exception_function(
        subtests,
        raise_mixin_allowed_types_invalid,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR",
        label="_allowed_types",
        expected="UNSET, a type, a non-empty tuple of types, or a union of types.",
        value=allowed,
        problem=(f"Mixin '{cls.__name__}' defines '_allowed_types' with an unsupported value.",),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=("Use UNSET, int, (int, float) or int | float.",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
