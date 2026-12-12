import pytest
from simplibs.base import InstanceProfile, SimpleMixin
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._tools import check_requirements
from simplibs.sentinels import UNSET

OWNER = type("Owner", (), {})


def mixin(**flags):
    return type("Probe", (SimpleMixin,), {"__slots__": (), **flags})


REFUSED = [
    (mixin(_constant_only=True), InstanceProfile(False, False), "BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR"),
    (mixin(_composite_only=True), InstanceProfile(True, False), "BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR"),
    (mixin(_mutable_only=True), InstanceProfile(True, False), "BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR"),
    (mixin(_immutable_only=True), InstanceProfile(True, True), "BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR"),
    (mixin(_requires_unique_names=True), InstanceProfile(True, False, UNSET, False), "BASE_MIXINS_UNIQUE_NAMES_REQUIRED_ERROR"),
    (mixin(_allowed_types=int), InstanceProfile(True, False, "text"), "BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR"),
    (mixin(_allowed_types=(int, float)), InstanceProfile(True, False, "text"), "BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR"),
    (mixin(_allowed_types=int | float), InstanceProfile(True, False, "text"), "BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR"),
    (mixin(_allowed_types=int), InstanceProfile(True, False, UNSET), "BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR"),
]
ACCEPTED = [
    (mixin(), InstanceProfile(True, False)),
    (mixin(), InstanceProfile(False, True)),
    (mixin(_constant_only=True), InstanceProfile(True, False)),
    (mixin(_composite_only=True), InstanceProfile(False, False)),
    (mixin(_mutable_only=True), InstanceProfile(True, True)),
    (mixin(_immutable_only=True), InstanceProfile(True, False)),
    (mixin(_requires_unique_names=True), InstanceProfile(True, False, UNSET, True)),
    (mixin(_allowed_types=int), InstanceProfile(True, False, 5)),
    (mixin(_allowed_types=(int, float)), InstanceProfile(True, False, 1.5)),
    (mixin(_allowed_types=int | float), InstanceProfile(True, False, 2)),
]
REFUSED_IDS = [
    "constant-only-on-composite", "composite-only-on-constant", "mutable-only-on-immutable", "immutable-only-on-mutable",
    "unique-names-required", "type", "tuple-of-types", "union-of-types", "no-default",
]


@pytest.mark.parametrize(("probe", "profile", "error_name"), REFUSED, ids=REFUSED_IDS)
def test_a_mixin_whose_requirement_is_not_met_is_refused(probe, profile, error_name) -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        check_requirements(OWNER, (probe,), profile)

    assert caught.value.error_name == error_name
    assert caught.value.value is probe or caught.value.value == profile.default
    assert isinstance(caught.value, TypeError)


@pytest.mark.parametrize(("probe", "profile"), ACCEPTED, ids=[
    "free-atom", "free-composite", "constant-only", "composite-only", "mutable-only", "immutable-only",
    "unique-names", "type", "tuple-of-types", "union-of-types",
])
def test_a_mixin_whose_requirements_are_met_is_accepted(probe, profile) -> None:
    assert check_requirements(OWNER, (probe,), profile) is None


def test_no_mixins_means_nothing_to_check() -> None:
    assert check_requirements(OWNER, (), InstanceProfile(True, False)) is None


def test_every_mixin_in_the_order_is_checked() -> None:
    free = mixin()
    strict = mixin(_mutable_only=True)

    with pytest.raises(SimpleInitializationError) as caught:
        check_requirements(OWNER, (free, strict), InstanceProfile(True, False))

    assert caught.value.error_name == "BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR"
    assert caught.value.value is strict
