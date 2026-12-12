from simplibs.base.metadata.instance_builder.mixin_plan import EMPTY_MIXIN_PLAN, MixinPlan


def test_the_empty_plan_is_a_plan_with_nothing_in_it() -> None:
    assert isinstance(EMPTY_MIXIN_PLAN, MixinPlan)
    assert EMPTY_MIXIN_PLAN.order == ()
    assert EMPTY_MIXIN_PLAN.state_slots == ()
    assert EMPTY_MIXIN_PLAN.contributions == {}
    assert EMPTY_MIXIN_PLAN.init_hooks == ()
