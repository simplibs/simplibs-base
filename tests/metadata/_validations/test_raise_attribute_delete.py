from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata._validations import raise_attribute_delete
from simplibs.exception.testing import assert_exception_function


class Probe:
    pass


def test_raise_attribute_delete_contract(subtests) -> None:
    exc = assert_exception_function(
        subtests,
        raise_attribute_delete,
        invalid_params=(Probe, "name"),
        exception_type=SimpleDefinitionError,
        error_name="BASE_META_ATTRIBUTE_DELETE_ERROR",
        verbose=False,
    )

    assert isinstance(exc, AttributeError)
