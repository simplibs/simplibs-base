from typing import Any
from dataclasses import dataclass
from simplibs.sentinels import UNSET


@dataclass(frozen=True, slots=True)
class InstanceProfile:
    """The facts about one instance that the mixin checks need.

    Attributes:
        is_atom: The instance is atomic (a constant).
        mutable: The instance may change.
        default: The default value of the class; `UNSET` when it has none.
        names_unique: The node names of the class are unique.
    """

    is_atom: bool
    mutable: bool
    default: Any = UNSET
    names_unique: bool = True


_DESIGN_NOTES = """
# InstanceProfile — The Facts About One Instance

## Purpose
What `check_requirements` needs to know about an instance when it checks a mixin: whether it is
atomic, whether it is mutable, its default value, and whether its node names are unique.

## Frozen and Slotted
A profile is built once per call by the layer's metadata (`build_profile`) and only read afterwards,
so it is frozen. `slots=True` keeps it small, because one is built for every instance created.
"""
