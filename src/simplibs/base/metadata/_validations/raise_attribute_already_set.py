from typing import Any, NoReturn, TYPE_CHECKING
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetaProtocol


def raise_attribute_already_set(
    cls: "SimpleMetaProtocol",
    attr_name: str,
    new_value: Any,
) -> NoReturn:
    """Raise the error for a second write to a class-level attribute.

    Args:
        cls: The declarative class.
        attr_name: The attribute that was written again.
        new_value: The value that was refused.
    """

    # 1. Read the value that holds the attribute now
    current_value = getattr(cls, attr_name)

    # 2. The class name for the message
    class_name = cls.__name__

    # 3. The card
    raise SimpleDefinitionError(
        error_name="BASE_META_ATTRIBUTE_ALREADY_SET_ERROR",
        label=attr_name,
        expected="Write-once class-level attributes",
        value=new_value,
        problem=(
            f"Attribute '{attr_name}' on class '{class_name}' is already initialized "
            f"and locked with value: {current_value!r}.",
        ),
        context=f"Attempted to overwrite attribute '{attr_name}' on definition class '{class_name}'.",
        how_to_fix=(
            "Class-level blueprint attributes in the Simple system follow a strict 'Write-Once' policy.",
            "Do not modify structural or configuration attributes after they have been initialized.",
            "If dynamic state is required, use instance-level attributes instead of class-level blueprints.",
            "Review the execution path to identify why a second write was attempted.",
        ),
        exception=AttributeError,
    )


_DESIGN_NOTES = """
# raise_attribute_already_set — A Class Attribute Is Write-Once

## Purpose
`SimpleMeta.__setattr__` calls it when the attribute is already in the class `__dict__`. Blueprint
attributes are written once, so the structure of a class cannot change after it was processed.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=AttributeError`, so a plain `except AttributeError`
catches it as well. `error_name` is `BASE_META_ATTRIBUTE_ALREADY_SET_ERROR`. The fix points to
instance-level attributes for state that has to change.
"""
