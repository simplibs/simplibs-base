import pytest
from simplibs.base import InstanceProfile
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._tools import collect_contributions

OWNER = type("Owner", (), {})
PROFILE = InstanceProfile(True, False)
RESERVED = frozenset({"name", "value"})


class Base:
    base_attribute = 1


def mixin(name, contribution=None, **body):
    if contribution is not None:
        body["contribute"] = staticmethod(lambda blueprint, profile: contribution)
    return type(name, (), body)


def test_the_contributions_of_all_mixins_are_merged_with_the_last_mixin_of_the_order_first() -> None:
    child = mixin("Child", {"c": 1})
    parent = mixin("Parent", {"p": 2})

    result = collect_contributions(OWNER, (child, parent), PROFILE, RESERVED, object)

    assert result == {"p": 2, "c": 1}
    assert list(result) == ["p", "c"]


def test_a_mixin_without_contribute_adds_nothing() -> None:
    assert collect_contributions(OWNER, (mixin("Empty"),), PROFILE, RESERVED, object) == {}
    assert collect_contributions(OWNER, (), PROFILE, RESERVED, object) == {}


def test_contribute_receives_the_class_and_the_profile() -> None:
    received = []

    def contribute(blueprint, profile):
        received.append((blueprint, profile))
        return {}

    collect_contributions(OWNER, (mixin("Probe", contribute=staticmethod(contribute)),), PROFILE, RESERVED, object)

    assert received == [(OWNER, PROFILE)]


def test_an_empty_contribution_is_accepted() -> None:
    assert collect_contributions(OWNER, (mixin("Empty", {}),), PROFILE, RESERVED, object) == {}


@pytest.mark.parametrize("data", [[1], (1,), "text", 5], ids=["list", "tuple", "text", "number"])
def test_a_contribution_that_is_not_a_dict_is_refused(data) -> None:
    probe = mixin("Probe", contribute=staticmethod(lambda blueprint, profile: data))

    with pytest.raises(SimpleInitializationError) as caught:
        collect_contributions(OWNER, (probe,), PROFILE, RESERVED, object)

    assert caught.value.error_name == "BASE_MIXINS_CONTRIBUTION_NOT_DICT_ERROR"
    assert caught.value.value == data


def test_a_contribution_with_a_reserved_name_is_refused() -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        collect_contributions(OWNER, (mixin("Probe", {"value": 1, "free": 2}),), PROFILE, RESERVED, object)

    assert caught.value.error_name == "BASE_MIXINS_RESERVED_NAMES_ERROR"
    assert caught.value.value == ("value",)


def test_a_name_contributed_by_two_mixins_is_refused() -> None:
    child = mixin("Child", {"x": 1})
    parent = mixin("Parent", {"x": 2})

    with pytest.raises(SimpleInitializationError) as caught:
        collect_contributions(OWNER, (child, parent), PROFILE, RESERVED, object)

    assert caught.value.error_name == "BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR"
    assert caught.value.value == ("x",)
    assert "contribute of mixin 'Parent'" in str(caught.value.problem)


def test_a_name_that_the_instance_base_class_already_has_is_refused() -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        collect_contributions(OWNER, (mixin("Probe", {"base_attribute": 1}),), PROFILE, RESERVED, Base)

    assert caught.value.error_name == "BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR"
    assert caught.value.value == ("base_attribute",)


def test_a_name_that_the_mixin_itself_already_holds_is_refused() -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        collect_contributions(OWNER, (mixin("Probe", {"own": 1}, own=2),), PROFILE, RESERVED, object)

    assert caught.value.error_name == "BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR"
