import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_mixin_not_allowed_for_immutable
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(("owner_name", "mixin_name"), [("Owner", "Mix"), ("Alpha", "Beta")])
def test_raise_mixin_not_allowed_for_immutable_contract(subtests, owner_name, mixin_name) -> None:
    cls = type(owner_name, (), {})
    mixin = type(mixin_name, (), {})

    exc = assert_exception_function(
        subtests,
        raise_mixin_not_allowed_for_immutable,
        invalid_params=(cls, mixin),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR",
        label="_mutable_only",
        expected="Mixin usable only for mutable instances",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' is marked as _mutable_only=True and cannot be applied to immutable class '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only when creating mutable instances (mutable=True).",
            "Example:",
            "    MyClass(mixins=(MyMixin,), mutable=True)\n",
            "If the mixin should support immutable instances, remove the flag:",
            "    _mutable_only = False",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
