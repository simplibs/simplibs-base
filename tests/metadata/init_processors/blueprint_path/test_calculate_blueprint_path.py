from simplibs.base.metadata.init_processors.blueprint_path import calculate_blueprint_path


class Core:
    __core_class__ = True


class Parent(Core):
    pass


class Child(Parent):
    pass


class Extra:
    pass


class Plain:
    pass


class Mixed(Child, Extra):
    pass


def test_a_core_class_has_only_its_own_name() -> None:
    assert calculate_blueprint_path(Core) == "Core"


def test_a_direct_child_of_a_core_class_has_only_its_own_name() -> None:
    assert calculate_blueprint_path(Parent) == "Parent"


def test_the_parents_that_are_not_core_classes_are_listed_in_the_order_of_inheritance() -> None:
    assert calculate_blueprint_path(Child) == "Child(Parent)"


def test_every_parent_in_the_mro_is_listed_and_a_core_class_is_left_out() -> None:
    assert calculate_blueprint_path(Mixed) == "Mixed(Child, Parent, Extra)"


def test_a_class_with_no_parent_but_object_has_only_its_own_name() -> None:
    assert calculate_blueprint_path(Plain) == "Plain"


def test_a_parent_that_only_inherits_the_core_marker_is_not_a_core_class() -> None:
    assert Child.__core_class__ is True
    assert "Parent" in calculate_blueprint_path(Child)
