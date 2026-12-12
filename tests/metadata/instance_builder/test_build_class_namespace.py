from simplibs.base import InstanceProfile
from simplibs.base.metadata.instance_builder.build_class_namespace import build_class_namespace
from simplibs.base.metadata.instance_builder.mixin_plan import EMPTY_MIXIN_PLAN, MixinPlan

STRUCTURE = {"__qualname__", "__instantiable__", "__is_constant__", "__is_mutable__", "__mixins__", "__slots__"}


def test_the_namespace_of_a_plan_without_mixins_holds_only_the_structure() -> None:
    namespace = build_class_namespace("PriceInstance", EMPTY_MIXIN_PLAN, InstanceProfile(True, False))

    assert namespace == {
        "__qualname__": "PriceInstance",
        "__instantiable__": True,
        "__is_constant__": True,
        "__is_mutable__": False,
        "__mixins__": (),
        "__slots__": (),
    }


def test_the_flags_come_from_the_profile() -> None:
    namespace = build_class_namespace("X", EMPTY_MIXIN_PLAN, InstanceProfile(False, True))

    assert namespace["__is_constant__"] is False
    assert namespace["__is_mutable__"] is True


def test_the_order_and_the_state_slots_come_from_the_plan() -> None:
    plan = MixinPlan(order=(int, str), state_slots=("_a", "_b"), contributions={}, init_hooks=())

    namespace = build_class_namespace("X", plan, InstanceProfile(False, True))

    assert namespace["__mixins__"] == (int, str)
    assert namespace["__slots__"] == ("_a", "_b")


def test_the_contributions_of_the_mixins_are_added_to_the_namespace() -> None:
    plan = MixinPlan(order=(), state_slots=(), contributions={"extra": 1, "other": 2}, init_hooks=())

    namespace = build_class_namespace("X", plan, InstanceProfile(False, True))

    assert namespace["extra"] == 1
    assert namespace["other"] == 2
    assert set(namespace) == STRUCTURE | {"extra", "other"}


def test_the_hooks_of_the_plan_become_one_init_mixins_method() -> None:
    calls = []
    plan = MixinPlan(
        order=(),
        state_slots=(),
        contributions={},
        init_hooks=(lambda instance: calls.append(("first", instance)), lambda instance: calls.append(("second", instance))),
    )

    namespace = build_class_namespace("X", plan, InstanceProfile(False, True))
    instance = object()
    namespace["init_mixins"](instance)

    assert calls == [("first", instance), ("second", instance)]


def test_a_plan_without_hooks_adds_no_init_mixins() -> None:
    assert "init_mixins" not in build_class_namespace("X", EMPTY_MIXIN_PLAN, InstanceProfile(False, True))


def test_the_structure_wins_over_a_contribution_of_the_same_name() -> None:
    plan = MixinPlan(order=(), state_slots=(), contributions={"__is_mutable__": "contribution"}, init_hooks=())

    assert build_class_namespace("X", plan, InstanceProfile(False, True))["__is_mutable__"] is True
