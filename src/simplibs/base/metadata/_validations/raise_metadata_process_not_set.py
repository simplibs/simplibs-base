from typing import NoReturn, TYPE_CHECKING
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetaProtocol


def raise_metadata_process_not_set(
    cls: "SimpleMetaProtocol",
) -> NoReturn:
    """Raise the error for a class that uses `SimpleMeta` and has no metadata process.

    Args:
        cls: The class that was just written.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_META_PROCESS_NOT_SET_ERROR",
        label="__metadata_process__",
        expected="A class derived from SimpleBaseMetadata, set as __metadata_process__.",
        value=cls.__metadata_process__,
        problem=(
            f"Class '{cls.__name__}' uses SimpleMeta, but no metadata process is set for it.",
        ),
        context=f"Class definition check: {cls.__name__}",
        how_to_fix=(
            "Derive the class from SimpleBase or from the core class of a layer built on it.",
            "A class that uses SimpleMeta directly has to set __metadata_process__ itself.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_metadata_process_not_set — A Metaclass Without a Process

## Purpose
`SimpleMeta` calculates the metadata of a class with the `__metadata_process__` of its layer. A class
that uses the metaclass directly, without `SimpleBase` or a layer, has none (`UNSET`), and calling it
would end in an error about calling `UNSET`. This raiser says what is missing.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_META_PROCESS_NOT_SET_ERROR`. The `value` is what the class holds now.
"""
