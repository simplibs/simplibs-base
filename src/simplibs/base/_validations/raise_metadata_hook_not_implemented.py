from typing import NoReturn, TYPE_CHECKING
# Outers
from ..exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleClassLike


def raise_metadata_hook_not_implemented(
    owner_class: "SimpleClassLike",
    hook_name: str,
) -> NoReturn:
    """Raise the error for a metadata hook that the layer does not implement.

    Args:
        owner_class: The declarative class that owns the metadata.
        hook_name: Name of the missing hook (`build_profile` or `instance_base_class`).
    """

    # 1. The card
    raise SimpleInitializationError(
        error_name="BASE_META_HOOK_NOT_IMPLEMENTED_ERROR",
        label="metadata hook",
        expected=f"Metadata process implementing '{hook_name}'",
        value=owner_class,
        problem=(
            f"The metadata process of '{owner_class.__name__}' does not implement '{hook_name}'.",
            "Only a layer built on top of the base can create instances.",
        ),
        context=f"create_instance(cls={owner_class.__name__})",
        how_to_fix=(
            "Derive the class from the root class of a layer built on SimpleBase.",
            "Custom metadata processes must override build_profile() and instance_base_class().",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_metadata_hook_not_implemented — A Hook the Base Layer Leaves Open

## Purpose
`SimpleBaseMetadata` leaves `build_profile` and `instance_base_class` to the layers built on top of
it (constant, object). The base alone cannot create instances.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_META_HOOK_NOT_IMPLEMENTED_ERROR`. The fix says to derive from
the root class of a layer, or to override both hooks; the card names no layer, because `base` knows none.
"""
