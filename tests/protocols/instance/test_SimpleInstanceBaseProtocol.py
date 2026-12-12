from simplibs.base.protocols import SimpleInstanceBaseProtocol


def test_an_instance_with_the_three_flags_has_the_shape_of_the_protocol() -> None:
    class Probe:
        __is_constant__ = True
        __is_mutable__ = False
        __mixins__ = ()

    assert isinstance(Probe(), SimpleInstanceBaseProtocol)


def test_an_object_missing_a_flag_does_not_have_the_shape() -> None:
    class Probe:
        __is_constant__ = True
        __is_mutable__ = False

    assert not isinstance(Probe(), SimpleInstanceBaseProtocol)
