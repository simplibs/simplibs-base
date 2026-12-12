import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import validate_mixin_is_class
from simplibs.exception.testing import assert_exception_function

OWNER = type("Owner", (), {})


@pytest.mark.parametrize("mixin", [5, "text", None, [int], (int,), lambda: None], ids=["number", "text", "none", "list", "tuple", "function"])
def test_validate_mixin_is_class_contract(subtests, mixin) -> None:
    cls = OWNER

    exc = assert_exception_function(
        subtests,
        validate_mixin_is_class,
        invalid_params=(cls, mixin),
        valid_params=(cls, int),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_MIXIN_NOT_CLASS_ERROR",
        label="mixin",
        expected="Class derived from SimpleMixin",
        value=mixin,
        problem=(
            f"Object '{mixin!r}' is not a class and cannot be used as a mixin for '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin!r})",
        how_to_fix=(
            "Pass a class, not an instance or other object.",
            "Correct usage:",
            "    MyClass(mixins=(MyMixin,), as_atom=False)",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
