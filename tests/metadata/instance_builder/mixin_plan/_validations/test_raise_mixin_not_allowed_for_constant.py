import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_mixin_not_allowed_for_constant
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(("owner_name", "mixin_name"), [("Owner", "Mix"), ("Alpha", "Beta")])
def test_raise_mixin_not_allowed_for_constant_contract(subtests, owner_name, mixin_name) -> None:
    cls = type(owner_name, (), {})
    mixin = type(mixin_name, (), {})

    exc = assert_exception_function(
        subtests,
        raise_mixin_not_allowed_for_constant,
        invalid_params=(cls, mixin),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR",
        label="_composite_only",
        expected="Mixin usable only for composite instances",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' is marked as _composite_only=True and cannot be applied to atomic class '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Use this mixin only when creating composite instances (as_atom=False).",
            "Example:",
            "    MyClass(mixins=(MyMixin,), as_atom=False)\n",
            "If the mixin should support atomic instances, remove the flag:",
            "    _composite_only = False",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
