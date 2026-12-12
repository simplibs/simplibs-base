from simplibs.base.metadata.instance_builder.mixin_plan._tools._find_collisions import _find_collisions


class Base:
    base_attribute = 1


class Child(Base):
    pass


class MixOne:
    own_attribute = 1
    _state_slots = ("_slot_one",)


class MixTwo:
    pass


def test_a_name_already_contributed_by_another_mixin_is_reported_with_that_mixin() -> None:
    result = _find_collisions({"a": 1}, (), object, {"a": "Earlier"})

    assert result == {"a": "contribute of mixin 'Earlier'"}


def test_a_name_held_by_a_mixin_attribute_is_reported_with_that_mixin() -> None:
    assert _find_collisions({"own_attribute": 1}, (MixTwo, MixOne), object, {}) == {"own_attribute": "'MixOne'"}


def test_a_name_held_by_a_state_slot_of_a_mixin_is_reported_with_that_mixin() -> None:
    assert _find_collisions({"_slot_one": 1}, (MixOne,), object, {}) == {"_slot_one": "'MixOne'"}


def test_a_name_held_by_the_instance_base_class_is_reported_with_the_class_that_defines_it() -> None:
    assert _find_collisions({"base_attribute": 1}, (), Child, {}) == {"base_attribute": "'Base'"}


def test_the_names_of_object_are_not_reported() -> None:
    assert _find_collisions({"__init__": 1, "__repr__": 1}, (), Child, {}) == {}


def test_the_earlier_contribution_wins_over_a_mixin_attribute_and_a_mixin_wins_over_the_base_class() -> None:
    class BothMix:
        base_attribute = 1
        own_attribute = 1

    result = _find_collisions(
        {"base_attribute": 1, "own_attribute": 2, "free": 3},
        (BothMix,),
        Child,
        {"own_attribute": "Earlier"},
    )

    assert result == {"base_attribute": "'BothMix'", "own_attribute": "contribute of mixin 'Earlier'"}


def test_no_collision_gives_an_empty_dict() -> None:
    assert _find_collisions({"free": 1}, (MixOne,), Child, {}) == {}
    assert _find_collisions({}, (MixOne,), Child, {"a": "x"}) == {}
