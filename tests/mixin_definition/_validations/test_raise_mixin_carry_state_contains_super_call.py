from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_carry_state_contains_super_call
from simplibs.exception.testing import assert_exception_function


class Probe:
    def _mixin_carry_state(self):
        pass


def test_raise_mixin_carry_state_contains_super_call_contract(subtests) -> None:
    exc = assert_exception_function(
        subtests,
        raise_mixin_carry_state_contains_super_call,
        invalid_params=(Probe,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_CARRY_STATE_SUPER_CALL_ERROR",
        verbose=False,
    )

    assert isinstance(exc, TypeError)
