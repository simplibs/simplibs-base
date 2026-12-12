import pytest
from simplibs.base import SimpleMixin
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import validate_mixin_is_simple_base_subclass
from simplibs.exception.testing import assert_exception_function

OWNER = type("Owner", (), {})


class GoodMixin(SimpleMixin):
    __slots__ = ()


@pytest.mark.parametrize("mixin", [int, dict, type("Plain", (), {}), Exception], ids=["int", "dict", "plain", "exception"])
def test_validate_mixin_is_simple_base_subclass_contract(subtests, mixin) -> None:
    cls = OWNER

    exc = assert_exception_function(
        subtests,
        validate_mixin_is_simple_base_subclass,
        invalid_params=(cls, mixin),
        valid_params=(cls, GoodMixin),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_MIXIN_NOT_SIMPLE_MIXIN_ERROR",
        label="mixin",
        expected="Subclass of SimpleMixin",
        value=mixin,
        problem=(
            f"Class '{mixin.__name__}' does not inherit from SimpleMixin and cannot be used as a mixin for '{cls.__name__}'.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Ensure the mixin inherits from SimpleMixin.",
            "Example:",
            "    class MyMixin(SimpleMixin):",
            "        __slots__ = ()\n",
            "If the class is not intended to be a mixin, do not pass it in 'mixins'.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)


def test_simple_mixin_itself_is_accepted() -> None:
    assert validate_mixin_is_simple_base_subclass(OWNER, SimpleMixin) is None
