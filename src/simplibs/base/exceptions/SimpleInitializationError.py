# Inners
from .base_exception import SimpleBaseError


class SimpleInitializationError(SimpleBaseError):
    """Error found while an instance is being created.

    A bad `mixins` argument, a mixin that does not fit, or a collision in the plan.
    Raised by the checks of `create_instance` and of the mixin plan.
    """
