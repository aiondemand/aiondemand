"""Tests for scikit-multilearn indexing."""

import pytest
from skbase.utils.dependencies import _check_soft_dependencies


@pytest.mark.skipif(
    not _check_soft_dependencies("scikit-multilearn", severity="none"),
    reason="run only if scikit-multilearn is installed",
)
def test_get_scikit_multilearn_estimators():
    from skmultilearn.adapt import MLkNN
    from skmultilearn.problem_transform import BinaryRelevance, ClassifierChain

    from aiod.models import get

    assert get("MLkNN") == MLkNN
    assert get("BinaryRelevance") == BinaryRelevance
    assert get("ScikitMultilearnClassifierChain") == ClassifierChain
    assert get("ClassifierChain").__module__.startswith("sklearn")

    from aiod.models.sklearn_apis.scikit_multilearn import AiodPkg__ScikitMultilearn

    for estimator_id in AiodPkg__ScikitMultilearn.contained_ids():
        estimator_cls = get(estimator_id)
        assert isinstance(estimator_cls, type)


@pytest.mark.skipif(
    _check_soft_dependencies("scikit-multilearn", severity="none"),
    reason="run only if scikit-multilearn is not installed",
)
def test_get_scikit_multilearn_softdep_not_present():
    from aiod.models import get

    with pytest.raises(ModuleNotFoundError, match=r"scikit-multilearn"):
        get("MLkNN")
