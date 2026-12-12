from simplibs.base.metadata.instance_builder.mixin_plan import build_init_chain


def test_the_chain_calls_every_hook_with_the_instance_in_the_given_order() -> None:
    calls = []

    def first(instance) -> None:
        calls.append(("first", instance))

    def second(instance) -> None:
        calls.append(("second", instance))

    instance = object()

    assert build_init_chain((first, second))(instance) is None
    assert calls == [("first", instance), ("second", instance)]


def test_a_chain_without_hooks_does_nothing() -> None:
    assert build_init_chain(())(object()) is None


def test_the_chain_is_called_as_the_init_mixins_method() -> None:
    calls = []

    class Holder:
        init_mixins = build_init_chain((lambda instance: calls.append(instance),))

    holder = Holder()
    holder.init_mixins()

    assert calls == [holder]


def test_the_chain_has_the_name_of_the_hook_it_replaces() -> None:
    assert build_init_chain(()).__name__ == "combined_init_mixins"
