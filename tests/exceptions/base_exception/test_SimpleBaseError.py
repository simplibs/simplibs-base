import pytest
from simplibs.base.exceptions import SimpleBaseError, SimpleDefinitionError, SimpleInitializationError, SimpleRuntimeError
from simplibs.exception import SimpleError
from simplibs.exception.testing import assert_exception_class


def test_the_root_error_is_a_well_formed_simple_error(subtests) -> None:
    assert_exception_class(subtests, SimpleBaseError, expected_parents=SimpleError, verbose=False)


def test_the_root_error_has_no_list_of_locations_of_its_own() -> None:
    assert "skip_locations" not in vars(SimpleBaseError)


@pytest.mark.parametrize(
    "error_class",
    [SimpleDefinitionError, SimpleInitializationError, SimpleRuntimeError],
    ids=["SimpleDefinitionError", "SimpleInitializationError", "SimpleRuntimeError"],
)
def test_every_error_of_the_family_is_caught_through_simple_error(error_class) -> None:
    with pytest.raises(SimpleError):
        raise error_class(error_name="X_ERROR")
