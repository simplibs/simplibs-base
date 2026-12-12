from typing import TypeAlias, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ..mixins import SimpleMixinLike

MixinsTuple: TypeAlias = tuple["SimpleMixinLike", ...]
"""A tuple of mixin classes, as passed in `mixins=`."""
