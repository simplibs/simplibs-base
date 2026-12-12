import pytest
from simplibs.base import InstanceProfile
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_mixin_not_support_default_value_type
from simplibs.exception.testing import assert_exception_function
from simplibs.sentinels import UNSET


@pytest.mark.parametrize(
    ("allowed_types", "default_value"),
    [(int, "x"), ((int, str), 1.5), (int | float, "x"), (int, None), (int, UNSET)],
    ids=["type", "tuple", "union", "none-default", "no-default"],
)
def test_raise_mixin_not_support_default_value_type_contract(subtests, allowed_types, default_value) -> None:
    cls = type("Owner", (), {})
    mixin = type("Mix", (), {"_allowed_types": allowed_types})
    profile = InstanceProfile(True, False, default_value)
    if default_value is UNSET:
        problem = (
            f"Mixin '{mixin.__name__}' declares _allowed_types={allowed_types}, but class '{cls.__name__}' has no default value.",
        )
    else:
        problem = (
            f"Mixin '{mixin.__name__}' declares _allowed_types={allowed_types}, but the default value of class '{cls.__name__}' is {default_value!r} ({type(default_value).__name__}).",
        )

    exc = assert_exception_function(
        subtests,
        raise_mixin_not_support_default_value_type,
        invalid_params=(cls, mixin, profile),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR",
        label="_allowed_types",
        expected=f"Default value of type {allowed_types}",
        value=default_value,
        problem=problem,
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only with classes whose default value matches the allowed types.",
            "Or widen the mixin: _allowed_types = (int, str)",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
