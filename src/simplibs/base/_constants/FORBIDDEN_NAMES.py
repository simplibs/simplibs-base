from typing import Final


FORBIDDEN_NAMES: Final[frozenset[str]] = frozenset({
    "__init__",
    "__metadata__",
    "meta",
    "__is_constant__",
    "__is_mutable__",
    "__mixins__",
    "_clone",
    "_copy_values",
    "_carry_state",
})
"""Names that a mixin may not define as an attribute or as a state slot."""


_DESIGN_NOTES = """
# FORBIDDEN_NAMES — What a Mixin May Not Touch

## Purpose
The names that belong to the engine: `__init__`, `__metadata__` and `meta`, the methods of copying
`_clone`, `_copy_values` and `_carry_state`, and the three markers that `build_class_namespace` writes
into every generated class: `__is_constant__`, `__is_mutable__` and `__mixins__`.

## Why the Markers Are Here
The markers are written into the namespace after the contributions, so a contributed attribute with one
of these names would be replaced without a word. The base class chain does not hold the markers, so the
collision check would not see them; the reserved names do.

## Where It Is Used
`verify_mixin_definition` and its raisers read it, and `InstanceBase` exposes it as
`__reserved_names__`, which `check_reserved_names` and `collect_contributions` compare the mixins
with. It is a `frozenset`, so an intersection with a `__dict__` is a cheap set operation.

## Where It Lies
At the root of `base`, in `_constants/`: the lowest common parent of its two readers, `InstanceBase` and the
mixin definition check. The underscore says that it does not leave `base`.
"""
