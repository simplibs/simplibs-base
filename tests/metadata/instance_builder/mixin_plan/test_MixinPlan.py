import dataclasses

import pytest
from simplibs.base.metadata.instance_builder.mixin_plan import MixinPlan


def test_the_plan_has_four_fields_in_a_fixed_order() -> None:
    assert [field.name for field in dataclasses.fields(MixinPlan)] == ["order", "state_slots", "contributions", "init_hooks"]


def test_the_plan_keeps_what_it_is_given() -> None:
    hooks = (print,)
    plan = MixinPlan(order=(int,), state_slots=("_a",), contributions={"x": 1}, init_hooks=hooks)

    assert plan.order == (int,)
    assert plan.state_slots == ("_a",)
    assert plan.contributions == {"x": 1}
    assert plan.init_hooks == hooks


@pytest.mark.parametrize("field_name", ["order", "state_slots", "contributions", "init_hooks"])
def test_a_field_of_the_plan_cannot_be_changed(field_name) -> None:
    plan = MixinPlan((), (), {}, ())

    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(plan, field_name, 1)


def test_the_plan_has_no_dict() -> None:
    assert not hasattr(MixinPlan((), (), {}, ()), "__dict__")
