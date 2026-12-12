from typing import TYPE_CHECKING, NoReturn
# Outers
from ...exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMixinProtocol


def raise_mixin_has_foreign_base(
    cls: "SimpleMixinProtocol",
    root: type,
) -> NoReturn:
    """Raise the error for a mixin with a base class that is not derived from `SimpleMixin`.

    Args:
        cls: The mixin class that is being defined.
        root: The root all bases must derive from (`SimpleMixin`).
    """

    # 1. The bases that break the rule
    foreign_bases = tuple(base for base in cls.__bases__ if not issubclass(base, root))

    # 2. The card
    raise SimpleDefinitionError(
        error_name="BASE_MIXIN_DEFINITION_FOREIGN_BASE_ERROR",
        label="bases",
        expected=f"All bases of a mixin must derive from {root.__name__}.",
        value=foreign_bases,
        problem=(
            f"Mixin '{cls.__name__}' has bases that are not subclasses of {root.__name__}: "
            f"{', '.join(base.__name__ for base in foreign_bases)}.",
            "Foreign bases can bring slots, metaclasses or state that break deterministic assembly.",
        ),
        context=f"Mixin definition check: {cls.__name__}",
        how_to_fix=(
            f"Inherit only from {root.__name__} or other mixins.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_mixin_has_foreign_base — Only Mixins Among the Bases

## Purpose
A foreign base can bring slots, a metaclass or state, which breaks the deterministic assembly of the
instance class.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `BASE_MIXIN_DEFINITION_FOREIGN_BASE_ERROR`. The fix says to inherit only from
`SimpleMixin` or other mixins. The card names only the bases that break the rule, so `root` is
needed to tell them from the right ones, and it also supplies the name of the required base.
"""
