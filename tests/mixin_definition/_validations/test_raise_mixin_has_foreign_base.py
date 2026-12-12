import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_has_foreign_base
from simplibs.exception.testing import assert_exception_function
from simplibs.base import SimpleMixin


@pytest.mark.parametrize("bases", [(dict,), (object,), (Exception,)], ids=["dict", "object", "exception"])
def test_raise_mixin_has_foreign_base_contract(subtests, bases) -> None:
    cls = type("Probe", bases, {})

    exc = assert_exception_function(
        subtests,
        raise_mixin_has_foreign_base,
        invalid_params=(cls, SimpleMixin),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_FOREIGN_BASE_ERROR",
        label="bases",
        expected="All bases of a mixin must derive from SimpleMixin.",
        value=bases,
        problem=(
            f"Mixin '{cls.__name__}' has bases that are not subclasses of SimpleMixin: {', '.join(base.__name__ for base in bases)}.",
            "Foreign bases can bring slots, metaclasses or state that break deterministic assembly.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=("Inherit only from SimpleMixin or other mixins.",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
