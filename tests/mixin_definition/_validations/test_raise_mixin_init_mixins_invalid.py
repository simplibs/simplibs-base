import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_init_mixins_invalid
from simplibs.exception.testing import assert_exception_function


def plain_function(self):
    return None


@pytest.mark.parametrize(
    "hook",
    [staticmethod(plain_function), classmethod(plain_function), property(plain_function)],
    ids=["staticmethod", "classmethod", "property"],
)
def test_raise_mixin_init_mixins_invalid_contract(subtests, hook) -> None:
    cls = type("Probe", (), {"init_mixins": hook})

    exc = assert_exception_function(
        subtests,
        raise_mixin_init_mixins_invalid,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR",
        label="init_mixins",
        expected="init_mixins must be a plain function init_mixins(self) -> None.",
        value=hook,
        problem=(f"Mixin '{cls.__name__}' defines 'init_mixins' as something other than a plain function.",),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Define it with def: def init_mixins(self): ...",
            "A staticmethod, a classmethod, a property or any other object is not run as a hook of the instance.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
