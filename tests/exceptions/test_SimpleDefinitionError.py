import pytest
from simplibs.base.exceptions import SimpleDefinitionError, SimpleBaseError, SimpleInitializationError, SimpleRuntimeError
from simplibs.exception.testing import assert_exception_class


def test_simpledefinition_error_is_a_well_formed_error_of_the_family(subtests) -> None:
    assert_exception_class(subtests, SimpleDefinitionError, expected_parents=SimpleBaseError, verbose=False)


@pytest.mark.parametrize("sibling", [SimpleInitializationError, SimpleRuntimeError], ids=["SimpleInitializationError", "SimpleRuntimeError"])
def test_simpledefinition_error_is_not_one_of_the_other_categories(sibling) -> None:
    assert not issubclass(SimpleDefinitionError, sibling)


def test_simpledefinition_error_is_caught_through_the_root_and_through_the_wrapped_type() -> None:
    with pytest.raises(SimpleBaseError) as caught:
        raise SimpleDefinitionError(error_name="X_ERROR", exception=ValueError)

    assert isinstance(caught.value, SimpleDefinitionError)
    assert isinstance(caught.value, ValueError)
    assert caught.value.error_name == "X_ERROR"
