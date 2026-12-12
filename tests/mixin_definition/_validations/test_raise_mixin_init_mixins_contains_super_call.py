import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_init_mixins_contains_super_call
from simplibs.exception.testing import assert_exception_function


def init_with_super(self) -> None:
    super().init_mixins()


def init_with_other_name(self) -> None:
    self.other()


@pytest.mark.parametrize("hook", [init_with_super, init_with_other_name], ids=["super", "other"])
def test_raise_mixin_init_mixins_contains_super_call_contract(subtests, hook) -> None:
    cls = type("Probe", (), {"init_mixins": hook})

    exc = assert_exception_function(
        subtests,
        raise_mixin_init_mixins_contains_super_call,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_SUPER_IN_INIT_MIXINS_ERROR",
        label="init_mixins",
        expected="init_mixins must NOT call super().",
        value=hook,
        problem=(
            f"Mixin '{cls.__name__}' calls super() inside 'init_mixins'.",
            "The engine already runs every init_mixins hook, parents first, exactly once.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=("Remove the super() call and initialize only the own _state_slots.",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
