from simplibs.base import SimpleBaseMetadata
from simplibs.base.protocols import SimpleBaseMetadataProtocol


def test_the_metadata_of_a_class_has_the_shape_of_the_protocol() -> None:
    metadata = SimpleBaseMetadata(type("Price", (), {}))

    assert isinstance(metadata, SimpleBaseMetadataProtocol)


def test_an_object_without_the_members_does_not_have_the_shape() -> None:
    assert not isinstance(object(), SimpleBaseMetadataProtocol)
