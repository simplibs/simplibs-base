import sys
import threading
import time
from types import SimpleNamespace

import pytest
from simplibs.base import InstanceProfile
from simplibs.base.metadata.instance_builder.get_instance_class import get_instance_class


def make_cls():
    return SimpleNamespace(meta=SimpleNamespace(instance_classes={}))


class Counting:
    def __init__(self) -> None:
        self.calls = []

    def __call__(self, cls, mixins, profile):
        self.calls.append((mixins, profile))
        return type("Made", (), {})


def test_the_first_call_creates_the_class_with_the_factory_and_stores_it() -> None:
    cls, factory, profile = make_cls(), Counting(), InstanceProfile(False, True)

    result = get_instance_class(cls, (), profile, factory)

    assert factory.calls == [((), profile)]
    assert cls.meta.instance_classes == {((), False, True): result}


def test_the_second_call_with_the_same_key_returns_the_stored_class_without_the_factory() -> None:
    cls, factory, profile = make_cls(), Counting(), InstanceProfile(False, True)

    first = get_instance_class(cls, (), profile, factory)
    second = get_instance_class(cls, (), profile, factory)

    assert first is second
    assert len(factory.calls) == 1


@pytest.mark.parametrize(
    ("mixins", "profile"),
    [((int,), InstanceProfile(False, True)), ((), InstanceProfile(True, True)), ((), InstanceProfile(False, False))],
    ids=["mixins", "is_atom", "mutable"],
)
def test_a_different_mixins_atom_flag_or_mutable_flag_creates_another_class(mixins, profile) -> None:
    cls, factory = make_cls(), Counting()

    first = get_instance_class(cls, (), InstanceProfile(False, True), factory)
    second = get_instance_class(cls, mixins, profile, factory)

    assert first is not second
    assert len(factory.calls) == 2


def test_the_mixins_are_compared_with_their_order() -> None:
    cls, factory, profile = make_cls(), Counting(), InstanceProfile(False, True)

    first = get_instance_class(cls, (int, str), profile, factory)
    second = get_instance_class(cls, (str, int), profile, factory)

    assert first is not second


def test_every_class_has_its_own_cache() -> None:
    first_cls, second_cls, factory, profile = make_cls(), make_cls(), Counting(), InstanceProfile(False, True)

    assert get_instance_class(first_cls, (), profile, factory) is not get_instance_class(second_cls, (), profile, factory)


def test_a_factory_that_fails_stores_nothing_and_is_asked_again() -> None:
    cls, profile = make_cls(), InstanceProfile(False, True)
    attempts = []

    def factory(cls_, mixins, profile_):
        attempts.append(1)
        raise RuntimeError("failed")

    for _ in range(2):
        with pytest.raises(RuntimeError):
            get_instance_class(cls, (), profile, factory)

    assert len(attempts) == 2
    assert cls.meta.instance_classes == {}


def test_a_factory_may_create_another_class_while_it_is_creating_one() -> None:
    outer, inner, profile = make_cls(), make_cls(), InstanceProfile(False, True)

    def factory(cls_, mixins, profile_):
        get_instance_class(inner, (), profile_, Counting())
        return type("Outer", (), {})

    assert get_instance_class(outer, (), profile, factory).__name__ == "Outer"
    assert len(inner.meta.instance_classes) == 1


def test_many_threads_asking_at_once_create_the_class_only_once() -> None:
    threads_count, rounds = 16, 20
    old_interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        for _ in range(rounds):
            cls, profile = make_cls(), InstanceProfile(False, True)
            created, results = [], []
            barrier = threading.Barrier(threads_count)

            def factory(cls_, mixins, profile_):
                created.append(1)
                time.sleep(0.001)
                return type("Made", (), {})

            def work() -> None:
                barrier.wait()
                results.append(get_instance_class(cls, (), profile, factory))

            threads = [threading.Thread(target=work) for _ in range(threads_count)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()

            assert len(created) == 1
            assert len(results) == threads_count
            assert len({id(result) for result in results}) == 1
    finally:
        sys.setswitchinterval(old_interval)
