# 🚨 `base/exceptions` — The Errors of the Base Family

**One root for every error of `base`, `constant`, `object` and `mixins`, and three kinds that say *when*
the error happened.**

`exceptions/` holds four classes. `SimpleBaseError` is the common root; `SimpleDefinitionError`,
`SimpleInitializationError` and `SimpleRuntimeError` derive from it and say at which moment the error
arose: when a class is written, when an instance is created, or while the finished object is used.
Every error of the family is a card of [`simplibs-exception`](https://pypi.org/project/simplibs-exception/),
so it carries its parts (`error_name`, what happened, the value, what was expected, how to fix it).

```python
from simplibs.base.exceptions import (
    SimpleBaseError,
    SimpleDefinitionError,
    SimpleInitializationError,
    SimpleRuntimeError,
)
```

| You want to catch …                                          | Use                         |
|--------------------------------------------------------------|-----------------------------|
| every error of the family, whatever library raised it        | `SimpleBaseError`           |
| a class that is written wrongly (a name, a mixin definition) | `SimpleDefinitionError`     |
| an instance that cannot be created (the `mixins` argument, a plan) | `SimpleInitializationError` |
| an error of a finished object, at run time                   | `SimpleRuntimeError`        |

---

## A note on the three kinds

The kind says **when** the error arose, not what it is about. A broken mixin is a
`SimpleDefinitionError` because it is found when the mixin class is written; the same mixin used in the
wrong place is a `SimpleInitializationError` because it is found when an instance is created. `base` raises
the first two kinds only.

## A note on the standard type behind each error

Each error is raised with an `exception=` of a standard type, so `except TypeError` and the like still
work. In `base` the 36 errors wrap three types:

| Wraps            | Errors | What they are                                                          |
|------------------|--------|------------------------------------------------------------------------|
| `TypeError`      | 31     | wrong argument, wrong mixin, a collision, an invalid definition        |
| `ValueError`     | 3      | the three checks of a class name                                       |
| `AttributeError` | 2      | a second write to a class attribute or to a metadata field             |

## A note on the location shown in the card

An error card shows where in the code the error arose. `simplibs-exception` skips the frames of every
simplibs library, so the card points at the line of **your** call and not at the engine that raised it.
Whoever works on a library can show those frames with `SimpleExceptionSettings.SHOW_INTERNAL_FRAMES = True`.

## A note on `SimpleRuntimeError`

`base` raises it only when an instance is pickled; it is mainly the kind for the libraries built on `base`, whose objects can
fail while they run. It is here so that all four libraries share one root and one set of kinds.

---

## 🧭 Table of Contents

* [`SimpleBaseError`](#simplebaseerror)
* [`SimpleDefinitionError`](#simpledefinitionerror)
* [`SimpleInitializationError`](#simpleinitializationerror)
* [`SimpleRuntimeError`](#simpleruntimeerror)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-exceptions)

---

### `SimpleBaseError`

The common root of the errors of the base family; catch it to catch them all.

**Constructor:** takes the card parameters of `SimpleException`
([`simplibs-exception`](https://pypi.org/project/simplibs-exception/)).

**Derives from:** `SimpleError`, the root of the structured errors of `simplibs-exception`, so
`except SimpleError` catches the errors of the whole family too.

**Example usage:**
```python
from simplibs.base import SimpleBase
from simplibs.base.exceptions import SimpleBaseError

class Money(SimpleBase):
    pass

try:
    Money()                                   # a class of `base` alone has no layer to build an instance
except SimpleBaseError as error:
    error.error_name                          # -> 'BASE_META_HOOK_NOT_IMPLEMENTED_ERROR'
```

**Why a root of its own.** Four libraries raise these errors, and a program that uses any of them
wants one `except` for all, without importing the library that happened to raise it.

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleBaseError(SimpleError):
    """Common root of the errors of the libraries built on `SimpleBase`."""
```

</details>

💡 The class has no `skip_locations`: `simplibs-exception` already skips the frames of every simplibs
library, so `base` does not have to name the libraries built on it.

[▲ Back to top](#-table-of-contents)

---

### `SimpleDefinitionError`

An error found in the definition of a class: an invalid class name, a second write to a class attribute
or to a metadata field, or a mixin class that breaks the definition rules.

**Derives from:** `SimpleBaseError`.

**Raised:** when a declarative class or a mixin class is written (17 errors of `base`).

**Example usage:**
```python
from simplibs.base import SimpleBase
from simplibs.base.exceptions import SimpleDefinitionError

try:
    class Bad_Name(SimpleBase):               # an underscore in a class name
        pass
except SimpleDefinitionError as error:
    error.error_name                          # -> 'BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR'
    isinstance(error, ValueError)             # -> True
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleDefinitionError(SimpleBaseError):
    """Error found in the definition of a class.

    An invalid class name, a second write to a class attribute or a metadata field, or a mixin
    class that breaks the definition rules. Raised when a declarative class or a mixin class is written.
    """
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `SimpleInitializationError`

An error found while an instance is being created: a bad `mixins` argument, a mixin that does not fit, a
collision in the plan, or a layer that has not implemented a hook.

**Derives from:** `SimpleBaseError`.

**Raised:** by the checks of `create_instance` and of the mixin plan (19 errors of `base`).

**Example usage:**
```python
from simplibs.base import SimpleBase
from simplibs.base.exceptions import SimpleInitializationError

class Money(SimpleBase):
    pass

try:
    Money()
except SimpleInitializationError as error:
    error.error_name                          # -> 'BASE_META_HOOK_NOT_IMPLEMENTED_ERROR'
    isinstance(error, TypeError)              # -> True
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleInitializationError(SimpleBaseError):
    """Error found while an instance is being created.

    A bad `mixins` argument, a mixin that does not fit, or a collision in the plan.
    Raised by the checks of `create_instance` and of the mixin plan.
    """
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `SimpleRuntimeError`

An error of a finished object while the program runs, as opposed to the definition of a class or the
creation of an instance.

**Derives from:** `SimpleBaseError`.

**Raised:** by none of `base`; the libraries built on it raise it.

**Example usage:**
```python
from simplibs.base.exceptions import SimpleBaseError, SimpleRuntimeError

issubclass(SimpleRuntimeError, SimpleBaseError)    # -> True
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleRuntimeError(SimpleBaseError):
    """Error of the running framework.

    An operation on a finished object fails while the program runs, as opposed to the definition of a
    class or the creation of an instance. `base` raises it only for `pickle`; the libraries built on it raise it more.
    """
```

</details>

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

The classes above are the only things this package defines; the **errors** (cards with a name) are raised
by the other parts of `base`, and each part lists its own. All 36 of them:

| Raised by                                                                                   | Kind                        | Errors |
|---------------------------------------------------------------------------------------------|-----------------------------|--------|
| [`SimpleBaseMetadata`](README_BASE_SIMPLE_BASE.md#errors-of-this-package)                   | `SimpleDefinitionError` 1, `SimpleInitializationError` 1 | 2      |
| [`SimpleMeta`](metadata/README_BASE_SIMPLE_META.md#errors-of-this-package)                  | `SimpleDefinitionError`     | 2      |
| [name processing](metadata/README_BASE_INIT_PROCESSORS.md#errors-of-this-package)           | `SimpleDefinitionError`     | 3      |
| [mixin definition](README_BASE_MIXIN_DEFINITION.md#errors-of-this-package)                  | `SimpleDefinitionError`     | 11     |
| [instance builder](metadata/README_BASE_INSTANCE_BUILDER.md#errors-of-this-package)         | `SimpleInitializationError` | 2      |
| [mixin plan](metadata/README_BASE_MIXIN_PLAN.md#errors-of-this-package)                     | `SimpleInitializationError` | 16     |
| **Total**                                                                                   | 17 + 19                     | **36** |

[⬅️ Back to main README](../README.md#-exceptions)
