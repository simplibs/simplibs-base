import pytest
from simplibs.base import SimpleMixin
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.sentinels import UNSET


def test_a_mixin_holds_no_state_and_has_no_restrictions_by_default() -> None:
    assert SimpleMixin.__slots__ == ()
    assert SimpleMixin._state_slots == ()
    assert SimpleMixin._constant_only is False
    assert SimpleMixin._composite_only is False
    assert SimpleMixin._mutable_only is False
    assert SimpleMixin._immutable_only is False
    assert SimpleMixin._requires_unique_names is False
    assert SimpleMixin._allowed_types is UNSET


def test_the_default_init_hook_does_nothing() -> None:
    class Plain(SimpleMixin):
        __slots__ = ()

    assert Plain().init_mixins() is None


def test_the_default_contribution_is_an_empty_dict_and_works_without_an_instance() -> None:
    assert SimpleMixin.contribute(object(), object()) == {}
    assert isinstance(SimpleMixin.__dict__["contribute"], staticmethod)


def test_a_mixin_that_follows_the_rules_can_be_written() -> None:
    class Counter(SimpleMixin):
        __slots__ = ()
        _state_slots = ("_mx_count",)
        _constant_only = True

    assert Counter._state_slots == ("_mx_count",)
    assert issubclass(Counter, SimpleMixin)


def test_a_mixin_that_breaks_the_rules_is_refused_when_it_is_written() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        class NoSlots(SimpleMixin):
            pass

    assert caught.value.error_name == "BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR"
    assert isinstance(caught.value, TypeError)


def test_a_runtime_class_marked_as_instantiable_is_not_checked() -> None:
    class Runtime(SimpleMixin):
        __instantiable__ = True

    assert Runtime.__instantiable__ is True


def test_the_runtime_marker_is_not_inherited_by_the_next_class() -> None:
    class Runtime(SimpleMixin):
        __instantiable__ = True

    with pytest.raises(SimpleDefinitionError) as caught:
        class Child(Runtime):
            pass

    assert caught.value.error_name == "BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR"


def test_the_keyword_arguments_of_a_subclass_reach_the_parent_hook() -> None:
    with pytest.raises(TypeError):
        class WithKeyword(SimpleMixin, option=1):
            __slots__ = ()
