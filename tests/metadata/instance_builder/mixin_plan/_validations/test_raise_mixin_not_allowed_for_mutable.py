import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_mixin_not_allowed_for_mutable
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(("owner_name", "mixin_name"), [("Owner", "Mix"), ("Alpha", "Beta")])
def test_raise_mixin_not_allowed_for_mutable_contract(subtests, owner_name, mixin_name) -> None:
    cls = type(owner_name, (), {})
    mixin = type(mixin_name, (), {})

    exc = assert_exception_function(
        subtests,
        raise_mixin_not_allowed_for_mutable,
        invalid_params=(cls, mixin),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR",
        label="_immutable_only",
        expected="Mixin usable only for immutable instances",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' is marked as _immutable_only=True and cannot be applied to mutable class '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only when creating immutable instances (mutable=False).",
            "Example:",
            "    MyClass(mixins=(MyMixin,), mutable=False)\n",
            "If the mixin should support mutable instances, remove the flag:",
            "    _immutable_only = False",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
