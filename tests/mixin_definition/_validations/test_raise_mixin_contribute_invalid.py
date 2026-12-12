import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_contribute_invalid
from simplibs.exception.testing import assert_exception_function


def plain_function(blueprint, profile):
    return {}


@pytest.mark.parametrize(
    "contribute",
    [plain_function, classmethod(plain_function), lambda blueprint, profile: {}],
    ids=["function", "classmethod", "lambda"],
)
def test_raise_mixin_contribute_invalid_contract(subtests, contribute) -> None:
    cls = type("Probe", (), {"contribute": contribute})

    exc = assert_exception_function(
        subtests,
        raise_mixin_contribute_invalid,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_CONTRIBUTE_INVALID_ERROR",
        label="contribute",
        expected="contribute must be a staticmethod(blueprint, profile) -> dict.",
        value=contribute,
        problem=(f"Mixin '{cls.__name__}' defines 'contribute' without @staticmethod.",),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=("Decorate it: @staticmethod def contribute(blueprint, profile): return {...}",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
