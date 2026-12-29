import ast


def read_uploaded_file(uploaded_file) -> str:
    return uploaded_file.read().decode("utf-8")


def _build_docstring(fn, indent: str) -> list[str]:
    """Return the docstring for one documented function as indented lines."""
    text = [fn.description]
    if fn.parameters:
        text += ["", "Args:"]
        for param in fn.parameters:
            text += [f"    {line}" for line in param.splitlines()]
    text += ["", "Returns:"] + [f"    {line}" for line in fn.returns.splitlines()]
    text += ["", "Example:"] + [f"    {line}" for line in fn.example.splitlines()]

    # Escape anything that would end the docstring early or act as an escape code
    body = "\n".join(text).replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
    lines = ['"""', *body.split("\n"), '"""']
    return [f"{indent}{line}" if line.strip() else "" for line in lines]


def inject_docs_into_code(code: str, doc) -> str:
    """Add generated docstrings to the code, replacing any that already exist.

    Uses Python's ast module to find where each function body starts, so
    multi-line signatures, async functions and existing docstrings all work.
    """
    code = code.replace("\r\n", "\n")
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        raise ValueError(f"The code isn't valid Python (line {e.lineno}: {e.msg})") from e

    lines = code.split("\n")
    fn_docs = {fn.name: fn for fn in doc.functions}
    edits = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.name not in fn_docs:
            continue

        first = node.body[0]
        # A decorated inner function starts at its first decorator
        decorators = getattr(first, "decorator_list", [])
        start = min([first.lineno] + [d.lineno for d in decorators]) - 1
        indent = lines[start][:len(lines[start]) - len(lines[start].lstrip())]

        # Skip one-liners such as "def f(): return 1", which have no room for a docstring
        if lines[start][:first.col_offset].strip() and not decorators:
            continue

        end = start
        if ast.get_docstring(node, clean=False) is not None:
            end = first.end_lineno
            # Leave it alone if other code shares the docstring's last line
            if len(node.body) > 1 and node.body[1].lineno == first.end_lineno:
                continue
        edits.append((start, end, _build_docstring(fn_docs[node.name], indent)))

    # Work from the bottom up so earlier line numbers stay correct
    for start, end, docstring in sorted(edits, key=lambda e: e[0], reverse=True):
        lines[start:end] = docstring

    return "\n".join(lines)


def to_markdown(doc) -> str:
    md = f"# Module Documentation\n\n"
    md += f"## Summary\n{doc.module_summary}\n\n"
    
    if doc.dependencies:
        md += f"## Dependencies\n"
        for dep in doc.dependencies:
            md += f"- `{dep}`\n"
        md += "\n"
    
    md += f"## Functions\n\n"
    for fn in doc.functions:
        md += f"### `{fn.name}`\n"
        md += f"{fn.description}\n\n"
        md += f"**Parameters:**\n"
        for param in fn.parameters:
            md += f"- {param}\n"
        md += f"\n**Returns:** {fn.returns}\n\n"
        md += f"**Example:**\n```python\n{fn.example}\n```\n\n"
    
    if doc.notes:
        md += f"## Notes\n{doc.notes}\n"
    
    return md
