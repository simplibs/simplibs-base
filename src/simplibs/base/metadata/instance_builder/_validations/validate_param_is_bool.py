# Outers
from ....exceptions import SimpleInitializationError


def validate_param_is_bool(
    param_name: str,
    value: bool,
) -> None:
    """Check that a switch of `create_instance` is a `bool`.

    Args:
        param_name: Name of the parameter, for the message.
        value: The value that was passed.
    """

    # 1. Quiet exit for a bool
    if isinstance(value, bool):
        return

    # 2. The card
    raise SimpleInitializationError(
        error_name="BASE_INSTANCE_PARAM_NOT_BOOL_ERROR",
        label=param_name,
        expected="Boolean value (True or False)",
        value=value,
        problem=(
            f"Parameter '{param_name}' is not bool. Received: {value!r} ({type(value).__name__}).",
        ),
        context=f"create_instance(..., {param_name}=...)",
        how_to_fix=(
            "Set the parameter to True or False.",
            "Example:",
            f"    MyClass({param_name}=True)",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_param_is_bool — A Switch Is a Real bool

## Purpose
`as_atom` and `mutable` are part of the cache key of the instance class and decide how it is built,
so a truthy value such as `1` is not accepted.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError`, so a plain `except TypeError` catches
it as well. `error_name` is `BASE_INSTANCE_PARAM_NOT_BOOL_ERROR`. The fix says to pass `True` or
`False`.
"""
