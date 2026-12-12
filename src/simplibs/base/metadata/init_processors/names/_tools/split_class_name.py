# Outers
from .._validations import (
    validate_class_name_is_identifier,
    validate_class_name_is_ascii,
    validate_class_name_has_no_underscores,
)


def split_class_name(
    class_name: str,
) -> tuple[str, ...]:
    """Split a PascalCase class name into its words.

    Capital letters start a word, a run of capitals stays together until the last one that
    begins the next word, and every run of digits is a word of its own.

    Args:
        class_name: The class name.

    Returns:
        The words in order: `HTTPServer2Go` gives `('HTTP', 'Server', '2', 'Go')` and `Vec2d` gives
        `('Vec', '2', 'd')`.
    """

    # 1. Fast path: plain conditions; the validations run only when one failed
    if (
        not class_name.isidentifier()
        or not class_name.isascii()
        or "_" in class_name
    ):
        validate_class_name_is_identifier(class_name)
        validate_class_name_is_ascii(class_name)
        validate_class_name_has_no_underscores(class_name)

    # 2. State of the scan: finished words and the characters of the current one
    words: list[str] = []
    char_stack: list[str] = []

    def flush_stack() -> None:
        if char_stack:  # pragma: no branch
            words.append("".join(char_stack))
            char_stack.clear()

    # 3. Scan the characters
    for char in class_name:
        # 3.1 A digit joins a run of digits; a run after a letter starts a new word
        if char.isdigit():
            if char_stack and not char_stack[-1].isdigit():
                flush_stack()
            char_stack.append(char)
            continue

        # 3.2 A capital after a lower-case letter or a digit starts a new word
        if char.isupper():
            if char_stack and (
                char_stack[-1].islower()
                or char_stack[-1].isdigit()
            ):
                flush_stack()
            char_stack.append(char)
            continue

        # 3.3 A lower-case letter after a run of digits starts a new word
        if char_stack and char_stack[-1].isdigit():
            flush_stack()

        # 3.4 A lower-case letter after a run of capitals: the last capital begins the new word
        if len(char_stack) > 1 and char_stack[-1].isupper():
            last_upper = char_stack.pop()
            flush_stack()
            char_stack.append(last_upper)

        # 3.5 The letter continues the current word
        char_stack.append(char)

    # 4. Close the last word
    flush_stack()
    return tuple(words)


_DESIGN_NOTES = """
# split_class_name — Words From a PascalCase Name

## Purpose
Gives `create_names` the words of a class name, from which `name_snake` and `name_private` are
built. The result is a tuple of words, not a joined string, because the metadata keeps it as
`name_tuple`.

## The Scan
The rules are a small state machine: acronyms stay whole (`HTTPServer` is `HTTP` and `Server`),
digits are words of their own whatever follows them (`Vec2d` and `Vec2D` are split alike, into `Vec`,
`2` and `d`), and the boundary inside a run of capitals depends on the character that follows it. A
scan with one buffer, `char_stack`, states each rule in one place.

## Fast Path
A valid name (identifier, ASCII, no underscore) is the normal case, so one combined condition guards
the three `validate_…` calls. They run only when it failed, and so they always end in an exception.
"""
