import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata._validations import raise_attribute_already_set
from simplibs.exception.testing import assert_exception_function


class Gamma:
    _type = int
    _default = "held"


@pytest.mark.parametrize(
    ("attr_name", "new_value", "current_value"),
    [("_type", str, int), ("_default", 5, "held")],
    ids=["type", "default"],
)
def test_raise_attribute_already_set_contract(subtests, attr_name, new_value, current_value) -> None:
    class_name = "Gamma"

    exc = assert_exception_function(
        subtests,
        raise_attribute_already_set,
        invalid_params=(Gamma, attr_name, new_value),
        exception_type=SimpleDefinitionError,
        error_name="BASE_META_ATTRIBUTE_ALREADY_SET_ERROR",
        label=attr_name,
        value=new_value,
        problem=(
            f"Attribute '{attr_name}' on class '{class_name}' is already initialized and locked with value: {current_value!r}.",
        ),
        expected="Write-once class-level attributes",
        how_to_fix=(
            "Class-level blueprint attributes in the Simple system follow a strict 'Write-Once' policy.",
            "Do not modify structural or configuration attributes after they have been initialized.",
            "If dynamic state is required, use instance-level attributes instead of class-level blueprints.",
            "Review the execution path to identify why a second write was attempted.",
        ),
        context=f"Attempted to overwrite attribute '{attr_name}' on definition class '{class_name}'.",
        exception=AttributeError,
        verbose=False,
    )

    assert isinstance(exc, AttributeError)
