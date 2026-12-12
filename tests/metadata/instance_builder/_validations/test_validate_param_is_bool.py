import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder._validations import validate_param_is_bool
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("param_name", ["as_atom", "mutable"])
@pytest.mark.parametrize(
    "value",
    [0, 1, "yes", None, 1.0, (), [True]],
    ids=["zero", "one", "text", "none", "float", "tuple", "list"],
)
def test_validate_param_is_bool_contract(subtests, param_name, value) -> None:
    exc = assert_exception_function(
        subtests,
        validate_param_is_bool,
        invalid_params=(param_name, value),
        valid_params=(param_name, True),
        exception_type=SimpleInitializationError,
        error_name="BASE_INSTANCE_PARAM_NOT_BOOL_ERROR",
        label=param_name,
        value=value,
        problem=(
            f"Parameter '{param_name}' is not bool. Received: {value!r} ({type(value).__name__}).",
        ),
        expected="Boolean value (True or False)",
        how_to_fix=(
            "Set the parameter to True or False.",
            "Example:",
            f"    MyClass({param_name}=True)",
        ),
        context=f"create_instance(..., {param_name}=...)",
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)


def test_false_is_accepted_like_true() -> None:
    assert validate_param_is_bool("mutable", False) is None
