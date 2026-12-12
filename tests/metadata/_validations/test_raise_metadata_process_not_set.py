from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.metadata._validations import raise_metadata_process_not_set
from simplibs.exception.testing import assert_exception_function
from simplibs.sentinels import UNSET


def test_raise_metadata_process_not_set_contract(subtests) -> None:
    cls = type("Probe", (), {"__metadata_process__": UNSET})

    exc = assert_exception_function(
        subtests,
        raise_metadata_process_not_set,
        invalid_params=(cls,),
        exception_type=SimpleDefinitionError,
        error_name="BASE_META_PROCESS_NOT_SET_ERROR",
        label="__metadata_process__",
        expected="A class derived from SimpleBaseMetadata, set as __metadata_process__.",
        value=UNSET,
        problem=(f"Class '{cls.__name__}' uses SimpleMeta, but no metadata process is set for it.",),
        context=f"Class definition check: {cls.__name__}",
        how_to_fix=(
            "Derive the class from SimpleBase or from the core class of a layer built on it.",
            "A class that uses SimpleMeta directly has to set __metadata_process__ itself.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
