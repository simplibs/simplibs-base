import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_mixin_slot_collision_with_base_class
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("slot_name", ["_history", "cursor", "__x"])
def test_raise_mixin_slot_collision_with_base_class_contract(subtests, slot_name) -> None:
    cls = type("Owner", (), {})
    mixin = type("Mix", (), {})

    exc = assert_exception_function(
        subtests,
        raise_mixin_slot_collision_with_base_class,
        invalid_params=(cls, mixin, slot_name),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR",
        label="_state_slots",
        expected="Mixin state slots distinct from the __slots__ layout of the instance base class",
        value=slot_name,
        problem=(
            f"Mixin '{mixin.__name__}' declares state slot '{slot_name}', which already exists in the instance base class of '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            f"Rename or remove slot '{slot_name}' in mixin '{mixin.__name__}'.",
            f"Example:  _state_slots = ('_{mixin.__name__.lower()}_{slot_name.lstrip('_')}',)",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
