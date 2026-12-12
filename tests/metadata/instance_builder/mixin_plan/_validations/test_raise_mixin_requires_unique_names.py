import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder.mixin_plan._validations import raise_mixin_requires_unique_names
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(("owner_name", "mixin_name"), [("Owner", "Mix"), ("Alpha", "Beta")])
def test_raise_mixin_requires_unique_names_contract(subtests, owner_name, mixin_name) -> None:
    cls = type(owner_name, (), {})
    mixin = type(mixin_name, (), {})

    exc = assert_exception_function(
        subtests,
        raise_mixin_requires_unique_names,
        invalid_params=(cls, mixin),
        exception_type=SimpleInitializationError,
        error_name="BASE_MIXINS_UNIQUE_NAMES_REQUIRED_ERROR",
        label="_requires_unique_names",
        expected="Class whose node names are unique across the whole tree",
        value=mixin,
        problem=(
            f"Mixin '{mixin.__name__}' declares _requires_unique_names=True, but the tree of '{cls.__name__}' contains the same node name more than once.",
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Rename the duplicated nodes so every name in the tree is unique.",
            "Or create the instance without mixins that rely on unique names.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
