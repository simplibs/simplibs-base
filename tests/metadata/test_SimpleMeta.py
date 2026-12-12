import pytest
from simplibs.base import InstanceBase, SimpleMeta
from simplibs.base.exceptions import SimpleDefinitionError, SimpleInitializationError
from simplibs.sentinels import UNSET


def test_a_core_class_gets_no_metadata(layer) -> None:
    assert layer.core.meta is UNSET


def test_a_runtime_class_gets_no_metadata(layer) -> None:
    class Runtime(layer.core):
        __instantiable__ = True

    assert Runtime.meta is UNSET


def test_a_declared_class_gets_the_metadata_of_its_process(layer) -> None:
    class Price(layer.core):
        pass

    assert isinstance(Price.meta, layer.process)
    assert Price.meta.owner_class is Price
    assert Price.meta is Price.__metadata__


def test_a_class_with_an_invalid_name_is_refused_when_it_is_declared(layer) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        type("Bad_Name", (layer.core,), {})

    assert caught.value.error_name == "BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR"


def test_the_core_marker_is_read_from_the_own_body_of_the_class_only(layer) -> None:
    class Price(layer.core):
        pass

    assert layer.core.is_core_class is True
    assert Price.is_core_class is False
    assert Price.is_instantiable_class is False


def test_the_runtime_marker_is_read_from_the_own_body_of_the_class_only(layer) -> None:
    class Runtime(layer.core):
        __instantiable__ = True

    class Child(Runtime):
        pass

    assert Runtime.is_instantiable_class is True
    assert Child.is_instantiable_class is False


def test_an_attribute_that_a_class_already_holds_cannot_be_overwritten(layer) -> None:
    class Price(layer.core):
        _type = int

    with pytest.raises(SimpleDefinitionError) as caught:
        Price._type = str

    assert caught.value.error_name == "BASE_META_ATTRIBUTE_ALREADY_SET_ERROR"
    assert isinstance(caught.value, AttributeError)
    assert Price._type is int


def test_a_new_attribute_can_be_set_once(layer) -> None:
    class Price(layer.core):
        pass

    Price.extra = 1

    assert Price.extra == 1
    with pytest.raises(SimpleDefinitionError):
        Price.extra = 2


def test_an_attribute_of_the_parent_can_be_set_on_the_child_once(layer) -> None:
    class Parent(layer.core):
        shared = 1

    class Child(Parent):
        pass

    Child.shared = 2

    assert Child.shared == 2
    assert Parent.shared == 1


def test_the_repr_of_the_core_class_marks_it_as_a_system_base(layer) -> None:
    assert repr(layer.core) == "<class Layer (System Base)>"


def test_the_repr_of_a_declared_class_shows_its_blueprint(layer) -> None:
    class Price(layer.core):
        pass

    assert repr(Price) == "<PriceBlueprint blueprint='Price'>"


def test_the_text_of_a_class_is_its_name(layer) -> None:
    class Price(layer.core):
        pass

    assert str(Price) == "Price"
    assert str(layer.core) == "Layer"


def test_the_arguments_of_a_call_are_keyword_only(layer) -> None:
    class Price(layer.core):
        pass

    with pytest.raises(TypeError):
        Price((), True, True)


def test_a_call_with_no_arguments_builds_a_mutable_composite_instance_without_mixins(layer) -> None:
    class Price(layer.core):
        pass

    instance = Price()

    assert type(instance).__name__ == "PriceInstance"
    assert type(instance).__is_constant__ is False
    assert type(instance).__is_mutable__ is True
    assert type(instance).__mixins__ == ()
    assert isinstance(instance, InstanceBase)


def test_the_arguments_of_a_call_reach_the_instance_class(layer) -> None:
    class Price(layer.core):
        pass

    instance = Price(as_atom=True, mutable=False)

    assert type(instance).__is_constant__ is True
    assert type(instance).__is_mutable__ is False


def test_a_call_of_a_core_class_is_refused(layer) -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        layer.core()

    assert caught.value.error_name == "BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR"


def test_the_metaclass_is_a_type(layer) -> None:
    assert issubclass(SimpleMeta, type)
    assert isinstance(layer.core, SimpleMeta)


def test_a_class_with_the_metaclass_but_no_metadata_process_is_refused() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:

        class Loose(metaclass=SimpleMeta):
            pass

    assert caught.value.error_name == "BASE_META_PROCESS_NOT_SET_ERROR"
    assert isinstance(caught.value, TypeError)
