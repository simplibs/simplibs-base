import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_invalid_contribution
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("data", [None, [1], (1,), "text", 5], ids=["none", "list", "tuple", "text", "number"])
def test_raise_invalid_contribution_contract(subtests, data) -> None:
    cls = type("Owner", (), {})
    mixin = type("Mix", (), {})

    exc = assert_exception_function(
        subtests,
        raise_invalid_contribution,
        invalid_params=(cls, mixin, data),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_CONTRIBUTION_NOT_DICT_ERROR",
        label="contribute() result",
        expected="contribute(blueprint, profile) returning a dict of attributes",
        value=data,
        problem=(
            f"Mixin '{mixin.__name__}' contribute() returned {type(data).__name__} instead of dict.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=("Return a dict mapping attribute names to values (properties, methods, constants).",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
