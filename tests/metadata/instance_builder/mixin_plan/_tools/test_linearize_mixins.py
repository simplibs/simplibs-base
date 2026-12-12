import pytest
from simplibs.base import SimpleMixin
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._tools import linearize_mixins

OWNER = type("Owner", (), {})


class Parent(SimpleMixin):
    __slots__ = ()


class Child(Parent):
    __slots__ = ()


class Other(SimpleMixin):
    __slots__ = ()


class Left(Parent):
    __slots__ = ()


class Right(Parent):
    __slots__ = ()


@pytest.mark.parametrize(
    ("mixins", "expected"),
    [
        ((), ()),
        ((Other,), (Other,)),
        ((Parent, Other), (Parent, Other)),
        ((Other, Parent), (Other, Parent)),
        ((Child,), (Child, Parent)),
        ((Child, Other), (Child, Parent, Other)),
        ((Child, Parent), (Child, Parent)),
        ((Left, Right), (Left, Right, Parent)),
        ((Right, Left), (Right, Left, Parent)),
    ],
    ids=["none", "one", "two-free", "two-free-swapped", "child", "child-and-free", "child-and-parent", "diamond", "diamond-swapped"],
)
def test_the_mixins_are_ordered_with_every_mixin_before_its_parents(mixins, expected) -> None:
    assert linearize_mixins(OWNER, mixins) == expected


def test_neither_object_nor_the_base_mixin_is_in_the_result() -> None:
    result = linearize_mixins(OWNER, (Child, Other))

    assert object not in result
    assert SimpleMixin not in result


def test_the_result_is_a_tuple() -> None:
    assert type(linearize_mixins(OWNER, (Child,))) is tuple


@pytest.mark.parametrize("mixins", [(Parent, Child), (Parent, Other, Child)], ids=["parent-first", "parent-first-with-free"])
def test_a_parent_listed_before_its_child_is_refused(mixins) -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        linearize_mixins(OWNER, mixins)

    assert caught.value.error_name == "BASE_MIXINS_ORDER_INCONSISTENT_ERROR"
    assert isinstance(caught.value, TypeError)
