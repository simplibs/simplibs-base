from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata._validations import raise_reserved_attribute
from simplibs.exception.testing import assert_exception_function


class Probe:
    pass


def test_raise_reserved_attribute_contract(subtests) -> None:
    exc = assert_exception_function(
        subtests,
        raise_reserved_attribute,
        invalid_params=(Probe, "name"),
        exception_type=SimpleDefinitionError,
        error_name="BASE_META_RESERVED_ATTRIBUTE_ERROR",
        verbose=False,
    )

    assert isinstance(exc, AttributeError)
