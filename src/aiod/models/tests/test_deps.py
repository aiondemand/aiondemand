"""Tests for dependency discovery from model specifications."""

import pytest

from aiod.models._registry import _craft
from aiod.models.apis import _ModelPkgSklearnEstimator


@pytest.mark.parametrize("include_test_deps", [False, True])
def test_deps_reads_registry_metadata(include_test_deps):
    """Standard estimators should expose the dependencies in their package tags."""
    # Regression for https://github.com/aiondemand/aiondemand/issues/290.
    assert _craft.deps(
        "RandomForestClassifier()", include_test_deps=include_test_deps
    ) == ["scikit-learn"]


@pytest.mark.parametrize("include_test_deps", [False, True])
def test_deps_does_not_materialize_packages(monkeypatch, include_test_deps):
    """Discover requirements even when the optional package cannot be loaded."""

    class MissingPackage(_ModelPkgSklearnEstimator):
        _tags = {
            "python_dependencies": [
                "missing-aiod-test-package>=1",
                ["numpy", "pandas"],
            ],
            "tests:python_dependencies": "pytest",
        }

        def materialize(self):
            raise AssertionError("Dependency discovery must not materialize packages.")

    monkeypatch.setattr(_craft, "_id_lookup", lambda: {"MissingModel": MissingPackage})
    monkeypatch.setattr(
        _craft, "_get_class", lambda name: MissingPackage().materialize()
    )
    expected = {"missing-aiod-test-package>=1", "numpy"}
    if include_test_deps:
        expected.add("pytest")
    assert (
        set(_craft.deps("MissingModel()", include_test_deps=include_test_deps))
        == expected
    )


def test_deps_unknown_model():
    """Unknown identifiers should retain the dependency lookup error context."""
    with pytest.raises(RuntimeError, match="class UnknownModel is required"):
        _craft.deps("UnknownModel()")
