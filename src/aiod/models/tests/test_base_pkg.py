"""Tests for the base package class."""

import pytest

from aiod.models.base import _AiodModelPkg

MISSING_DEP = "aiod-nonexistent-test-package"


class AiodPkg__MissingDepMultiple(_AiodModelPkg):
    _tags = {
        "pkg_id": "__multiple",
        "python_dependencies": MISSING_DEP,
    }
    _obj_dict = {"SomeEstimator": "some_module.SomeEstimator"}


class AiodPkg__MissingDepSingle(_AiodModelPkg):
    _tags = {
        "pkg_id": "SingleEstimator",
        "python_dependencies": MISSING_DEP,
    }


@pytest.mark.parametrize(
    "pkg, expected_name",
    [
        (AiodPkg__MissingDepMultiple(id="SomeEstimator"), "SomeEstimator"),
        (AiodPkg__MissingDepSingle(), "SingleEstimator"),
    ],
)
def test_materialize_missing_dep_message(pkg, expected_name):
    """Check the missing dependency error message starts with the object name."""
    with pytest.raises(ModuleNotFoundError) as excinfo:
        pkg.materialize()

    msg = str(excinfo.value)
    assert msg.startswith(f"{expected_name} requires package '{MISSING_DEP}'")
