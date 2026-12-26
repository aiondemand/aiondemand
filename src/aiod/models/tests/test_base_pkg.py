"""Tests for the base package class."""

import sys
import types
import zlib

import pytest

from aiod.base._base_pkg import _BasePkg, _has_source, class_to_source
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


class AiodPkg__Uncompressed(_BasePkg):
    _tags = {
        "pkg_id": "UncompressedObj",
        "pkg_compression": None,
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


def test_get_obj_name_returns_none():
    """Return None when neither id nor a single pkg_id is set."""
    assert _BasePkg()._get_obj_name() is None
    assert AiodPkg__MissingDepMultiple()._get_obj_name() is None


def test_base_pkg_materialize_abstract():
    """Raise RuntimeError when _materialize is not implemented."""
    with pytest.raises(RuntimeError, match="abstract method"):
        _BasePkg()._materialize()


def test_serialize_uncompressed():
    """Return raw class source string when pkg_compression is None."""
    source = AiodPkg__Uncompressed().serialize()
    assert isinstance(source, str)
    assert "class AiodPkg__Uncompressed(_BasePkg):" in source


def test_serialize_zlib_compressed():
    """Return zlib-compressed class source bytes by default."""
    compressed = _BasePkg().serialize()
    assert isinstance(compressed, bytes)
    source = zlib.decompress(compressed).decode("utf-8")
    assert "class _BasePkg(BaseObject):" in source


def test_has_source(monkeypatch):
    """Check _has_source for real, missing, and fileless modules."""
    assert _has_source(_BasePkg) is True

    no_module = types.SimpleNamespace(__module__="nonexistent_module_for_test")
    assert _has_source(no_module) is False

    fileless_mod = types.ModuleType("fileless_mod_for_test")
    monkeypatch.setitem(sys.modules, "fileless_mod_for_test", fileless_mod)
    fileless_obj = types.SimpleNamespace(__module__="fileless_mod_for_test")
    assert _has_source(fileless_obj) is False


def test_class_to_source_dynamic_fallback():
    """Generate source for dynamically created classes without source files."""
    empty_cls = type("DynamicEmpty", (), {"__module__": "nonexistent_mod"})
    assert class_to_source(empty_cls) == "class DynamicEmpty:\n    pass"

    def helper_with_source(self):
        return 1

    dynamic_fn_ns = {}
    exec("def no_src_fn(self):\n    return 2", dynamic_fn_ns)
    no_src_fn = dynamic_fn_ns["no_src_fn"]
    no_src_fn.__module__ = "nonexistent_mod"

    rich_cls = type(
        "DynamicRich",
        (_BasePkg,),
        {
            "__module__": "nonexistent_mod",
            "value": 42,
            "with_src": helper_with_source,
            "without_src": no_src_fn,
        },
    )
    src = class_to_source(rich_cls)
    assert "class DynamicRich(_BasePkg):" in src
    assert "    value = 42" in src
    assert "def helper_with_source(self):" in src
    assert "    def without_src(self): ..." in src
