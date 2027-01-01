"""Model retrieval utility for classes."""

from functools import lru_cache


def _get_class(id: str):
    """Retrieve model class with unique identifier.

    Parameter
    ---------
    id : str
        unique identifier of class to retrieve

    Returns
    -------
    class
        retrieved class

    Raises
    ------
    ModuleNotFoundError
        if dependencies of object to retrieve are not satisfied
    """
    id_lookup = _id_lookup()
    obj = id_lookup.get(id)
    if obj is None:
        raise ValueError(
            f"Error in aiod.get, object with package id {id} does not exist."
        )
    return obj(id).materialize()


# todo: need to generalize this later to more types
# currently intentionally retrieves only classifiers
# todo: replace this, optionally, by database backend
def _id_lookup(obj_type=None):
    return _id_lookup_cached(obj_type=obj_type).copy()


@lru_cache
def _id_lookup_cached(obj_type=None):
    all_objs = _all_objects(obj_type=obj_type)

    # Libraries can use the same object name, and the package processed last wins.
    # scikit-learn defines the API that the others follow, so process it last
    # (sorting is stable, the order among the other packages is unchanged).
    all_objs = sorted(
        all_objs,
        key=lambda obj: obj.get_class_tag("pkg_pypi_name") == "scikit-learn",
    )

    lookup_dict = {}
    for obj in all_objs:
        obj_index = obj.get_class_tag("pkg_id")
        if obj_index != "__multiple":
            lookup_dict[obj_index] = obj
        else:
            obj_all_ids = obj.contained_ids()
            lookup_dict.update(dict.fromkeys(obj_all_ids, obj))

    return lookup_dict


@lru_cache
def _all_objects(obj_type=None):
    from skbase.lookup import all_objects

    from aiod.models.apis._sklearn_apis import _ModelPkgSklearnEstimator

    return all_objects(
        object_types=_ModelPkgSklearnEstimator,
        package_name="aiod",
        return_names=False,
        modules_to_ignore=["tests", "utils", "base", "registry"],
    )
