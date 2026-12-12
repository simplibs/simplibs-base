import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import validate_mixins_is_tuple
from simplibs.exception.testing import assert_exception_function

OWNER = type("Owner", (), {})


@pytest.mark.parametrize("mixins", [[], [int], "abc", None, {1}, int], ids=["list", "list-of-class", "text", "none", "set", "class"])
def test_validate_mixins_is_tuple_contract(subtests, mixins) -> None:
    cls = OWNER

    exc = assert_exception_function(
        subtests,
        validate_mixins_is_tuple,
        invalid_params=(cls, mixins),
        valid_params=(cls, ()),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_NOT_TUPLE_ERROR",
        label="mixins",
        expected="Tuple of classes derived from SimpleMixin",
        value=mixins,
        problem=(
            f"Parameter 'mixins' must be a tuple. Received: {mixins!r} ({type(mixins).__name__}).",
        ),
        context=f"create_instance(cls={cls.__name__})",
        how_to_fix=(
            "Pass a tuple, even for a single mixin:",
            "    MyClass(mixins=(MyMixin,))",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)


def test_any_tuple_is_accepted_even_with_wrong_content() -> None:
    assert validate_mixins_is_tuple(OWNER, (1, "x")) is None
