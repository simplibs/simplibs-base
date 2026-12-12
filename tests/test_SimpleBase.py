import pytest
from simplibs.base import SimpleBase, SimpleBaseMetadata, SimpleMeta
from simplibs.base.exceptions import SimpleDefinitionError, SimpleInitializationError
from simplibs.sentinels import UNSET


def test_the_base_class_is_built_by_the_simple_metaclass() -> None:
    assert type(SimpleBase) is SimpleMeta


def test_the_base_class_carries_the_agreed_markers() -> None:
    assert SimpleBase.__slots__ == ()
    assert SimpleBase.__metadata__ is UNSET
    assert SimpleBase.__metadata_process__ is SimpleBaseMetadata
    assert SimpleBase.__core_class__ is True
    assert SimpleBase.__instantiable__ is False


def test_the_base_class_itself_gets_no_metadata() -> None:
    assert SimpleBase.meta is UNSET


def test_a_class_declared_on_the_base_gets_the_basic_metadata() -> None:
    class Price(SimpleBase):
        pass

    assert isinstance(Price.meta, SimpleBaseMetadata)
    assert Price.meta.owner_class is Price
    assert Price.meta.class_name == "Price"
    assert Price.meta.name_snake == "price"
    assert Price.meta.blueprint_path == "Price"


def test_the_basic_metadata_cannot_build_an_instance() -> None:
    class Price(SimpleBase):
        pass

    with pytest.raises(SimpleInitializationError) as caught:
        Price()

    assert caught.value.error_name == "BASE_META_HOOK_NOT_IMPLEMENTED_ERROR"
    assert isinstance(caught.value, TypeError)


def test_a_class_with_an_invalid_name_is_refused_when_it_is_declared() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        type("Bad_Name", (SimpleBase,), {})

    assert caught.value.error_name == "BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR"
