from simplibs.base.protocols import SimpleBaseMetadataProtocol, SimpleMetadataLike


def test_the_name_is_another_name_of_the_metadata_protocol() -> None:
    assert SimpleMetadataLike is SimpleBaseMetadataProtocol
