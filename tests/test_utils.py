import ast
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils import inject_docs_into_code


def make_doc(*names, example="f(1)"):
    return SimpleNamespace(functions=[
        SimpleNamespace(name=n, description="New docs.", parameters=["a (int): first"],
                        returns="int", example=example)
        for n in names
    ])


CASES = {
    "simple": "def f(a):\n    return a\n",
    "multi-line signature": "def f(\n    a,\n    b=1,\n):\n    return a\n",
    "one-line docstring": 'def f(a):\n    """Old."""\n    return a\n',
    "multi-line docstring": 'def f(a):\n    """Old.\n\n    More.\n    """\n    return a\n',
    "only a docstring": 'def f(a):\n    """Old."""\n',
    "async": "async def f(a):\n    return a\n",
    "method": "class C:\n    def f(self, a):\n        return a\n",
    "decorated": "@staticmethod\ndef f(a):\n    return a\n",
    "decorated inner": "def f(a):\n    @wraps(a)\n    def g():\n        return a\n    return g\n",
    "windows line endings": "def f(a):\r\n    return a\r\n",
}


def without_docstring(code):
    """Compare code structure only, ignoring function docstrings."""
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(node):
            node.body = node.body[1:]
    return ast.dump(tree)


@pytest.mark.parametrize("code", CASES.values(), ids=CASES.keys())
def test_adds_docstring_and_keeps_code(code):
    result = inject_docs_into_code(code, make_doc("f"))
    fn = next(n for n in ast.walk(ast.parse(result)) if getattr(n, "name", None) == "f")
    assert ast.get_docstring(fn).startswith("New docs.")
    assert "Old." not in result
    assert without_docstring(result) == without_docstring(code)


def test_string_assignment_is_not_treated_as_a_docstring():
    result = inject_docs_into_code('def f(a):\n    x = """hi"""\n    return x\n', make_doc("f"))
    assert 'x = """hi"""' in result


def test_one_line_function_is_left_alone():
    code = "def f(a): return a\n"
    assert inject_docs_into_code(code, make_doc("f")) == code


def test_multi_line_example_with_quotes_stays_valid():
    result = inject_docs_into_code(CASES["simple"], make_doc("f", example='f("""x\\n""")\nf(2)'))
    assert 'f("""x\\n""")' in ast.get_docstring(ast.parse(result).body[0])


def test_invalid_python_gives_a_clear_error():
    with pytest.raises(ValueError, match="valid Python"):
        inject_docs_into_code("def f(:\n", make_doc("f"))
