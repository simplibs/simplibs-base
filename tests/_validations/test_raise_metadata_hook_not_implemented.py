import pytest
from simplibs.base._validations import raise_metadata_hook_not_implemented
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.exception.testing import assert_exception_function

OWNER = type("Beta", (), {})


@pytest.mark.parametrize("hook_name", ["build_profile", "instance_base_class"])
def test_raise_metadata_hook_not_implemented_contract(subtests, hook_name) -> None:
    owner_class = OWNER

    exc = assert_exception_function(
        subtests,
        raise_metadata_hook_not_implemented,
        invalid_params=(owner_class, hook_name),
        exception_type=SimpleInitializationError,
        error_name="BASE_META_HOOK_NOT_IMPLEMENTED_ERROR",
        label="metadata hook",
        value=owner_class,
        problem=(
            f"The metadata process of '{owner_class.__name__}' does not implement '{hook_name}'.",
            "Only a layer built on top of the base can create instances.",
        ),
        expected=f"Metadata process implementing '{hook_name}'",
        how_to_fix=(
            "Derive the class from the root class of a layer built on SimpleBase.",
            "Custom metadata processes must override build_profile() and instance_base_class().",
        ),
        context=f"create_instance(cls={owner_class.__name__})",
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
