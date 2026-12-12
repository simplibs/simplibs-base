# Inners
from .mixin_plan import build_init_chain


def build_class_namespace(
    class_name: str,
    plan,
    profile,
) -> dict:
    """Build the namespace dict of a generated instance class.

    Args:
        class_name: Name of the generated class.
        plan: The resolved `MixinPlan`.
        profile: The `InstanceProfile` of the instance.

    Returns:
        The dict for `type(name, bases, namespace)`.
    """

    # 1. Contributions of the mixins, then the markers of the instance class
    class_dict = {
        **plan.contributions,
        "__qualname__": class_name,
        "__instantiable__": True,
        "__is_constant__": profile.is_atom,
        "__is_mutable__": profile.mutable,
        "__mixins__": plan.order,
        "__slots__": plan.state_slots,
    }

    # 2. Combine the `init_mixins` hooks of the mixins into one
    if plan.init_hooks:
        class_dict["init_mixins"] = build_init_chain(plan.init_hooks)

    # 3. The namespace
    return class_dict


_DESIGN_NOTES = """
# build_class_namespace — The Namespace of an Instance Class

## Purpose
Collects everything a generated class carries: the attributes the mixins contribute and these
markers.

| Key | Holds |
| :-- | :---- |
| `__instantiable__` | `True`: the class is a runtime class and cannot be called again |
| `__is_constant__` | Whether the instance is atomic (`profile.is_atom`) |
| `__is_mutable__` | Whether the instance may change (`profile.mutable`) |
| `__mixins__` | The mixins in the order of the plan |
| `__slots__` | The state slots of all mixins together |

## Order
The contributions come first in the dict, and the markers after them, so a contribution can never
replace a marker (the collision checks have already ruled that out).
"""
