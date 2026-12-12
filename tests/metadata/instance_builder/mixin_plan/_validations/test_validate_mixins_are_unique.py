import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import validate_mixins_are_unique
from simplibs.exception.testing import assert_exception_function

OWNER = type("Owner", (), {})
FIRST = type("First", (), {})
SECOND = type("Second", (), {})


@pytest.mark.parametrize(
    ("mixins", "duplicates"),
    [((FIRST, FIRST), "First"), ((SECOND, FIRST, SECOND, FIRST), "First, Second"), ((FIRST, SECOND, FIRST), "First")],
    ids=["pair", "two-names-sorted", "separated"],
)
def test_validate_mixins_are_unique_contract(subtests, mixins, duplicates) -> None:
    cls = OWNER

    exc = assert_exception_function(
        subtests,
        validate_mixins_are_unique,
        invalid_params=(cls, mixins),
        valid_params=(cls, (FIRST, SECOND)),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_DUPLICATED_ERROR",
        label="mixins",
        expected="Every mixin listed at most once",
        value=mixins,
        problem=(
            f"Duplicated mixins for '{cls.__name__}': {duplicates}.",
        ),
        context=f"create_instance(cls={cls.__name__})",
        how_to_fix=(
            "List each mixin only once.",
            "Mixins inherited from other mixins are added automatically.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)


def test_an_empty_tuple_is_unique() -> None:
    assert validate_mixins_are_unique(OWNER, ()) is None
