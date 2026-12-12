import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition._validations import raise_mixin_dict_contains_forbidden_attributes
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    ("attributes", "reserved"),
    [
        ({"meta": 1}, ("meta",)),
        ({"__init__": lambda self: None, "meta": 1, "other": 2}, ("__init__", "meta")),
        (
            {"__mixins__": 1, "__is_mutable__": 1, "__is_constant__": 1, "__metadata__": 1, "meta": 1, "__init__": 1},
            ("__init__", "__is_constant__", "__is_mutable__", "__metadata__", "__mixins__", "meta"),
        ),
    ],
    ids=["one", "two-and-an-allowed-one", "all-six"],
)
def test_raise_mixin_dict_contains_forbidden_attributes_contract(subtests, attributes, reserved) -> None:
    cls = type("Probe", (), attributes)

    exc = assert_exception_function(
        subtests,
        raise_mixin_dict_contains_forbidden_attributes,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_MIXIN_DEFINITION_FORBIDDEN_ATTRIBUTES_ERROR",
        label="class attributes",
        expected="Mixin must not define attributes reserved by the Simple system.",
        value=reserved,
        problem=(
            f"Mixin '{cls.__name__}' defines reserved class-level attributes:",
            *[f"• {name}" for name in reserved],
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=("Remove or rename the listed attributes.",),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
