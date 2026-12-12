import dataclasses

import pytest
from simplibs.base import InstanceProfile
from simplibs.sentinels import UNSET


def test_the_profile_has_four_fields_in_a_fixed_order() -> None:
    assert [field.name for field in dataclasses.fields(InstanceProfile)] == ["is_atom", "mutable", "default", "names_unique"]


def test_the_default_and_the_unique_names_have_their_defaults() -> None:
    profile = InstanceProfile(True, False)

    assert profile.is_atom is True
    assert profile.mutable is False
    assert profile.default is UNSET
    assert profile.names_unique is True


def test_every_field_can_be_given_by_name() -> None:
    profile = InstanceProfile(is_atom=False, mutable=True, default=5, names_unique=False)

    assert (profile.is_atom, profile.mutable, profile.default, profile.names_unique) == (False, True, 5, False)


@pytest.mark.parametrize("field_name", ["is_atom", "mutable", "default", "names_unique"])
def test_a_field_cannot_be_changed(field_name) -> None:
    profile = InstanceProfile(True, True)

    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(profile, field_name, 1)


def test_the_profile_has_no_dict() -> None:
    assert not hasattr(InstanceProfile(True, True), "__dict__")


def test_equal_profiles_are_equal_and_have_one_hash() -> None:
    first = InstanceProfile(True, False, 3)
    second = InstanceProfile(True, False, 3)

    assert first == second
    assert hash(first) == hash(second)
    assert len({first, second}) == 1


@pytest.mark.parametrize(
    "other",
    [InstanceProfile(False, False, 3), InstanceProfile(True, True, 3), InstanceProfile(True, False, 4), InstanceProfile(True, False, 3, False)],
    ids=["is_atom", "mutable", "default", "names_unique"],
)
def test_a_profile_that_differs_in_one_field_is_not_equal(other) -> None:
    assert InstanceProfile(True, False, 3) != other
