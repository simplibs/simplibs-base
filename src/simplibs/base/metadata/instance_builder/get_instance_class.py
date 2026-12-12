import threading


_CREATE_LOCK = threading.RLock()
"""One lock for all caches; an `RLock`, because creating a class can create other classes."""


def get_instance_class(
    cls,
    mixins: tuple,
    profile,
    factory,
):
    """Return the instance class for a combination, creating it once.

    Args:
        cls: The declarative class; its metadata holds the cache.
        mixins: The mixins as the caller listed them.
        profile: The `InstanceProfile` of the instance.
        factory: Called as `factory(cls, mixins, profile)` when the class is not cached yet.

    Returns:
        The cached or newly created class.
    """

    # 1. The cache of this class and its key
    cache = cls.meta.instance_classes
    key = (mixins, profile.is_atom, profile.mutable)

    # 2. Fast path: no lock when the class exists
    instance_cls = cache.get(key)
    if instance_cls is None:
        # 3. Slow path: take the lock
        with _CREATE_LOCK:
            # 3.1 Look again: another thread may have created the class meanwhile
            instance_cls = cache.get(key)
            if instance_cls is None:
                # 3.2 Create the class and store it
                instance_cls = factory(cls, mixins, profile)
                cache[key] = instance_cls

    # 4. The class
    return instance_cls


_DESIGN_NOTES = """
# get_instance_class — A Class Per Combination, Created Once

## Purpose
Creating a class with `type(...)` is expensive, and the same combination of mixins and switches is
requested many times. The cache lives in the metadata of the declarative class
(`meta.instance_classes`), so each class keeps its own.

## Double-Checked Locking
The read without the lock is the common case and costs nothing. Only a miss takes the lock, and it
looks again, because another thread may have created the class while this one waited.

## Why the Key Has Three Parts
The profile of an instance is a function of the class and of the two switches: `build_profile` of a
layer has to return the same facts for the same `(as_atom, mutable)`, and `node_names_set` is not
changed once the class is written. So `default` and `names_unique` need no place in the key (and a
`default` may be a list or a dict, which cannot be hashed).

## One Lock for All Caches
A single `RLock` serves every cache. It is re-entrant, because creating one instance class can
create another (a tree of classes).
"""
