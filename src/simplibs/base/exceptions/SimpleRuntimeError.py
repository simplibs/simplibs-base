# Inners
from .base_exception import SimpleBaseError


class SimpleRuntimeError(SimpleBaseError):
    """Error of the running framework.

    An operation on a finished object fails while the program runs, as opposed to the definition of a
    class or the creation of an instance. `base` raises it only for `pickle`; the libraries built on it raise it more.
    """
