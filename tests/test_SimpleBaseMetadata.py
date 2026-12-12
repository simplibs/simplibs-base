import pytest
from simplibs.base import SimpleBaseMetadata
from simplibs.base.exceptions import SimpleDefinitionError, SimpleInitializationError

FIELDS = (
    "owner_class", "class_name", "name_tuple", "name_snake", "name_private",
    "node_names_set", "blueprint_path", "instance_classes",
)


def test_the_metadata_holds_exactly_the_agreed_fields() -> None:
    assert SimpleBaseMetadata.__slots__ == FIELDS


def test_the_metadata_is_calculated_from_the_owner_class() -> None:
    owner = type("HTTPServer", (), {})

    metadata = SimpleBaseMetadata(owner)

    assert metadata.owner_class is owner
    assert metadata.class_name == "HTTPServer"
    assert metadata.name_tuple == ("HTTP", "Server")
    assert metadata.name_snake == "http_server"
    assert metadata.name_private == "_http_server"
    assert metadata.node_names_set == {"http_server"}
    assert metadata.blueprint_path == "HTTPServer"
    assert metadata.instance_classes == {}


def test_every_metadata_has_its_own_set_and_its_own_cache() -> None:
    first = SimpleBaseMetadata(type("Alpha", (), {}))
    second = SimpleBaseMetadata(type("Beta", (), {}))

    assert first.node_names_set is not second.node_names_set
    assert first.instance_classes is not second.instance_classes


def test_the_hook_for_the_user_data_runs_once_after_the_fields_are_set() -> None:
    seen = []

    class Custom(SimpleBaseMetadata):
        __slots__ = ()

        def _process_user_data(self) -> None:
            seen.append(self.class_name)

    Custom(type("Gamma", (), {}))

    assert seen == ["Gamma"]


def test_an_invalid_class_name_is_refused_by_the_name_rules() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        SimpleBaseMetadata(type("Bad_Name", (), {}))

    assert caught.value.error_name == "BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR"


@pytest.mark.parametrize("hook_name, call", [
    ("build_profile", lambda metadata: metadata.build_profile(True, False)),
    ("instance_base_class", lambda metadata: metadata.instance_base_class(None)),
], ids=["build_profile", "instance_base_class"])
def test_the_two_hooks_of_the_layers_are_not_implemented_here(hook_name, call) -> None:
    metadata = SimpleBaseMetadata(type("Delta", (), {}))

    with pytest.raises(SimpleInitializationError) as caught:
        call(metadata)

    assert caught.value.error_name == "BASE_META_HOOK_NOT_IMPLEMENTED_ERROR"
    assert caught.value.value is metadata.owner_class
    assert hook_name in str(caught.value.problem)


@pytest.mark.parametrize("field_name", FIELDS)
def test_a_field_that_holds_a_value_cannot_be_overwritten(field_name) -> None:
    metadata = SimpleBaseMetadata(type("Epsilon", (), {}))
    before = getattr(metadata, field_name)

    with pytest.raises(SimpleDefinitionError) as caught:
        setattr(metadata, field_name, "other")

    assert caught.value.error_name == "BASE_META_FIELD_ALREADY_SET_ERROR"
    assert isinstance(caught.value, AttributeError)
    assert getattr(metadata, field_name) is before


def test_the_contents_of_the_set_of_node_names_can_still_change() -> None:
    metadata = SimpleBaseMetadata(type("Zeta", (), {}))

    metadata.node_names_set.add("child")

    assert metadata.node_names_set == {"zeta", "child"}
