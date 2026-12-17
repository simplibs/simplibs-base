from typing import NoReturn, TYPE_CHECKING
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetaProtocol


def raise_attribute_delete(
    cls: "SimpleMetaProtocol",
    attr_name: str,
) -> NoReturn:
    """Raise `BASE_META_ATTRIBUTE_DELETE_ERROR`.

    Args:
        cls: The declarative class.
        attr_name: The attribute in question.
    """

    raise SimpleDefinitionError(
        error_name="BASE_META_ATTRIBUTE_DELETE_ERROR",
        label=attr_name,
        value=attr_name,
        problem=f"Attribute '{attr_name}' of class '{cls.__name__}' cannot be deleted.",
        context=f"Definition of class '{cls.__name__}'.",
        how_to_fix=(
            "Class attributes are write-once; declare a new class with the value you need.",
        ),
        exception=AttributeError,
    )


_DESIGN_NOTES = """
# raise_attribute_delete — Class Attributes Stay

## Purpose
Deleting an attribute would open its name for a second write and so break the write-once rule of
`SimpleMeta`. The card is a `SimpleDefinitionError` with `exception=AttributeError`.
"""
