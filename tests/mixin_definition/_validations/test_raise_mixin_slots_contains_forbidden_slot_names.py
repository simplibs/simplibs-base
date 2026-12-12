import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_slots_contains_forbidden_slot_names
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    ("slots_set", "reserved"),
    [
        ({"meta"}, ("meta",)),
        ({"meta", "__init__", "_mx_ok"}, ("__init__", "meta")),
        ({"__mixins__", "__is_mutable__", "__is_constant__", "__metadata__", "meta", "__init__"},
         ("__init__", "__is_constant__", "__is_mutable__", "__metadata__", "__mixins__", "meta")),
    ],
    ids=["one", "two-and-an-allowed-one", "all-six"],
)
def test_raise_mixin_slots_contains_forbidden_slot_names_contract(subtests, slots_set, reserved) -> None:
    cls = type("Probe", (), {})

    exc = assert_exception_function(
        subtests,
        raise_mixin_slots_contains_forbidden_slot_names,
        invalid_params=(cls, slots_set),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_FORBIDDEN_SLOT_NAMES_ERROR",
        label="_state_slots",
        expected="_state_slots must not contain names reserved by the Simple system.",
        value=reserved,
        problem=(
            f"Mixin '{cls.__name__}' declares reserved names in '_state_slots':",
            *[f"• {name}" for name in reserved],
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            "Rename the listed slots.",
            "Recommended: prefix mixin slots with '_mx_' or '_mixin_'.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
