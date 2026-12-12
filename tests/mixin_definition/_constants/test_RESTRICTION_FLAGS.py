from simplibs.base.mixin_definition._constants import RESTRICTION_FLAGS


def test_the_restriction_flags_are_the_five_agreed_names_in_a_fixed_order() -> None:
    assert RESTRICTION_FLAGS == (
        "_constant_only",
        "_composite_only",
        "_mutable_only",
        "_immutable_only",
        "_requires_unique_names",
    )
