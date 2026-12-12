from typing import Any, NoReturn, TYPE_CHECKING
# Outers
from ..exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleClassType


def raise_metadata_is_immutable(
    attr_name: str,
    current_value: Any,
    new_value: Any,
    owner_class: "SimpleClassType",
) -> NoReturn:
    """Raise the error for a second write to a metadata field.

    Args:
        attr_name: The field that was written again.
        current_value: What the field holds now.
        new_value: The value that was refused.
        owner_class: The declarative class that owns the metadata.
    """

    # 1. The class name for the message
    class_name = owner_class.__name__

    # 2. The card
    raise SimpleDefinitionError(
        error_name="BASE_META_FIELD_ALREADY_SET_ERROR",
        label="metadata field",
        value=new_value,
        problem=(
            f"The field '{attr_name}' is already initialized.",
            f"Current value: {repr(current_value)}",
        ),
        expected="Metadata fields are write-once.",
        how_to_fix=(
            "Do not overwrite initialized metadata fields.",
            "Only fields holding UNSET may be assigned.",
            "If you need dynamic state, use a dedicated cache slot.",
        ),
        context=f"Attempted overwrite inside metadata of class '{class_name}'.",
        exception=AttributeError,
    )


_DESIGN_NOTES = """
# raise_metadata_is_immutable — A Metadata Field Is Write-Once

## Purpose
`SimpleBaseMetadata.__setattr__` allows a field to be set only while it holds `UNSET`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=AttributeError`, so a plain `except AttributeError`
catches it as well. `error_name` is `BASE_META_FIELD_ALREADY_SET_ERROR`. The fix points to a
dedicated cache slot for dynamic state.
"""
