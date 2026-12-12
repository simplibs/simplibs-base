# Outers
from .....exceptions import SimpleDefinitionError


def validate_class_name_has_no_underscores(
    class_name: str,
) -> None:
    """Check that a class name contains no underscore.

    Args:
        class_name: The name of the declarative class.
    """

    # 1. Quiet exit when there is no underscore
    if "_" not in class_name:
        return

    # 2. The card
    raise SimpleDefinitionError(
        error_name="BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR",
        label="class name",
        value=class_name,
        problem=(
            "The name contains an underscore (_).",
        ),
        expected="Only alphanumeric characters (A–Z, a–z, 0–9).",
        how_to_fix=(
            "Remove all underscores from the class name.",
            "Use PascalCase (e.g., 'My_Class' → 'MyClass').",
            "Underscores are reserved for internal metadata and generated identifiers.",
        ),
        context="Underscore validation during metadata name processing.",
        exception=ValueError
    )


_DESIGN_NOTES = """
# validate_class_name_has_no_underscores — No Underscore in a Class Name

## Purpose
Names derived from the class name (`name_snake`, `name_private`) put underscores between words and
in front, so the class name itself must not use them, or the derived names would be ambiguous.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR`. The fix says to use
PascalCase.
"""
