import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.base.metadata.instance_builder._validations import validate_class_is_instantiable
from simplibs.exception.testing import assert_exception_function

DECLARATIVE = type("Declared", (), {"is_core_class": False, "is_instantiable_class": False})
CORE = type("CoreOne", (), {"is_core_class": True, "is_instantiable_class": False})
RUNTIME = type("RuntimeOne", (), {"is_core_class": False, "is_instantiable_class": True})
BOTH = type("BothOne", (), {"is_core_class": True, "is_instantiable_class": True})


@pytest.mark.parametrize(
    "cls",
    [CORE, RUNTIME, BOTH],
    ids=["core", "runtime", "both"],
)
def test_validate_class_is_instantiable_contract(subtests, cls) -> None:
    exc = assert_exception_function(
        subtests,
        validate_class_is_instantiable,
        invalid_params=(cls,),
        valid_params=(DECLARATIVE,),
        exception_type=SimpleInitializationError,
        error_name="BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR",
        label="class",
        value=cls,
        problem=(f"Class '{cls.__name__}' is a core framework class or an internal runtime class and cannot be instantiated.",),
        expected="Declarative subclass of the root class of a layer built on SimpleBase",
        how_to_fix=(
            "Call your own declarative class, derived from the root class of a layer built on SimpleBase.",
            "Core classes and runtime instance classes only serve as framework building blocks.",
        ),
        context=f"create_instance(cls={cls.__name__})",
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
