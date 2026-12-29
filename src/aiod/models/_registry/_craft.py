"""Quick crafting methods to build an object from string.

craft(spec)
    craft an object or estimator from string

deps(spec)
    retrieves all dependencies required to craft str, in PEP440 format

The ``craft`` function is a pair to ``str`` coercion, the two can be seen as
deserialization/serialization counterparts to each other.

That is,
spec = str(my_est)
new_est = craft(spec)

will have the same effect as new_est = spec.clone()
"""

import ast
import re

from aiod.models._registry._cls_lookup import _get_class, _id_lookup


def _extract_class_names(spec):
    """Get all maximal alphanumeric substrings that start with a capital."""
    pattern = r"\b([A-Z][A-Za-z0-9_]*)\b"
    cls_name_list = re.findall(pattern, spec)

    EXCLUDE_LIST = ["True", "False", "None"]
    cls_name_list = [x for x in cls_name_list if x not in EXCLUDE_LIST]

    return cls_name_list


def craft(spec, safe=False, namespace_plugin=None):
    """Instantiate an object from the specification string.

    By default, ``spec`` is executed as python code, so it must come from a
    trusted source. Use ``safe=True`` for specifications from untrusted sources,
    such as the output of a language model.

    If ``safe=True``, only simple expressions are allowed.
    The accepted "safe" grammar is intentionally small:

    .. code-block:: text

        expression ::= NAME | NAME "(" arguments ")" | expression BINOP expression
                        | UNARYOP expression

        arguments  ::= positional_argument | keyword_argument | arguments "," arguments

        positional_argument ::= expression | CONSTANT
        keyword_argument    ::= NAME "=" (expression | CONSTANT)

    Where

    .. code-block:: text

        NAME       ::= valid Python identifier, object name in the ``aiod`` registry
        CONSTANT   ::= literal value (e.g., number, string, boolean)
        BINOP      ::= valid Python binary operator (e.g., +, -, *, /)
        UNARYOP    ::= valid Python unary operator (e.g., +, -, ~)

    Lists, tuples, sets and dicts of the above are allowed as well.

    This permits simple constructor calls such as ``A(a=42)``,
    or nested constructor calls such as ``A(a=42, b=B("test"))``.

    In particular, does not permit attribute access, lambdas, comprehensions,
    imports, assignments, function calls through arbitrary expressions, etc,
    which are "unsafe" in the sense of allowing arbitrary code injection.

    Safe mode restricts which code is run, it is not a sandbox: the constructors
    in ``spec`` are called, and the resources they use are not limited.

    Parameters
    ----------
    spec : str
        A string that evaluates to construct an object if all required
        class names are available in scope.

        * option 1: an expression that evaluates to the object
        * option 2: a sequence of assignments in valid python code,
          with the object to be defined preceded by a "return".
          Option 2 is not available in ``safe=True`` mode.

    safe : bool, optional (default=False)
        whether to enforce safe expressions according to the rules above.

        * if True, only allow safe expressions, and raise a ``ValueError`` otherwise.
        * if False, allow all expressions.

    namespace_plugin : dict or iterable of (str, object) tuples, optional
        additional namespace for resolving names in the specification,
        maps names to objects. Takes precedence over the ``aiod`` registry.

    Returns
    -------
    obj : constructed object

    Examples
    --------
    >>> from aiod.models._registry._craft import craft
    >>> craft("RandomForestClassifier(n_estimators=10)", safe=True)
    RandomForestClassifier(n_estimators=10)
    """
    namespace_plugin = dict(namespace_plugin or {})

    if safe:
        return _craft_safe(spec, namespace_plugin)

    register = _build_register(_extract_class_names(spec), namespace_plugin)

    try:
        obj = eval(spec, globals(), register)
    except Exception:
        from textwrap import indent

        spec_fun = indent(spec, "    ")
        spec_fun = (
            """
def build_obj():
"""
            + spec_fun
        )

        exec(spec_fun, register, register)
        obj = eval("build_obj()", register, register)

    return obj


def _build_register(names, namespace_plugin):
    """Look up the objects behind names, with priority to ``namespace_plugin``."""
    register = dict(namespace_plugin)

    for name in names:
        if name in register:
            continue
        try:
            register[name] = _get_class(name)
        except Exception as e:
            raise RuntimeError(
                f"class {name} is required to build spec, but get('{name}') failed"
            ) from e

    return register


# _craft_safe and _validate_ast are adapted from sktime.registry._craft
# copyright: sktime developers, BSD-3-Clause License
# https://github.com/sktime/sktime/blob/main/LICENSE


def _craft_safe(spec, namespace_plugin):
    """Instantiate an object from a specification string, see ``craft``."""
    try:
        tree = ast.parse(spec, mode="exec")
    except SyntaxError as e:
        raise ValueError(
            f"Error in craft utility: failed to parse specification: {spec}"
        ) from e

    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.Expr):
        raise ValueError(
            "Error in craft utility: safe mode requires a single expression, "
            f"but got a block of code: {spec}"
        )

    # Names are taken from the AST and not by _extract_class_names, which mistakes
    # capitalized strings and arguments for classes, e.g., C in "SVC(C=1.0)".
    # Unknown names are left out of the register, so that validation rejects them.
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    register = _build_register(names & _id_lookup().keys(), namespace_plugin)

    if not _validate_ast(tree, register):
        raise ValueError(
            f"Error in craft utility: unsafe or invalid specification supplied: {spec}"
        )

    expr_tree = ast.Expression(body=tree.body[0].value)

    try:
        return eval(
            compile(expr_tree, "<craft>", "eval"),
            {"__builtins__": {}},
            register,
        )
    except Exception as e:
        raise ValueError(
            f"Error in craft utility: failed to evaluate specification: {spec}"
        ) from e


def _validate_ast(tree, register):
    """Validate that ``spec`` contains only safe constructor expressions.

    The accepted grammar is intentionally small:

    .. code-block:: text

        expression ::= NAME | NAME "(" arguments ")" | expression BINOP expression
                        | UNARYOP expression

        arguments  ::= positional_argument | keyword_argument | arguments "," arguments

        positional_argument ::= expression | CONSTANT
        keyword_argument    ::= NAME "=" (expression | CONSTANT)

    Where

    .. code-block:: text

        NAME       ::= valid Python identifier, object name in the ``aiod`` registry
        CONSTANT   ::= literal value (e.g., number, string, boolean)
        BINOP      ::= valid Python binary operator (e.g., +, -, *, /)
        UNARYOP    ::= valid Python unary operator (e.g., +, -, ~)

    This permits nested constructor calls such as:

        A(a=42, b=B("test"))

    and only such calls.
    In particular, does not permit attribute access, lambdas, comprehensions,
    imports, assignments, function calls through arbitrary expressions, etc.

    Parameters
    ----------
    tree : ast.Expression or ast.AST
        The abstract syntax tree of the specification to validate.
    register : dict
        The registry of allowed names (estimators, methods, variables) for validation.

    Returns
    -------
    bool
        True if the AST is valid according to the safe spec rules, False otherwise.
    """
    reg = register  # for shorter expressions below

    if isinstance(tree, ast.Module):
        return (
            len(tree.body) == 1
            and isinstance(tree.body[0], ast.Expr)
            and _validate_ast(tree.body[0].value, reg)
        )

    # Only names explicitly supplied in the estimator registry are
    # available for variables. In particular, don't permit dunder names.
    if isinstance(tree, ast.Name):
        return tree.id in reg and not tree.id.startswith("__")

    # Constants are safe as values.
    # In particular, this allows strings, numbers, booleans, None, etc.
    if isinstance(tree, ast.Constant):
        return True

    # Literal containers are also safe provided all nested elements are safe.
    if isinstance(tree, (ast.List, ast.Tuple, ast.Set)):
        return all(_validate_ast(elt, reg) for elt in tree.elts)

    if isinstance(tree, ast.Dict):
        return all(
            _validate_ast(key, reg) and _validate_ast(value, reg)
            for key, value in zip(tree.keys, tree.values, strict=True)
        )

    # binary and unary operators (dunder operations)
    # are allowed, since this is how we can build pipelines
    allowed_binops = (
        ast.Add,
        ast.Sub,
        ast.Mult,
        ast.Div,
        ast.FloorDiv,
        ast.Mod,
        ast.Pow,
        ast.MatMult,
        ast.BitOr,
        ast.BitAnd,
        ast.BitXor,
        ast.LShift,
        ast.RShift,
    )

    allowed_unaryops = (
        ast.UAdd,
        ast.USub,
        ast.Not,
        ast.Invert,
    )

    if isinstance(tree, ast.BinOp):
        if not isinstance(tree.op, allowed_binops):
            return False
        return _validate_ast(tree.left, reg) and _validate_ast(tree.right, reg)

    if isinstance(tree, ast.UnaryOp):
        if not isinstance(tree.op, allowed_unaryops):
            return False
        return _validate_ast(tree.operand, reg)

    if isinstance(tree, ast.Call):
        # Only direct calls such as A(...) are allowed.
        #
        # This deliberately rejects:
        #   obj.A(...)
        #   getattr(...)(...)
        #   (lambda: ...)(...)
        if not isinstance(tree.func, ast.Name):
            return False

        if not _validate_ast(tree.func, reg):
            return False

        for arg in tree.args:
            if not _validate_ast(arg, reg):
                return False

        for kw in tree.keywords:
            # **kwargs is represented by keyword.arg == None.
            if kw.arg is None:
                return False
            if not _validate_ast(kw.value, reg):
                return False

        return True

    # the above is an exhaustive list of what is allowed
    # hence, if we reach this point, the AST contains an unsupported node type
    return False


def deps(spec, include_test_deps=False):
    """Get PEP 440 dependency requirements for a craft spec.

    Requirements are read from registry metadata without materializing models,
    so the corresponding optional packages do not need to be installed.

    Parameters
    ----------
    spec : str
        Object specification string.

    include_test_deps : bool, default=False
        Whether to include test dependencies.

    Returns
    -------
    reqs : list of str
        PEP 440 compatible requirement strings.
    """
    dep_strs = []
    registry = _id_lookup()

    for x in _extract_class_names(spec):
        try:
            cls = registry[x]
        except Exception as e:
            raise RuntimeError(
                f"class {x} is required to build spec, but get('{x}') failed"
            ) from e

        def _resolve_disjunctions(dep):
            if isinstance(dep, list):
                return dep[0]
            return dep

        def _coerce_dep_strs(dep):
            if dep is None:
                return []
            if isinstance(dep, str):
                return [dep] if len(dep) > 0 else []
            if isinstance(dep, list):
                return [_resolve_disjunctions(d) for d in dep]
            return dep

        new_deps = cls.get_class_tag("python_dependencies")
        dep_strs += _coerce_dep_strs(new_deps)

        if include_test_deps:
            test_deps = cls.get_class_tag("tests:python_dependencies")
            dep_strs += _coerce_dep_strs(test_deps)

    return list(set(dep_strs))


def imports(spec):
    """Get import code block for a craft spec.

    Parameters
    ----------
    spec : str
        Object specification string.

    Returns
    -------
    import_str : str
        Python import statements required for spec.
    """
    import_strs = []

    for x in _extract_class_names(spec):
        try:
            cls = _get_class(x)
        except Exception as e:
            raise RuntimeError(
                f"class {x} is required to build spec, but get('{x}') failed"
            ) from e

        import_module = _get_public_import(cls.__module__)
        import_str = f"from {import_module} import {x}"
        import_strs.append(import_str)

    if len(import_strs) == 0:
        return ""

    return "\n".join(sorted(set(import_strs)))


def _get_public_import(module_path: str) -> str:
    """Get the public import path from full import path.

    Removes everything from the first private submodule
    (starting with '_') onwards.
    """
    parts = module_path.split(".")
    for i, part in enumerate(parts):
        if part.startswith("_"):
            return ".".join(parts[:i])
    return module_path
