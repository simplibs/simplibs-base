# Outers
from .....exceptions import SimpleDefinitionError


def validate_class_name_is_identifier(
    class_name: str,
) -> None:
    """Check that a class name is a valid Python identifier.

    Args:
        class_name: The name of the declarative class.
    """

    # 1. Quiet exit for an identifier
    if class_name.isidentifier():
        return

    # 2. The card
    raise SimpleDefinitionError(
        error_name="BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR",
        label="class name",
        value=class_name,
        problem=(
            f"The name '{class_name}' is not a valid Python identifier.",
        ),
        expected="A name using only letters, digits, and underscores.",
        how_to_fix=(
            "Remove spaces, hyphens, dots, or other special characters.",
            "Ensure the name does not start with a digit.",
            "If creating classes dynamically via type(name, ...), verify the name first.",
        ),
        context="Identifier validation during metadata name processing.",
        exception=ValueError
    )


_DESIGN_NOTES = """
# validate_class_name_is_identifier — A Class Name Is an Identifier

## Purpose
The name is part of the documented name contract: a valid identifier, purely ASCII and free of
underscores. The names generated from it (`name_snake`, `name_private`) become attribute names, and a
class created dynamically with `type(name, ...)` can carry any string as its name.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR`. The fix says to remove
spaces, hyphens and other special characters.
"""
