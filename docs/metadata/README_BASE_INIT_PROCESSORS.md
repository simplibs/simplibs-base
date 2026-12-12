# 🔤 `base/metadata/init_processors` — The Names and the Blueprint Path

**The steps that turn a class name into words and a class into a readable path — run once, when the
class is written.**

When a declarative class is written, [`SimpleBaseMetadata`](../README_BASE_SIMPLE_BASE.md#simplebasemetadata)
fills its fields. Three of them come from the functions of this package: the **names** (`name_tuple`,
`name_snake`, `name_private`) and the **blueprint path**. You do not call these functions yourself; you
read their results from `Money.meta`. They are described here because their rules decide what a class
may be called and how it is shown in messages.

```python
from simplibs.base import SimpleBase

class HTTPServer2Go(SimpleBase):
    pass

HTTPServer2Go.meta.name_tuple      # -> ('HTTP', 'Server', '2', 'Go')
HTTPServer2Go.meta.name_snake      # -> 'http_server_2_go'
HTTPServer2Go.meta.name_private    # -> '_http_server_2_go'
```

---

## A note on what is public

Nothing here is exported from the root of the package. The functions are imported by the metadata and
reached from a program through their full path, for example
`simplibs.base.metadata.init_processors.names.create_names`. What a program normally uses is the result,
on `meta`.

## A note on the rules of a class name

A class name has to be a valid Python identifier, ASCII only, with **no underscore**. The underscore is
refused because it is the separator of the snake form: `My_Class` and `MyClass` would otherwise give
the same `name_snake`. The checks run in this order, and the first one that fails raises.

## A note on how a name is split

A capital letter starts a word. A run of capitals stays together until its last letter, which begins the
next word. A run of digits is a word of its own, and a letter after digits starts a new one.

| Class name      | `name_tuple`                       |
|-----------------|------------------------------------|
| `MyClass`       | `('My', 'Class')`                  |
| `HTTPServer`    | `('HTTP', 'Server')`               |
| `HTTPServer2Go` | `('HTTP', 'Server', '2', 'Go')`    |
| `Vec2d`         | `('Vec', '2', 'd')`                |
| `User123`       | `('User', '123')`                  |
| `IOError`       | `('IO', 'Error')`                  |
| `ABC`           | `('ABC',)`                         |

---

## 🧭 Table of Contents

* [`create_names`](#create_names)
* [`split_class_name`](#split_class_name)
* [`calculate_blueprint_path`](#calculate_blueprint_path)
* [Quick reference — all 3 functions](#quick-reference--all-3-functions)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-metadatainit_processors--the-names-and-the-blueprint-path)

---

### `create_names`

Derives the three names of a class from its name.

**Parameters:**
* `owner_class` (*type*): The declarative class.

**Returns:** (*tuple[tuple[str, ...], str, str]*) `(name_tuple, name_snake, name_private)`: the words, the
words joined by underscores in lower case, and the same with a leading underscore.

**Raises:** `SimpleDefinitionError` (through `split_class_name`) when the class name breaks a rule.

**Example usage:**
```python
from simplibs.base import SimpleBase
from simplibs.base.metadata.init_processors.names import create_names

class Money(SimpleBase):
    pass

create_names(Money)       # -> (('Money',), 'money', '_money')
```

<details>
<summary>🔍 Under the hood</summary>

```python
def create_names(
    owner_class,
) -> tuple[tuple[str, ...], str, str]:
    """Create all names derived from the class name.

    Args:
        owner_class: The declarative class.

    Returns:
        A tuple `(name_tuple, name_snake, name_private)`: the words, the words joined
        with underscores in lower case, and the same with a leading underscore.
    """

    # 1. The class name
    class_name = owner_class.__name__

    # 2. Split it into words (this also validates it)
    name_tuple = split_class_name(class_name)

    # 3. The snake_case form and the private form
    name_snake = "_".join(name_tuple).lower()
    name_private = "_" + name_snake

    # 4. The three names
    return (
        name_tuple,
        name_snake,
        name_private,
    )
```

</details>

**The snake form is also the first node name.** `SimpleBaseMetadata` starts `node_names_set` with
`{name_snake}`, and the layers add to it.

[▲ Back to top](#-table-of-contents)

---

### `split_class_name`

Splits a PascalCase class name into its words, after checking the name.

**Parameters:**
* `class_name` (*str*): The class name.

**Returns:** (*tuple[str, ...]*) The words in order.

**Raises:** `SimpleDefinitionError` when the name is not an identifier, is not ASCII, or has an
underscore (see [Errors](#errors-of-this-package)).

**Example usage:**
```python
from simplibs.base.metadata.init_processors.names._tools import split_class_name

split_class_name("HTTPServer2Go")     # -> ('HTTP', 'Server', '2', 'Go')
split_class_name("Vec2d")             # -> ('Vec', '2', 'd')
split_class_name("Měna")              # raises BASE_NAMES_CLASS_NAME_NOT_ASCII_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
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
```

</details>

💡 The three checks run only when a plain condition has failed, so a valid name, which is almost every
name, pays for three plain tests and for no call of a validation.

[▲ Back to top](#-table-of-contents)

---

### `calculate_blueprint_path`

Writes the blueprint path of a class: its name, followed by the names of its parents.

**Parameters:**
* `cls` (*type*): The declarative class.

**Returns:** (*str*) `Name` for a class without parents, otherwise `Name(Parent, Grandparent, ...)` in the
order of the MRO. `object` and the framework (core) classes are left out, so the path shows only the
classes written by a user.

**Example usage:**
```python
from simplibs.base import SimpleBase

class Money(SimpleBase):
    pass

class Price(Money):
    pass

class Euro(Price):
    pass

Money.meta.blueprint_path     # -> 'Money'
Euro.meta.blueprint_path      # -> 'Euro(Price, Money)'
```

<details>
<summary>🔍 Under the hood</summary>

```python
def calculate_blueprint_path(
    cls
) -> str:
    """Calculate the blueprint path of a class: its name and its non-core parents.

    Args:
        cls: The declarative class.

    Returns:
        `Name` for a class without parents, otherwise `Name(Parent, Grandparent, ...)`
        in the order of the MRO.
    """

    # 1. The names of the parents in MRO order, without `object` and the core classes
    parents = [
        base.__name__
        for base in cls.__mro__[1:]
        if (
            base is not object
            and not base.__dict__.get("__core_class__", False)
        )
    ]

    # 2. A bare name, or the name with its parents
    return (
        cls.__name__
        if not parents
        else f"{cls.__name__}({', '.join(parents)})"
    )
```

</details>

💡 A parent is left out as a "core" class when `__core_class__` stands in **its own** `__dict__`. That is
why `SimpleBase` does not appear in `Euro(Price, Money)`, while `Money` does: the marker is not
inherited, so each class says for itself whether it is a core class.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 3 functions

| Function                   | Returns                          | Raises                    |
|----------------------------|----------------------------------|---------------------------|
| `create_names`             | `(name_tuple, name_snake, name_private)` | `SimpleDefinitionError` |
| `split_class_name`         | `tuple[str, ...]`                | `SimpleDefinitionError`   |
| `calculate_blueprint_path` | `str`                            | —                         |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

| Error name                                    | Class                   | Wraps        | Raised by          | When                                       |
|-----------------------------------------------|-------------------------|--------------|--------------------|--------------------------------------------|
| `BASE_NAMES_CLASS_NAME_NOT_IDENTIFIER_ERROR`  | `SimpleDefinitionError` | `ValueError` | `split_class_name` | The name is not a valid Python identifier. |
| `BASE_NAMES_CLASS_NAME_NOT_ASCII_ERROR`       | `SimpleDefinitionError` | `ValueError` | `split_class_name` | The name has a non-ASCII character.        |
| `BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR`  | `SimpleDefinitionError` | `ValueError` | `split_class_name` | The name contains an underscore.           |

[⬅️ Back to main README](../../README.md#-metadatainit_processors--the-names-and-the-blueprint-path)
