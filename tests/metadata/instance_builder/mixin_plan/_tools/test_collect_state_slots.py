import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._tools import collect_state_slots

OWNER = type("Owner", (), {})


class PlainBase:
    __slots__ = ("_taken", "_also_taken")


class ChildBase(PlainBase):
    __slots__ = ("_deeper",)


class StringSlotBase:
    __slots__ = "_single"


def mixin(name, *slots):
    return type(name, (), {"_state_slots": slots} if slots else {})


def test_the_slots_of_every_mixin_are_collected_in_the_order_of_the_mixins() -> None:
    first = mixin("First", "_a", "_b")
    second = mixin("Second", "_c")

    assert collect_state_slots(OWNER, (first, second), object) == ("_a", "_b", "_c")


def test_a_mixin_without_slots_adds_nothing() -> None:
    assert collect_state_slots(OWNER, (mixin("Empty"),), object) == ()
    assert collect_state_slots(OWNER, (), object) == ()


def test_the_result_is_a_tuple() -> None:
    assert type(collect_state_slots(OWNER, (mixin("First", "_a"),), object)) is tuple


@pytest.mark.parametrize("base_class", [PlainBase, ChildBase, StringSlotBase], ids=["own", "inherited", "single-text"])
def test_a_slot_that_already_exists_in_the_base_class_is_refused(base_class) -> None:
    taken = {PlainBase: "_taken", ChildBase: "_taken", StringSlotBase: "_single"}[base_class]

    with pytest.raises(SimpleInitializationError) as caught:
        collect_state_slots(OWNER, (mixin("First", taken),), base_class)

    assert caught.value.error_name == "BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR"
    assert caught.value.value == taken
    assert isinstance(caught.value, TypeError)


def test_the_slot_of_the_deepest_base_class_is_also_taken() -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        collect_state_slots(OWNER, (mixin("First", "_deeper"),), ChildBase)

    assert caught.value.error_name == "BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR"


def test_the_same_slot_in_two_mixins_is_refused() -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        collect_state_slots(OWNER, (mixin("First", "_a"), mixin("Second", "_a")), object)

    assert caught.value.error_name == "BASE_MIXINS_SLOT_COLLISION_ERROR"
    assert caught.value.value == "_a"
    assert "Second" in str(caught.value.problem)


def test_the_same_slot_twice_inside_one_mixin_is_refused() -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        collect_state_slots(OWNER, (mixin("First", "_a", "_a"),), object)

    assert caught.value.error_name == "BASE_MIXINS_SLOT_COLLISION_ERROR"
