import pytest
from simplibs.base import InstanceProfile, SimpleMixin
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan import EMPTY_MIXIN_PLAN, MixinPlan, resolve_mixins

OWNER = type("Owner", (), {})
PROFILE = InstanceProfile(True, False)


class InstanceBase:
    __reserved_names__ = frozenset({"name", "value"})
    __slots__ = ("_taken",)


def hook_parent(instance) -> None:
    return None


def hook_child(instance) -> None:
    return None


class Parent(SimpleMixin):
    __slots__ = ()
    _state_slots = ("_mx_parent",)
    init_mixins = hook_parent
    contribute = staticmethod(lambda blueprint, profile: {"parent_name": 1})


class Child(Parent):
    __slots__ = ()
    _state_slots = ("_mx_child",)
    init_mixins = hook_child
    contribute = staticmethod(lambda blueprint, profile: {"child_name": 2})


class Silent(SimpleMixin):
    __slots__ = ()


def test_no_mixins_give_the_shared_empty_plan() -> None:
    assert resolve_mixins(OWNER, (), PROFILE, InstanceBase) is EMPTY_MIXIN_PLAN


def test_the_plan_holds_the_order_the_slots_the_contributions_and_the_hooks() -> None:
    plan = resolve_mixins(OWNER, (Child,), PROFILE, InstanceBase)

    assert isinstance(plan, MixinPlan)
    assert plan.order == (Child, Parent)
    assert plan.state_slots == ("_mx_child", "_mx_parent")
    assert plan.contributions == {"parent_name": 1, "child_name": 2}
    assert plan.init_hooks == (hook_parent, hook_child)


def test_only_mixins_with_their_own_init_hook_add_a_hook() -> None:
    plan = resolve_mixins(OWNER, (Silent, Parent), PROFILE, InstanceBase)

    assert plan.init_hooks == (hook_parent,)


def test_a_mixin_without_hook_that_inherits_one_adds_no_hook_of_its_own() -> None:
    class Inheriting(Parent):
        __slots__ = ()

    plan = resolve_mixins(OWNER, (Inheriting,), PROFILE, InstanceBase)

    assert plan.order == (Inheriting, Parent)
    assert plan.init_hooks == (hook_parent,)


@pytest.mark.parametrize(
    ("mixins", "profile", "error_name"),
    [
        ((Parent, Child), PROFILE, "BASE_MIXINS_ORDER_INCONSISTENT_ERROR"),
        ((type("Strict", (SimpleMixin,), {"__slots__": (), "_mutable_only": True}),), PROFILE, "BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR"),
        ((type("Reserving", (SimpleMixin,), {"__slots__": (), "name": 1}),), PROFILE, "BASE_MIXINS_RESERVED_NAMES_ERROR"),
        ((type("Slotting", (SimpleMixin,), {"__slots__": (), "_state_slots": ("_taken",)}),), PROFILE, "BASE_MIXINS_SLOT_COLLISION_WITH_BASE_CLASS_ERROR"),
        ((type("Contributing", (SimpleMixin,), {"__slots__": (), "contribute": staticmethod(lambda blueprint, profile: {"value": 1})}),), PROFILE, "BASE_MIXINS_RESERVED_NAMES_ERROR"),
    ],
    ids=["order", "requirement", "reserved-attribute", "slot-of-base", "reserved-contribution"],
)
def test_a_mixin_that_cannot_be_combined_is_refused_with_its_own_error(mixins, profile, error_name) -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        resolve_mixins(OWNER, mixins, profile, InstanceBase)

    assert caught.value.error_name == error_name
