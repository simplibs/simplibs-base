import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_contribution_name_collision
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    "collisions",
    [{"a": "'Base'"}, {"b": "contribute of mixin 'Other'", "a": "'Base'"}],
    ids=["one", "two-sorted"],
)
def test_raise_contribution_name_collision_contract(subtests, collisions) -> None:
    cls = type("Owner", (), {})
    mixin = type("Mix", (), {})
    found = tuple(sorted(collisions))

    exc = assert_exception_function(
        subtests,
        raise_contribution_name_collision,
        invalid_params=(cls, mixin, collisions),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR",
        label="mixin contribution",
        expected="Names contributed by a mixin distinct from attributes that already exist on the instance class",
        value=found,
        problem=(
            f"Mixin '{mixin.__name__}' contributes names that already exist on the instance class of '{cls.__name__}':",
            *[f"• {name} (already defined by {collisions[name]})" for name in found],
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Rename the attribute that the mixin contributes.",
            "Or rename the state slot or the attribute of the mixin that already holds the name.",
            "Or do not combine the mixins that define the same name.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
