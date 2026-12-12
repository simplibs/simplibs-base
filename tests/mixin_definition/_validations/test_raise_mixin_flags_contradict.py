import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_flags_contradict
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    ("first", "second"),
    [("_constant_only", "_composite_only"), ("_mutable_only", "_immutable_only")],
    ids=["constant-composite", "mutable-immutable"],
)
def test_raise_mixin_flags_contradict_contract(subtests, first, second) -> None:
    cls = type("Probe", (), {first: True, second: True})

    exc = assert_exception_function(
        subtests,
        raise_mixin_flags_contradict,
        invalid_params=(cls, first, second),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR",
        label=f"{first} / {second}",
        expected="At most one flag of a pair that excludes the other may be True.",
        value=(first, second),
        problem=(f"Mixin '{cls.__name__}' sets '{first}' and '{second}' to True, and no instance can satisfy both.",),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(f"Keep only one of '{first}' and '{second}'.",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
