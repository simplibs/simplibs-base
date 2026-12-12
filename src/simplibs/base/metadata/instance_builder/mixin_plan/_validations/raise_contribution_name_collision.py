from typing import TYPE_CHECKING, NoReturn
# Outers
from .....exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike, SimpleMixinProtocol


def raise_contribution_name_collision(
    cls: "SimpleClassLike",
    mixin: "SimpleMixinProtocol",
    collisions: dict,
) -> NoReturn:
    """Raise the error for contributed names that already exist on the instance class.

    Args:
        cls: The declarative class the instance is being built from.
        mixin: The offending mixin.
        collisions: Colliding name mapped to a text saying who already holds it.
    """

    # 1. Sort the names so the message is stable
    found = tuple(sorted(collisions))

    # 2. The card
    raise SimpleInitializationError(
        error_name="BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR",
        label="mixin contribution",
        expected="Names contributed by a mixin distinct from attributes that already exist on the instance class",
        value=found,
        problem=(
            f"Mixin '{mixin.__name__}' contributes names that already exist on the instance class of '{cls.__name__}':",
            *[f"• {name} (already defined by {collisions[name]})" for name in found],
        ),
        context=f"create_instance(cls={cls.__name__}, mixin={mixin.__name__})",
        how_to_fix=(
            "Rename the attribute that the mixin contributes.",
            "Or rename the state slot or the attribute of the mixin that already holds the name.",
            "Or do not combine the mixins that define the same name.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_contribution_name_collision — A Contributed Name Already Taken

## Purpose
Contributions become attributes of one instance class, so a contributed name may not replace an
attribute or a state slot of a mixin, of the base class or of another contribution.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_MIXINS_CONTRIBUTION_NAME_COLLISION_ERROR`. The fix is to rename
whatever generates the colliding name, or not to combine the mixins that define it.
"""
