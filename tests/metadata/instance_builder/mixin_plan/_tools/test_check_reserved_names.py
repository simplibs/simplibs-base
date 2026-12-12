import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._tools import check_reserved_names

OWNER = type("Owner", (), {})
RESERVED = frozenset({"name", "value", "meta"})


def test_a_mixin_that_uses_no_reserved_name_is_accepted() -> None:
    probe = type("Probe", (), {"free": 1, "_state_slots": ("_mx_free",)})

    assert check_reserved_names(OWNER, (probe,), RESERVED) is None


def test_no_mixins_means_nothing_to_check() -> None:
    assert check_reserved_names(OWNER, (), RESERVED) is None


@pytest.mark.parametrize(
    ("body", "found"),
    [
        ({"name": 1}, ("name",)),
        ({"_state_slots": ("value",)}, ("value",)),
        ({"meta": 1, "_state_slots": ("name",), "free": 2}, ("meta", "name")),
    ],
    ids=["attribute", "state-slot", "both-sorted"],
)
def test_a_mixin_that_uses_a_reserved_name_is_refused_with_the_names_found(body, found) -> None:
    probe = type("Probe", (), body)

    with pytest.raises(SimpleInitializationError) as caught:
        check_reserved_names(OWNER, (probe,), RESERVED)

    assert caught.value.error_name == "BASE_MIXINS_RESERVED_NAMES_ERROR"
    assert caught.value.value == found
    assert isinstance(caught.value, TypeError)


def test_every_mixin_in_the_order_is_checked() -> None:
    clean = type("Clean", (), {})
    dirty = type("Dirty", (), {"name": 1})

    with pytest.raises(SimpleInitializationError) as caught:
        check_reserved_names(OWNER, (clean, dirty), RESERVED)

    assert caught.value.value == ("name",)
    assert "Dirty" in str(caught.value.problem)
