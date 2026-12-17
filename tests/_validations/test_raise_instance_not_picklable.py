from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.base._validations import raise_instance_not_picklable
from simplibs.exception.testing import assert_exception_function
from types import SimpleNamespace

PROBE = SimpleNamespace(meta=SimpleNamespace(class_name="Probe"))


def test_raise_instance_not_picklable_contract(subtests) -> None:
    exc = assert_exception_function(
        subtests,
        raise_instance_not_picklable,
        invalid_params=(PROBE,),
        exception_type=SimpleRuntimeError,
        error_name="BASE_INSTANCE_NOT_PICKLABLE_ERROR",
        verbose=False,
    )

    assert isinstance(exc, TypeError)
