# Inners
from ._tools import split_class_name


def create_names(
    owner_class,
) -> tuple[tuple[str, ...], str, str]:
    """Create all names derived from the class name.

    Args:
        owner_class: The declarative class.

    Returns:
        A tuple `(name_tuple, name_snake, name_private)`: the words, the words joined
        with underscores in lower case, and the same with a leading underscore.
    """

    # 1. The class name
    class_name = owner_class.__name__

    # 2. Split it into words (this also validates it)
    name_tuple = split_class_name(class_name)

    # 3. The snake_case form and the private form
    name_snake = "_".join(name_tuple).lower()
    name_private = "_" + name_snake

    # 4. The three names
    return (
        name_tuple,
        name_snake,
        name_private,
    )


_DESIGN_NOTES = """
# create_names — The Names of a Class

## Purpose
The one place where the names in the metadata are derived: `name_tuple`, `name_snake` and
`name_private`. Everything else only reads them.

## Relationship to `split_class_name`
`split_class_name` validates the class name as a side effect of splitting it, so a name that cannot
be turned into names never reaches the metadata.
"""
