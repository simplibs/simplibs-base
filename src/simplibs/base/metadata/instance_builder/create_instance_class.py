# Inners
from .mixin_plan import resolve_mixins
from .build_class_namespace import build_class_namespace


def create_instance_class(
    cls,
    mixins: tuple,
    profile,
) -> type:
    """Create the instance class for one combination of mixins and profile.

    Args:
        cls: The declarative class.
        mixins: The mixins as the caller listed them.
        profile: The `InstanceProfile` of the instance.

    Returns:
        The new class, named `<ClassName>Instance`, with the mixins in front of the base class.
    """

    # 1. The base class of the instance, chosen by the layer's metadata
    base_class = cls.meta.instance_base_class(profile)

    # 2. Resolve the mixins into one plan: order, slots, contributions, hooks
    plan = resolve_mixins(cls, mixins, profile, base_class)

    # 3. The name of the generated class
    class_name = f"{cls.meta.class_name}Instance"

    # 4. The namespace of the generated class
    class_dict = build_class_namespace(class_name, plan, profile)

    # 5. The class reports the module where the declarative class is written
    class_dict["__module__"] = cls.__module__

    # 6. Create the class; the mixins come first, so they win over the base class
    return type(class_name, (*mixins, base_class), class_dict)


_DESIGN_NOTES = """
# create_instance_class — Assembling the Instance Class

## Purpose
Called by the cache (`get_instance_class`) only when a combination is new. It chains the three
stages of the builder: choose the base, resolve the mixins, build the namespace.

## Bases
The bases are `(*mixins, base_class)` as listed by the caller. The order of the plan is only used
for slots, contributions and hooks; Python builds its own MRO from these bases.

## The Module
`type()` would give the class the module of this file. The class takes the `__module__` of the
declarative class instead, so a traceback or a `repr` shows where the class was written.
"""
