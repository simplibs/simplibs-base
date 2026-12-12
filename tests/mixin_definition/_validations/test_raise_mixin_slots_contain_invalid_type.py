import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_slots_contain_invalid_type
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    "slots",
    ["abc", ["a"], ("a", "a"), (1,), ("not valid",)],
    ids=["text", "list", "duplicate", "number", "not-identifier"],
)
def test_raise_mixin_slots_contain_invalid_type_contract(subtests, slots) -> None:
    cls = type("Probe", (), {"_state_slots": slots})

    exc = assert_exception_function(
        subtests,
        raise_mixin_slots_contain_invalid_type,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR",
        label="_state_slots",
        expected="_state_slots must be a tuple of unique valid identifier strings.",
        value=slots,
        problem=(f"Mixin '{cls.__name__}' defines '_state_slots' with an invalid structure.",),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=("Use a tuple of unique strings, e.g. _state_slots = ('_history', '_cursor').",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
