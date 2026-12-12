from simplibs.exception import SimpleError


class SimpleBaseError(SimpleError):
    """Common root of the errors of the libraries built on `SimpleBase`."""


_DESIGN_NOTES = """
# SimpleBaseError — The Root of the Family's Errors

## Purpose
One root for every error raised by `base`, `constant`, `object` and `mixins`, so code can catch them
together (`except SimpleBaseError`). The name follows `SimpleBase`: it is the error of everything that
stands on `SimpleBase`, so a program that uses `constant` alone catches it by a name that fits.

## Derives from `SimpleError`
`SimpleError` is the root of the structured errors of the simplibs libraries, so the whole family is also
caught by `except SimpleError`. The categories of `simplibs-exception` (`ParamError` and the others) are
other branches; these errors are not in them.

## No `skip_locations`
The error card shows where in the user's code the error arose. `simplibs-exception` already skips the
frames of every simplibs library, and `SHOW_INTERNAL_FRAMES` switches that off for the author of a
library. A list of paths in this class would keep hiding the frames of the family even then, and it would
make `base` name the libraries built on it, so the class has none.

## Three Categories
`SimpleDefinitionError` (a class is written wrongly), `SimpleInitializationError` (an instance cannot
be created) and `SimpleRuntimeError` (the running framework) derive from it. Each error is raised with
an `exception=` of a standard type, so `except TypeError` and similar still work.
"""
