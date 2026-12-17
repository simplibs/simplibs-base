from typing import NoReturn, TYPE_CHECKING
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetaProtocol


def raise_reserved_attribute(
    cls: "SimpleMetaProtocol",
    attr_name: str,
) -> NoReturn:
    """Raise `BASE_META_RESERVED_ATTRIBUTE_ERROR`.

    Args:
        cls: The declarative class.
        attr_name: The attribute in question.
    """

    raise SimpleDefinitionError(
        error_name="BASE_META_RESERVED_ATTRIBUTE_ERROR",
        label=attr_name,
        value=attr_name,
        problem=f"Class '{cls.__name__}' defines '{attr_name}', a name the library keeps for itself.",
        context=f"Definition of class '{cls.__name__}'.",
        how_to_fix=(
            "Rename the attribute, for example with a `_my_` prefix.",
        ),
        exception=AttributeError,
    )


_DESIGN_NOTES = """
# raise_reserved_attribute — Names of the Library

## Purpose
A declarative class that writes a name of `__blueprint_reserved_names__` would have it shadowed by the
instance class without a word, so the class is refused when it is defined.
"""
