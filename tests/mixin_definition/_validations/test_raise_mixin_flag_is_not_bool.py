import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_flag_is_not_bool
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    ("flags", "invalid_items"),
    [
        ({"_constant_only": 1}, (("_constant_only", 1),)),
        ({"_mutable_only": "yes", "_composite_only": None}, (("_composite_only", None), ("_mutable_only", "yes"))),
        ({"_immutable_only": True, "_requires_unique_names": 0}, (("_requires_unique_names", 0),)),
    ],
    ids=["one", "two-in-flag-order", "valid-one-is-left-out"],
)
def test_raise_mixin_flag_is_not_bool_contract(subtests, flags, invalid_items) -> None:
    cls = type("Probe", (), flags)

    exc = assert_exception_function(
        subtests,
        raise_mixin_flag_is_not_bool,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR",
        label="mixin flags",
        expected="All mixin flags must be boolean (True/False).",
        value=invalid_items,
        problem=(
            f"Mixin '{cls.__name__}' defines flags with invalid types:",
            *[f"• {name} = {value!r}" for name, value in invalid_items],
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=("Set each flag to True or False, or remove it from the mixin.",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
