# Inners
from .base_exception import SimpleBaseError


class SimpleDefinitionError(SimpleBaseError):
    """Error found in the definition of a class.

    An invalid class name, a second write to a class attribute or a metadata field, or a mixin
    class that breaks the definition rules. Raised when a declarative class or a mixin class is written.
    """
