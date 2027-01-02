"""Testing of crafting functionality for sklearn components."""

import pytest

from aiod.models._registry._craft import craft, imports

simple_spec = "RandomForestClassifier()"
simple_spec_with_params = "RandomForestClassifier(n_estimators=10, max_depth=3)"

pipeline_spec = """
pipe = Pipeline(steps=[
    ("scaler", StandardScaler()),
    ("clf", RandomForestClassifier())
])

return GridSearchCV(
    estimator=pipe,
    param_grid={
        "clf__n_estimators": [10, 50],
        "clf__max_depth": [None, 5],
    },
    cv=5,
)
"""

specs = [
    simple_spec,
    simple_spec_with_params,
    pipeline_spec,
]


@pytest.mark.parametrize("spec", specs)
@pytest.mark.parametrize("safe", [True, False])
def test_craft(spec, safe):
    """Check that crafting works and is inverse to str coercion."""
    # blocks of code with a "return" are not available in safe mode
    if safe and "return" in spec:
        with pytest.raises(ValueError, match="safe mode"):
            craft(spec, safe=safe)
        return

    crafted_obj = craft(spec, safe=safe)

    new_spec = str(crafted_obj)

    crafted_again = craft(new_spec, safe=safe)

    # in sktime, we would assert crafted_again == crafted_obj,
    # but sklearn estimators do not implement __eq__ as parameter equality
    assert type(crafted_obj) is type(crafted_again)
    assert str(crafted_again) == str(crafted_obj)


# adapted from sktime.registry.tests.test_craft
# copyright: sktime developers, BSD-3-Clause License
@pytest.mark.parametrize(
    "spec",
    [
        # Attribute access
        "RandomForestClassifier().fit",
        "RandomForestClassifier().foo()",
        "RandomForestClassifier.__init__",
        # Indirect / arbitrary function calls
        "getattr(RandomForestClassifier(), 'fit')",
        "(lambda: RandomForestClassifier())()",
        "RandomForestClassifier()()",
        # Lambdas
        "RandomForestClassifier(n_estimators=lambda: 1)",
        # Comprehensions / generators
        "[RandomForestClassifier() for _ in range(1)]",
        "(RandomForestClassifier() for _ in range(1))",
        # Arbitrary builtin/function names are not in the registry
        "eval('RandomForestClassifier()')",
        "open('foo')",
        "getattr",
        # Dunder names
        "__import__('os')",
        "__builtins__",
        # Unpacking
        "RandomForestClassifier(**{})",
        "RandomForestClassifier(*[])",
        # Statements / multi-statement code
        "x = RandomForestClassifier()",
        "RandomForestClassifier(); RandomForestClassifier()",
        "import os",
        # Unsupported expression forms
        "RandomForestClassifier() if True else RandomForestClassifier()",
        "RandomForestClassifier() and RandomForestClassifier()",
        "RandomForestClassifier() == RandomForestClassifier()",
        "RandomForestClassifier(criterion=f'{1}')",
    ],
)
def test_craft_safe_rejects_unsafe_specs(spec):
    """Test that unsafe Python constructs are rejected in safe mode."""
    with pytest.raises(ValueError, match="unsafe or invalid specification|safe mode"):
        craft(spec, safe=True)


def test_craft_safe_does_not_run_rejected_spec(tmp_path, monkeypatch):
    """Check that a rejected spec has no side effect, but has one by default."""
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "created"
    spec = "open('created', 'w').close()"

    with pytest.raises(ValueError, match="unsafe or invalid specification"):
        craft(spec, safe=True)
    assert not path.exists()

    craft(spec)
    assert path.exists()


@pytest.mark.parametrize("safe", [True, False])
def test_craft_capitals_are_not_mistaken_for_classes(safe):
    """Check that capitalized arguments and strings are not looked up as classes."""
    spec = "Pipeline([('Scale', StandardScaler()), ('Model', SVC(C=2.0))])"
    pipe = craft(spec, safe=safe)

    assert list(pipe.named_steps) == ["Scale", "Model"]
    assert pipe.named_steps["Model"].C == 2.0


@pytest.mark.parametrize("safe", [True, False])
@pytest.mark.parametrize("as_type", [dict, list])
def test_craft_namespace_plugin(safe, as_type):
    """Check that the plugin adds names and takes precedence over the registry."""
    plugin = {"NotInRegistry": dict, "RandomForestClassifier": list}
    plugin = plugin if as_type is dict else list(plugin.items())
    spec = "NotInRegistry(a=RandomForestClassifier())"

    assert craft(spec, safe=safe, namespace_plugin=plugin) == {"a": []}


def test_craft_safe_error_keeps_the_cause():
    """Check that the reason for a failed construction can be retrieved."""
    with pytest.raises(ValueError, match="failed to evaluate") as exc_info:
        craft("RandomForestClassifier(foo=1)", safe=True)
    assert isinstance(exc_info.value.__cause__, TypeError)


def test_imports_simple():
    """Check that imports produces correct import for simple estimator."""
    expected = "from sklearn.ensemble import RandomForestClassifier"
    assert imports(simple_spec) == expected


def test_imports_ignores_labels_keywords_and_comments():
    """Only estimator references should produce imports."""
    spec = "Pipeline([('Model', SVC(C=2.0))])  # Classifier"
    assert (
        imports(spec)
        == "from sklearn.pipeline import Pipeline\nfrom sklearn.svm import SVC"
    )


def test_imports_pipeline():
    """Check that imports produces correct imports for pipeline spec."""
    expected = (
        "from sklearn.ensemble import RandomForestClassifier\n"
        "from sklearn.model_selection import GridSearchCV\n"
        "from sklearn.pipeline import Pipeline\n"
        "from sklearn.preprocessing import StandardScaler"
    )
    assert imports(pipeline_spec) == expected
