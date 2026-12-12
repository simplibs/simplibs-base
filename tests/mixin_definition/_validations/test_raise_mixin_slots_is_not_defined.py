import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_slots_is_not_defined
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    ("body", "held"),
    [({}, None), ({"__slots__": ("a",)}, ("a",)), ({"__slots__": ["a"]}, ["a"])],
    ids=["missing", "not-empty", "list"],
)
def test_raise_mixin_slots_is_not_defined_contract(subtests, body, held) -> None:
    cls = type("Probe", (), body)

    exc = assert_exception_function(
        subtests,
        raise_mixin_slots_is_not_defined,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR",
        label="__slots__",
        expected="Mixin must declare __slots__ = () (empty, own).",
        value=held,
        problem=(
            f"Mixin '{cls.__name__}' does not declare '__slots__ = ()' in its own body.",
            "Mixins hold no state in __slots__; the instance class creates the real slots.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Add __slots__ = () to the mixin body.",
            "Declare instance state through _state_slots = ('_my_slot',).",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
