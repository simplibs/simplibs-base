from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_flags_contradict(
    cls: "SimpleMixinProtocol",
    first: str,
    second: str,
) -> NoReturn:
    """Raise the error for a mixin that sets two flags that exclude each other.

    Args:
        cls: The mixin class that is being defined.
        first: The name of the first flag of the pair.
        second: The name of the second flag of the pair.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR",
        label=f"{first} / {second}",
        expected="At most one flag of a pair that excludes the other may be True.",
        value=(first, second),
        problem=(
            f"Mixin '{cls.__name__}' sets '{first}' and '{second}' to True, and no instance can satisfy both.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            f"Keep only one of '{first}' and '{second}'.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_flags_contradict — Two Flags That Exclude Each Other

## Purpose
`_constant_only` with `_composite_only`, or `_mutable_only` with `_immutable_only`, describe a mixin
that no instance can use. The error names the pair, and it is raised when the mixin is written.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR`. The `value` is the pair of flag
names. The fix says to keep one of them.
"""
