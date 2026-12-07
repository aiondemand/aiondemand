"""Tests for base package behavior."""

import pytest

from aiod.base._base_pkg import _BasePkg


class AiodPkg__Sample(_BasePkg):
    _tags = {"pkg_id": "single-package"}


@pytest.mark.parametrize(
    ("object_id", "expected_id"),
    [("RandomForestClassifier", "RandomForestClassifier"), (None, "single-package")],
)
def test_materialize_uses_package_id_in_missing_dependency_error(
    monkeypatch, object_id, expected_id
):
    original_error = ModuleNotFoundError(
        "AiodPkg__Sample requires package 'scikit-learn' to be present"
    )

    def raise_missing_dependency(obj):
        raise original_error

    monkeypatch.setattr(
        "aiod.base._base_pkg._check_estimator_deps", raise_missing_dependency
    )
    package = AiodPkg__Sample()
    if object_id is not None:
        package.id = object_id

    with pytest.raises(
        ModuleNotFoundError,
        match=f"{expected_id} requires package 'scikit-learn' to be present",
    ) as exc_info:
        package.materialize()

    assert exc_info.value.__cause__ is original_error
