from typing import TYPE_CHECKING
# Outers
from ....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


def validate_class_is_instantiable(
    cls: "SimpleClassLike",
) -> None:
    """Check that a class can be called to create an instance.

    Args:
        cls: The class that was called.
    """

    # 1. Quiet exit for a declarative class
    if not (cls.is_core_class or cls.is_instantiable_class):
        return

    # 2. The card
    raise SimpleInitializationError(
        error_name="BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR",
        label="class",
        expected="Declarative subclass of the root class of a layer built on SimpleBase",
        value=cls,
        problem=(
            f"Class '{cls.__name__}' is a core framework class or an internal runtime class "
            "and cannot be instantiated.",
        ),
        context=f"create_instance(cls={cls.__name__})",
        how_to_fix=(
            "Call your own declarative class, derived from the root class of a layer built on SimpleBase.",
            "Core classes and runtime instance classes only serve as framework building blocks.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_class_is_instantiable — Only a Declarative Class Is Instantiated

## Purpose
Core framework classes and generated instance classes are building blocks and cannot be called. Only
a declarative subclass of the root class of a layer can.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR`. The fix says to call a
class derived from the root class of a layer; the card names no layer, because `base` knows none.
"""
