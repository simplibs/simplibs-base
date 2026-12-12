import weakref
from types import SimpleNamespace

from simplibs.base import InstanceBase
from simplibs.base._constants import FORBIDDEN_NAMES


class Probe(InstanceBase):
    __slots__ = ("_value",)
    __metadata__ = SimpleNamespace(class_name="Probe", blueprint_path="Probe(Parent)")


def test_the_instance_base_has_the_agreed_markers() -> None:
    assert InstanceBase.__slots__ == ("__weakref__",)
    assert InstanceBase.__instantiable__ is True
    assert InstanceBase.__reserved_names__ is FORBIDDEN_NAMES


def test_the_default_init_hook_does_nothing() -> None:
    assert Probe().init_mixins() is None


def test_meta_is_the_metadata_of_the_class_of_the_instance() -> None:
    assert Probe().meta is Probe.__metadata__


def test_the_text_of_an_instance_is_the_name_of_its_class() -> None:
    assert str(Probe()) == "Probe"


def test_the_repr_shows_the_class_the_blueprint_the_value_and_the_id() -> None:
    instance = Probe()
    instance._value = 5

    assert repr(instance) == f"<Probe blueprint='Probe(Parent)' value=5 id={hex(id(instance))}>"


def test_the_repr_of_an_instance_without_a_value_shows_empty() -> None:
    instance = Probe()

    assert repr(instance) == f"<Probe blueprint='Probe(Parent)' value=EMPTY id={hex(id(instance))}>"


def test_the_repr_uses_the_repr_of_the_value() -> None:
    instance = Probe()
    instance._value = "text"

    assert "value='text'" in repr(instance)


def test_an_instance_can_be_weakly_referenced() -> None:
    instance = Probe()

    assert weakref.ref(instance)() is instance
