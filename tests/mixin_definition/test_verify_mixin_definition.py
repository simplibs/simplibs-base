from typing import Optional, Union

import pytest
from simplibs.base import SimpleMixin
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.base.mixin_definition import verify_mixin_definition
from simplibs.exception.testing import assert_exception_function
from simplibs.sentinels import UNSET


class Root:
    __slots__ = ()


def init_with_super(self) -> None:
    super().init_mixins()


def init_without_super(self) -> None:
    return None


def plain_function(blueprint, profile):
    return {}


def make(*bases, **body):
    return type("Probe", bases or (Root,), {"__slots__": (), **body})


REFUSED = [
    (lambda: type("Probe", (Root,), {}), "BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR"),
    (lambda: type("Probe", (Root,), {"__slots__": ("a",)}), "BASE_MIXIN_DEFINITION_SLOTS_NOT_DEFINED_ERROR"),
    (lambda: make(Root, dict), "BASE_MIXIN_DEFINITION_FOREIGN_BASE_ERROR"),
    (lambda: make(_state_slots="abc"), "BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR"),
    (lambda: make(_state_slots=("a", "a")), "BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR"),
    (lambda: make(_state_slots=("not valid",)), "BASE_MIXIN_DEFINITION_STATE_SLOTS_INVALID_ERROR"),
    (lambda: make(_state_slots=("meta", "_mx_ok")), "BASE_MIXIN_DEFINITION_FORBIDDEN_SLOT_NAMES_ERROR"),
    (lambda: make(meta=1), "BASE_MIXIN_DEFINITION_FORBIDDEN_ATTRIBUTES_ERROR"),
    (lambda: make(_constant_only=1), "BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR"),
    (lambda: make(_requires_unique_names="yes"), "BASE_MIXIN_DEFINITION_FLAG_NOT_BOOL_ERROR"),
    (lambda: make(_allowed_types="int"), "BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR"),
    (lambda: make(_allowed_types=(int, "x")), "BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR"),
    (lambda: make(_allowed_types=[int]), "BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR"),
    (lambda: make(init_mixins=init_with_super), "BASE_MIXIN_DEFINITION_SUPER_IN_INIT_MIXINS_ERROR"),
    (lambda: make(contribute=plain_function), "BASE_MIXIN_DEFINITION_CONTRIBUTE_INVALID_ERROR"),
    (lambda: make(_allowed_types=()), "BASE_MIXIN_DEFINITION_ALLOWED_TYPES_INVALID_ERROR"),
    (lambda: make(init_mixins=classmethod(init_without_super)), "BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR"),
    (lambda: make(init_mixins=staticmethod(init_without_super)), "BASE_MIXIN_DEFINITION_INIT_MIXINS_INVALID_ERROR"),
    (lambda: make(_constant_only=True, _composite_only=True), "BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR"),
    (lambda: make(_mutable_only=True, _immutable_only=True), "BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR"),
    (lambda: make(make(_constant_only=True), _composite_only=True), "BASE_MIXIN_DEFINITION_FLAGS_CONTRADICT_ERROR"),
]
REFUSED_IDS = [
    "no-slots", "slots-not-empty", "foreign-base", "slots-text", "slots-duplicate", "slots-not-identifier",
    "slot-reserved", "attribute-reserved", "flag-number", "flag-text", "allowed-text", "allowed-tuple-text",
    "allowed-list", "super-in-init", "contribute-plain", "allowed-empty-tuple", "init-classmethod",
    "init-staticmethod", "flags-constant-composite", "flags-mutable-immutable", "flag-contradicts-parent",
]

ACCEPTED = [
    make(),
    make(_state_slots=()),
    make(_state_slots=("_mx_history", "_mx_cursor")),
    make(_constant_only=True, _composite_only=False, _mutable_only=True, _immutable_only=False, _requires_unique_names=True),
    make(_allowed_types=UNSET),
    make(_allowed_types=int),
    make(_allowed_types=(int, float)),
    make(_allowed_types=int | float),
    make(_allowed_types=Union[int, str]),
    make(_allowed_types=Optional[int]),
    make(init_mixins=init_without_super),
    make(contribute=staticmethod(plain_function)),
    make(_constant_only=True, _composite_only=False),
    make(_mutable_only=True, _immutable_only=False),
    make(make(_constant_only=True), _mutable_only=True),
    make(init_mixins=lambda self: None),
]


@pytest.mark.parametrize(("build", "error_name"), REFUSED, ids=REFUSED_IDS)
def test_a_mixin_that_breaks_a_rule_is_refused_with_its_own_error(subtests, build, error_name) -> None:
    exc = assert_exception_function(
        subtests,
        verify_mixin_definition,
        invalid_params=(build(), Root),
        valid_params=(make(), Root),
        exception_type=SimpleDefinitionError,
        error_name=error_name,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)


@pytest.mark.parametrize("cls", ACCEPTED, ids=[
    "empty", "empty-slots", "slots", "all-flags", "allowed-unset", "allowed-type", "allowed-tuple",
    "allowed-union", "allowed-typing-union", "allowed-optional", "init-without-super", "contribute-static",
    "constant-true-composite-false", "mutable-true-immutable-false", "flag-of-another-pair-on-child", "init-lambda",
])
def test_a_mixin_that_follows_the_rules_passes(cls) -> None:
    assert verify_mixin_definition(cls, Root) is None


def test_the_mixin_may_inherit_from_another_mixin() -> None:
    parent = make()
    child = type("Child", (parent,), {"__slots__": ()})

    assert verify_mixin_definition(child, Root) is None


@pytest.mark.parametrize(
    "hook, error_name",
    [
        (staticmethod(lambda: None), "BASE_MIXIN_DEFINITION_CARRY_STATE_INVALID_ERROR"),
        (
            lambda self, source, *, full, memo: super(),
            "BASE_MIXIN_DEFINITION_CARRY_STATE_SUPER_CALL_ERROR",
        ),
    ],
    ids=["not_a_function", "super_call"],
)
def test_a_wrong_state_hook_is_refused(hook, error_name) -> None:
    with pytest.raises(TypeError) as error:
        type("Probe", (SimpleMixin,), {"__slots__": (), "_mixin_carry_state": hook})

    assert error.value.error_name == error_name
