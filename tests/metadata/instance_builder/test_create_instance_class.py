from simplibs.base import InstanceProfile, SimpleMixin
from simplibs.base.metadata.instance_builder import create_instance
from simplibs.base.metadata.instance_builder.create_instance_class import create_instance_class


def test_the_instance_class_is_named_after_the_class_with_instance_added(layer) -> None:
    class Price(layer.core):
        pass

    instance_cls = create_instance_class(Price, (), InstanceProfile(False, True))

    assert instance_cls.__name__ == "PriceInstance"
    assert instance_cls.__qualname__ == "PriceInstance"


def test_the_instance_class_reports_the_module_of_the_declarative_class(layer) -> None:
    class Price(layer.core):
        pass

    instance_cls = create_instance_class(Price, (), InstanceProfile(False, True))

    assert instance_cls.__module__ == Price.__module__


def test_the_instance_class_derives_from_the_mixins_and_then_from_the_base_class(layer) -> None:
    class First(SimpleMixin):
        __slots__ = ()

    class Second(SimpleMixin):
        __slots__ = ()

    class Price(layer.core):
        pass

    instance_cls = create_instance_class(Price, (First, Second), InstanceProfile(False, True))

    assert instance_cls.__bases__[:2] == (First, Second)
    assert issubclass(instance_cls, layer.instance_base)
    assert len(instance_cls.__bases__) == 3


def test_the_instance_class_carries_the_flags_and_the_order_of_the_mixins(layer) -> None:
    class Child(SimpleMixin):
        __slots__ = ()

    class Price(layer.core):
        pass

    instance_cls = create_instance_class(Price, (Child,), InstanceProfile(True, False))

    assert instance_cls.__instantiable__ is True
    assert instance_cls.__is_constant__ is True
    assert instance_cls.__is_mutable__ is False
    assert instance_cls.__mixins__ == (Child,)


def test_the_instance_class_is_a_runtime_class_that_the_metaclass_does_not_process(layer) -> None:
    class Price(layer.core):
        pass

    instance_cls = create_instance_class(Price, (), InstanceProfile(False, True))

    assert instance_cls.__dict__["__instantiable__"] is True


def test_the_state_slots_of_the_mixins_become_the_slots_of_the_instance_class(layer) -> None:
    class Counter(SimpleMixin):
        __slots__ = ()
        _state_slots = ("_mx_count",)

    class Price(layer.core):
        pass

    instance_cls = create_instance_class(Price, (Counter,), InstanceProfile(False, True))

    assert instance_cls.__slots__ == ("_mx_count",)
    instance = create_instance(Price, mixins=(Counter,), as_atom=False)
    instance._mx_count = 3
    assert instance._mx_count == 3


def test_a_class_is_created_again_on_every_call(layer) -> None:
    class Price(layer.core):
        pass

    profile = InstanceProfile(False, True)

    assert create_instance_class(Price, (), profile) is not create_instance_class(Price, (), profile)
