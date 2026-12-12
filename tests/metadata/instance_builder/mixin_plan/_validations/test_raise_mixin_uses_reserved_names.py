import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_mixin_uses_reserved_names
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    ("names", "found"),
    [(frozenset({"a"}), ("a",)), (frozenset({"b", "a", "c"}), ("a", "b", "c"))],
    ids=["one", "three-sorted"],
)
def test_raise_mixin_uses_reserved_names_contract(subtests, names, found) -> None:
    cls = type("Owner", (), {})
    mixin = type("Mix", (), {})

    exc = assert_exception_function(
        subtests,
        raise_mixin_uses_reserved_names,
        invalid_params=(cls, mixin, names),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_RESERVED_NAMES_ERROR",
        label="mixin names",
        expected="Mixin attributes and state slots distinct from names reserved by the instance",
        value=found,
        problem=(
            f"Mixin '{mixin.__name__}' uses names reserved by the instance class of '{cls.__name__}':",
            *[f"• {name}" for name in found],
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Rename the listed attributes, slots or contributed names.",
            "Recommended: prefix mixin names with '_mx_' or '_mixin_'.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
