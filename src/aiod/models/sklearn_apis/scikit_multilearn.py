# ruff: noqa: E501
"""scikit-multilearn model package."""

from aiod.models.apis import _ModelPkgSklearnEstimator


class AiodPkg__ScikitMultilearn(_ModelPkgSklearnEstimator):
    """Index scikit-multilearn estimators without replacing sklearn identifiers."""

    _tags = {
        "pkg_id": "__multiple",
        "python_dependencies": "scikit-multilearn",
        "pkg_pypi_name": "scikit-multilearn",
        "object_types": ["classifier", "clusterer"],
    }

    # Prefix ClassifierChain because scikit-learn already owns that identifier (#57).
    _obj_dict = {
        "BRkNNaClassifier": "skmultilearn.adapt.BRkNNaClassifier",
        "BRkNNbClassifier": "skmultilearn.adapt.BRkNNbClassifier",
        "BalancedKMeansClusterer": "skmultilearn.cluster.balancedkmeans.BalancedKMeansClusterer",
        "BinaryRelevance": "skmultilearn.problem_transform.BinaryRelevance",
        "FixedLabelSpaceClusterer": "skmultilearn.cluster.FixedLabelSpaceClusterer",
        "LabelPowerset": "skmultilearn.problem_transform.LabelPowerset",
        "LabelSpacePartitioningClassifier": "skmultilearn.ensemble.LabelSpacePartitioningClassifier",
        "MLARAM": "skmultilearn.adapt.MLARAM",
        "MLTSVM": "skmultilearn.adapt.MLTSVM",
        "MLkNN": "skmultilearn.adapt.MLkNN",
        "MajorityVotingClassifier": "skmultilearn.ensemble.MajorityVotingClassifier",
        "MatrixLabelSpaceClusterer": "skmultilearn.cluster.MatrixLabelSpaceClusterer",
        "RakelD": "skmultilearn.ensemble.RakelD",
        "RakelO": "skmultilearn.ensemble.RakelO",
        "RandomLabelSpaceClusterer": "skmultilearn.cluster.RandomLabelSpaceClusterer",
        "ScikitMultilearnClassifierChain": "skmultilearn.problem_transform.ClassifierChain",
    }

    _type_of_objs = {
        "BRkNNaClassifier": "classifier",
        "BRkNNbClassifier": "classifier",
        "BalancedKMeansClusterer": "clusterer",
        "BinaryRelevance": "classifier",
        "FixedLabelSpaceClusterer": "clusterer",
        "LabelPowerset": "classifier",
        "LabelSpacePartitioningClassifier": "classifier",
        "MLARAM": "classifier",
        "MLTSVM": "classifier",
        "MLkNN": "classifier",
        "MajorityVotingClassifier": "classifier",
        "MatrixLabelSpaceClusterer": "clusterer",
        "RakelD": "classifier",
        "RakelO": "classifier",
        "RandomLabelSpaceClusterer": "clusterer",
        "ScikitMultilearnClassifierChain": "classifier",
    }

    _objs_by_type = {
        "classifier": [
            "BRkNNaClassifier",
            "BRkNNbClassifier",
            "BinaryRelevance",
            "LabelPowerset",
            "LabelSpacePartitioningClassifier",
            "MLARAM",
            "MLTSVM",
            "MLkNN",
            "MajorityVotingClassifier",
            "RakelD",
            "RakelO",
            "ScikitMultilearnClassifierChain",
        ],
        "clusterer": [
            "BalancedKMeansClusterer",
            "FixedLabelSpaceClusterer",
            "MatrixLabelSpaceClusterer",
            "RandomLabelSpaceClusterer",
        ],
    }
