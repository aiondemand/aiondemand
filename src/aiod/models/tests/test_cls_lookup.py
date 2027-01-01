"""Tests for the resolution of object names which several libraries use."""

from collections import defaultdict

import pytest
from skbase.utils.dependencies import _check_soft_dependencies

from aiod.models._registry._cls_lookup import _all_objects, _id_lookup

# names which scikit-learn and at least one other indexed library use
SKLEARN_COLLISIONS = [
    "ARDRegression",
    "BaggingClassifier",
    "BaggingRegressor",
    "BayesianRidge",
    "ColumnTransformer",
    "DummyClassifier",
    "DummyRegressor",
    "FeatureUnion",
    "FunctionTransformer",
    "MLPClassifier",
    "MLPRegressor",
    "OneHotEncoder",
    "OrdinalEncoder",
    "PoissonRegressor",
    "PowerTransformer",
    "SequentialFeatureSelector",
    "StackingClassifier",
    "StackingRegressor",
    "TransformedTargetRegressor",
]

# names which several indexed libraries other than scikit-learn use
OTHER_COLLISIONS = [
    "AUCalibration",
    "BoxCoxTransformer",
    "CRPS",
    "ColumnSelector",
    "ConstraintViolation",
    "EmpiricalCoverage",
    "IntervalWidth",
    "LogLoss",
    "LogTransformer",
    "PinballLoss",
    "SquaredDistrLoss",
]


@pytest.mark.parametrize("name", SKLEARN_COLLISIONS)
def test_scikit_learn_takes_precedence(name):
    """A name used by scikit-learn resolves to the scikit-learn object."""
    pkg = _id_lookup()[name]

    assert pkg.get_class_tag("pkg_pypi_name") == "scikit-learn"


def test_all_name_collisions_are_declared():
    """A newly indexed name must not silently shadow, or be shadowed by, another."""
    libraries = defaultdict(set)
    for pkg in _all_objects():
        for name in pkg.contained_ids():
            libraries[name].add(pkg.get_class_tag("pkg_pypi_name"))

    collisions = {name for name, used_by in libraries.items() if len(used_by) > 1}

    assert collisions == set(SKLEARN_COLLISIONS + OTHER_COLLISIONS)


@pytest.mark.skipif(
    not _check_soft_dependencies("scikit-learn", severity="none"),
    reason="run only if scikit-learn is installed",
)
def test_get_returns_the_scikit_learn_class():
    """Getting a shared name only needs scikit-learn to be installed."""
    from sklearn.dummy import DummyClassifier

    from aiod.models._registry._get import get

    assert get("DummyClassifier") is DummyClassifier
