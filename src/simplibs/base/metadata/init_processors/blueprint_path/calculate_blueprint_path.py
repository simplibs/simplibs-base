def calculate_blueprint_path(
    cls
) -> str:
    """Calculate the blueprint path of a class: its name and its non-core parents.

    Args:
        cls: The declarative class.

    Returns:
        `Name` for a class without parents, otherwise `Name(Parent, Grandparent, ...)`
        in the order of the MRO.
    """

    # 1. The names of the parents in MRO order, without `object` and the core classes
    parents = [
        base.__name__
        for base in cls.__mro__[1:]
        if (
            base is not object
            and not base.__dict__.get("__core_class__", False)
        )
    ]

    # 2. A bare name, or the name with its parents
    return (
        cls.__name__
        if not parents
        else f"{cls.__name__}({', '.join(parents)})"
    )


_DESIGN_NOTES = """
# calculate_blueprint_path — Where a Class Comes From

## Purpose
Gives each class a readable text such as `Money(Currency)`, used in `repr` of classes and instances.

## Core Classes Are Left Out
Classes marked `__core_class__` (the framework's own base classes) are the same for every class, so
they would only add noise to the path.
"""
