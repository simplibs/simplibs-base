import copy
import pickle
import pytest
from simplibs.base import InstanceBase, SimpleBase, SimpleMixin
from simplibs.base.exceptions import SimpleDefinitionError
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


# --- Copying, user dunder methods and rules of a definition ---

def test_dunder_methods_of_the_declarative_class_take_precedence() -> None:
    from simplibs.base.InstanceBase import _declared_method

    class Declared(SimpleBase):
        __instantiable__ = True

        def __copy__(self):
            return "user"

    probe = object.__new__(type("Probe", (InstanceBase, Declared), {"__instantiable__": True}))

    assert _declared_method(probe, "__copy__") is not None
    assert copy.copy(probe) == "user"


def test_the_state_hook_of_a_child_runs_after_that_of_its_parent() -> None:
    calls = []

    class Parent(SimpleMixin):
        __slots__ = ()

        def _mixin_carry_state(self, source, *, full, memo):
            calls.append("parent")

    class Child(Parent):
        __slots__ = ()

        def _mixin_carry_state(self, source, *, full, memo):
            calls.append("child")

    probe = object.__new__(type("Probe", (Child, InstanceBase), {"__instantiable__": True}))
    probe._carry_state(probe, full=True, memo=None)

    assert calls == ["parent", "child"]


def test_init_mixins_is_refused_in_a_declarative_class() -> None:
    with pytest.raises(SimpleDefinitionError) as error:
        class Declared(SimpleBase):
            def init_mixins(self):
                pass

    assert error.value.error_name == "BASE_META_RESERVED_ATTRIBUTE_ERROR"


def test_a_class_attribute_cannot_be_deleted() -> None:
    with pytest.raises(AttributeError):
        del SimpleBase.__metadata__


def _instance(**methods):
    """An instance whose declarative class follows `InstanceBase` in the MRO, as in a real layer."""

    declared = type("Declared", (SimpleBase,), {"__instantiable__": True, **methods})

    class Probe(InstanceBase, declared):
        __instantiable__ = True

        def __init__(self):
            pass

        def _copy_values(self, source, memo):
            pass

    Probe.__metadata__ = SimpleNamespace(class_name="Probe", blueprint_path="tests.Probe")
    return object.__new__(Probe)


def test_a_copy_is_a_new_instance_of_the_same_class() -> None:
    probe = _instance()

    for copied in (copy.copy(probe), copy.deepcopy(probe)):
        assert copied is not probe
        assert type(copied) is type(probe)


@pytest.mark.parametrize(
    "name, method, call",
    [
        ("__copy__", lambda self: "user", copy.copy),
        ("__deepcopy__", lambda self, memo: "user", copy.deepcopy),
        ("__reduce__", lambda self: (str, ("user",)), lambda probe: str(probe.__reduce__()[1][0])),
        ("__repr__", lambda self: "user", repr),
        ("__str__", lambda self: "user", str),
    ],
    ids=["copy", "deepcopy", "reduce", "repr", "str"],
)
def test_a_dunder_method_of_the_declarative_class_is_used(name, method, call) -> None:
    assert call(_instance(**{name: method})) == "user"


def test_repr_and_str_show_the_value() -> None:
    probe = _instance()
    type(probe)._value = 5

    assert repr(probe) == f"<Probe blueprint='tests.Probe' value=5 id={hex(id(probe))}>"
    assert str(probe) == "Probe"


def test_plain_pickle_is_refused() -> None:
    with pytest.raises(TypeError):
        pickle.dumps(_instance())


def test_there_is_no_declared_method_without_a_declarative_class() -> None:
    from simplibs.base.InstanceBase import _declared_method

    assert _declared_method(InstanceBase(), "__repr__") is None


@pytest.mark.parametrize("extra_slots", [(), ("__dict__",)], ids=["slots", "slots_and_dict"])
def test_a_layer_without_copy_values_keeps_the_value(extra_slots) -> None:
    class Probe(InstanceBase):
        __slots__ = ("_value", *extra_slots)

    original = Probe()
    original._value = [1]

    shallow, deep = copy.copy(original), copy.deepcopy(original)

    assert shallow._value is original._value
    assert deep._value == [1] and deep._value is not original._value
