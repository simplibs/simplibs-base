from typing import NoReturn
# Outers
from ..exceptions import SimpleRuntimeError


def raise_instance_not_picklable(instance) -> NoReturn:
    """Raise `BASE_INSTANCE_NOT_PICKLABLE_ERROR`."""
    raise SimpleRuntimeError(
        error_name="BASE_INSTANCE_NOT_PICKLABLE_ERROR",
        label=instance.meta.class_name,
        value=instance.meta.class_name,
        problem=f"An instance of '{instance.meta.class_name}' cannot be pickled without a mixin for it.",
        context="The instance class is generated at runtime.",
        how_to_fix=(
            "Create the instance with the `PickleReduce` or `Lifecycle` mixin of `simplibs.mixins`.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_instance_not_picklable — Plain Pickle Is Refused

## Purpose
The instance class is generated at runtime and pickle cannot import it. The card names the mixins of
`simplibs.mixins` that make an instance picklable. A `__reduce__` of the declarative class takes precedence.
"""
