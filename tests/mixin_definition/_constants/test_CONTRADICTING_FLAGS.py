from simplibs.base.mixin_definition._constants import CONTRADICTING_FLAGS, RESTRICTION_FLAGS


def test_the_contradicting_flags_are_the_two_pairs_in_a_fixed_order() -> None:
    assert CONTRADICTING_FLAGS == (
        ("_constant_only", "_composite_only"),
        ("_mutable_only", "_immutable_only"),
    )


def test_every_name_of_a_pair_is_a_restriction_flag() -> None:
    assert all(name in RESTRICTION_FLAGS for pair in CONTRADICTING_FLAGS for name in pair)
