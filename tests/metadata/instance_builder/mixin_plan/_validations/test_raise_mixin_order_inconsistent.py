import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_mixin_order_inconsistent
from simplibs.exception.testing import assert_exception_function

FIRST = type("First", (), {})
SECOND = type("Second", (), {})


@pytest.mark.parametrize("mixins", [(FIRST,), (FIRST, SECOND), (SECOND, FIRST)], ids=["one", "two", "two-reversed"])
def test_raise_mixin_order_inconsistent_contract(subtests, mixins) -> None:
    cls = type("Owner", (), {})
    names = ", ".join(m.__name__ for m in mixins)

    exc = assert_exception_function(
        subtests,
        raise_mixin_order_inconsistent,
        invalid_params=(cls, mixins),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_ORDER_INCONSISTENT_ERROR",
        label="mixins order",
        expected="Order in which every mixin precedes its own parents",
        value=mixins,
        problem=(
            f"The order ({names}) places a mixin before one of its subclasses.",
            "A mixin must come before its parents; the first mixin has the highest priority.",
        ),
        context=f"create_instance(cls={cls.__name__})",
        how_to_fix=("Put the more specific mixin first, e.g. (Child, Parent), or list only the child.",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
