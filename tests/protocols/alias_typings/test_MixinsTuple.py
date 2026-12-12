import typing

from simplibs.base.protocols.alias_typings import MixinsTuple


def test_the_alias_stands_for_a_tuple_of_any_length() -> None:
    assert typing.get_origin(MixinsTuple) is tuple
    assert typing.get_args(MixinsTuple)[1] is Ellipsis
