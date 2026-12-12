# Inners
from ._validations import validate_class_is_instantiable, validate_param_is_bool
from .mixin_plan import validate_mixins_input
from .get_instance_class import get_instance_class
from .create_instance_class import create_instance_class


def create_instance(
    cls,
    *,
    mixins: tuple,
    as_atom: bool,
    mutable: bool = True,
):
    """Create an instance of a declarative class, with the given mixins.

    Args:
        cls: The declarative class that was called.
        mixins: The mixins to apply, as a tuple.
        as_atom: Build an atomic (constant) instance.
        mutable: Build a mutable instance.

    Returns:
        A new instance of the generated instance class.
    """

    # 1. Fast path: plain conditions; the validations run only when one failed
    if (
        cls.is_core_class
        or cls.is_instantiable_class
        or not isinstance(as_atom, bool)
        or not isinstance(mutable, bool)
    ):
        validate_class_is_instantiable(cls)
        validate_param_is_bool("as_atom", as_atom)
        validate_param_is_bool("mutable", mutable)

    # 2. The mixins have a fast path of their own
    validate_mixins_input(cls, mixins)

    # 3. The layer's metadata decides the profile of the instance
    profile = cls.meta.build_profile(as_atom, mutable)

    # 4. The instance class: from the cache, or created once
    instance_cls = get_instance_class(cls, mixins, profile, create_instance_class)

    # 5. Allocate the instance and run the init hooks
    instance = object.__new__(instance_cls)
    instance.__init__()
    return instance


_DESIGN_NOTES = """
# create_instance — From a Call to an Instance

## Purpose
The body of `SimpleMeta.__call__`. It is the border of the instance builder: it validates what comes
from the caller, and the functions behind it trust what they are given.

## Steps
The instance class is not built for every call. Its key is `(mixins, is_atom, mutable)`, so each
combination is built once (`get_instance_class`) and reused. The instance is allocated with
`object.__new__` and `__init__()` is then called without arguments, which runs the combined
`init_mixins` chain.
"""
