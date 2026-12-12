import pytest
from simplibs.base import SimpleMixin
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan import validate_mixins_input

OWNER = type("Owner", (), {})


class One(SimpleMixin):
    __slots__ = ()


class Two(SimpleMixin):
    __slots__ = ()


@pytest.mark.parametrize("mixins", [(), (One,), (One, Two), (Two, One)], ids=["empty", "one", "two", "two-swapped"])
def test_a_tuple_of_different_mixins_is_accepted(mixins) -> None:
    assert validate_mixins_input(OWNER, mixins) is None


@pytest.mark.parametrize(
    ("mixins", "error_name"),
    [
        ([One], "BASE_MIXINS_NOT_TUPLE_ERROR"),
        (None, "BASE_MIXINS_NOT_TUPLE_ERROR"),
        (One, "BASE_MIXINS_NOT_TUPLE_ERROR"),
        ((One, 5), "BASE_MIXINS_MIXIN_NOT_CLASS_ERROR"),
        (("One",), "BASE_MIXINS_MIXIN_NOT_CLASS_ERROR"),
        ((One(), ), "BASE_MIXINS_MIXIN_NOT_CLASS_ERROR"),
        ((int,), "BASE_MIXINS_MIXIN_NOT_SIMPLE_MIXIN_ERROR"),
        ((One, dict), "BASE_MIXINS_MIXIN_NOT_SIMPLE_MIXIN_ERROR"),
        ((One, One), "BASE_MIXINS_DUPLICATED_ERROR"),
        ((One, Two, One), "BASE_MIXINS_DUPLICATED_ERROR"),
    ],
    ids=["list", "none", "class", "number-in-tuple", "text-in-tuple", "instance", "int", "dict-after-mixin", "duplicate", "duplicate-apart"],
)
def test_a_wrong_input_is_refused_with_the_error_of_the_rule_it_breaks(mixins, error_name) -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        validate_mixins_input(OWNER, mixins)

    assert caught.value.error_name == error_name
    assert isinstance(caught.value, TypeError)
