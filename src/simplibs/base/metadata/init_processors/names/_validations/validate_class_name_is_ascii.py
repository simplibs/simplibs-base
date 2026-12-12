# Outers
from .....exceptions import SimpleDefinitionError


def validate_class_name_is_ascii(
    class_name: str,
) -> None:
    """Check that a class name uses ASCII characters only.

    Args:
        class_name: The name of the declarative class.
    """

    # 1. Quiet exit for an ASCII name
    if class_name.isascii():
        return

    # 2. The card
    raise SimpleDefinitionError(
        error_name="BASE_NAMES_CLASS_NAME_NOT_ASCII_ERROR",
        label="class name",
        value=class_name,
        problem=(
            "The name contains non-ASCII characters.",
        ),
        expected="Only basic ASCII characters (A–Z, a–z, 0–9).",
        how_to_fix=(
            "Remove accents, hooks, and diacritics.",
            "Convert localized letters to plain ASCII (e.g., 'Měna' → 'Mena').",
            "If the name was created dynamically, verify the input string first.",
        ),
        context="ASCII validation during metadata name processing.",
        exception=ValueError
    )


_DESIGN_NOTES = """
# validate_class_name_is_ascii — Only ASCII in a Class Name

## Purpose
The name is part of the documented name contract: a valid identifier, purely ASCII and free of
underscores. The derived names (`name_snake`, `name_private`) are built from the same characters, so a
non-ASCII class name would give non-ASCII attribute names.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `BASE_NAMES_CLASS_NAME_NOT_ASCII_ERROR`. The fix says to remove accents
and diacritics.
"""
