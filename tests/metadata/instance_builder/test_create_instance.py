import pytest
from simplibs.base import SimpleMixin
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder import create_instance


def test_an_instance_is_built_and_its_init_runs_once_without_arguments(layer) -> None:
    class Price(layer.core):
        pass

    instance = create_instance(Price, mixins=(), as_atom=False)

    assert isinstance(instance, layer.instance_base)
    assert instance._calls == 1


def test_the_mutable_argument_defaults_to_true(layer) -> None:
    class Price(layer.core):
        pass

    assert type(create_instance(Price, mixins=(), as_atom=False)).__is_mutable__ is True


def test_two_calls_with_the_same_arguments_share_one_instance_class(layer) -> None:
    class Price(layer.core):
        pass

    first = create_instance(Price, mixins=(), as_atom=False)
    second = create_instance(Price, mixins=(), as_atom=False)

    assert first is not second
    assert type(first) is type(second)


@pytest.mark.parametrize(
    "other",
    [{"as_atom": True}, {"mutable": False}],
    ids=["as_atom", "mutable"],
)
def test_calls_that_differ_in_a_flag_get_different_instance_classes(layer, other) -> None:
    class Price(layer.core):
        pass

    first = create_instance(Price, mixins=(), as_atom=False)
    second = create_instance(Price, mixins=(), **{"as_atom": False, **other})

    assert type(first) is not type(second)


def test_two_classes_never_share_an_instance_class(layer) -> None:
    class Price(layer.core):
        pass

    class Cost(layer.core):
        pass

    assert type(create_instance(Price, mixins=(), as_atom=False)) is not type(create_instance(Cost, mixins=(), as_atom=False))


def test_a_mixin_adds_its_slots_its_contribution_and_its_init_hook(layer) -> None:
    class Tag(SimpleMixin):
        __slots__ = ()
        _state_slots = ("_mx_tag",)

        def init_mixins(self) -> None:
            self._mx_tag = "ready"

        @staticmethod
        def contribute(blueprint, profile) -> dict:
            return {"tag": property(lambda self: self._mx_tag)}

    class Price(layer.core):
        pass

    instance = create_instance(Price, mixins=(Tag,), as_atom=False)

    assert instance.tag == "ready"
    assert type(instance).__mixins__ == (Tag,)
    assert isinstance(instance, Tag)


def test_the_mixins_of_a_call_make_a_different_instance_class(layer) -> None:
    class Tag(SimpleMixin):
        __slots__ = ()

    class Price(layer.core):
        pass

    assert type(create_instance(Price, mixins=(), as_atom=False)) is not type(create_instance(Price, mixins=(Tag,), as_atom=False))


def test_a_core_class_cannot_be_instantiated(layer) -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        create_instance(layer.core, mixins=(), as_atom=False)

    assert caught.value.error_name == "BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR"


def test_a_runtime_class_cannot_be_instantiated(layer) -> None:
    class Runtime(layer.core):
        __instantiable__ = True

    with pytest.raises(SimpleInitializationError) as caught:
        create_instance(Runtime, mixins=(), as_atom=False)

    assert caught.value.error_name == "BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR"


@pytest.mark.parametrize(
    ("params", "param_name", "value"),
    [
        ({"as_atom": 1}, "as_atom", 1),
        ({"as_atom": None}, "as_atom", None),
        ({"as_atom": False, "mutable": "yes"}, "mutable", "yes"),
        ({"as_atom": False, "mutable": 0}, "mutable", 0),
    ],
    ids=["as_atom-number", "as_atom-none", "mutable-text", "mutable-number"],
)
def test_a_flag_that_is_not_a_bool_is_refused(layer, params, param_name, value) -> None:
    class Price(layer.core):
        pass

    with pytest.raises(SimpleInitializationError) as caught:
        create_instance(Price, mixins=(), **params)

    assert caught.value.error_name == "BASE_INSTANCE_PARAM_NOT_BOOL_ERROR"
    assert caught.value.label == param_name
    assert caught.value.value == value


@pytest.mark.parametrize("mixins", [[], None, "Tag"], ids=["list", "none", "text"])
def test_mixins_that_are_not_a_tuple_are_refused(layer, mixins) -> None:
    class Price(layer.core):
        pass

    with pytest.raises(SimpleInitializationError) as caught:
        create_instance(Price, mixins=mixins, as_atom=False)

    assert caught.value.error_name == "BASE_MIXINS_NOT_TUPLE_ERROR"


def test_a_mixin_that_does_not_fit_the_class_is_refused_and_nothing_is_cached(layer) -> None:
    class Strict(SimpleMixin):
        __slots__ = ()
        _constant_only = True

    class Price(layer.core):
        pass

    for _ in range(2):
        with pytest.raises(SimpleInitializationError) as caught:
            create_instance(Price, mixins=(Strict,), as_atom=False)

        assert caught.value.error_name == "BASE_MIXINS_CONSTANT_ONLY_ON_COMPOSITE_ERROR"

    assert Price.meta.instance_classes == {}
