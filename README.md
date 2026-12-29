# Python Documentation Generator

A web app that reads a Python file and writes its documentation: a structured Markdown page, plus a copy of your code with docstrings added.

**[Try the live demo](https://doc-generator-jawhq4ummmcjg7mgf9srlg.streamlit.app/)** (it may take a minute to wake up)

## Features

- **Two ways to add code:** paste it in or upload a `.py` file.
- **Markdown docs:** a module summary, dependencies, and each function's parameters, return value and a usage example, shown as a live preview next to the raw Markdown.
- **Annotated code:** docstrings are added to your original source, replacing any that are already there.
- **Downloads:** save the docs as `.md` or the annotated code as `.py`.

## How it works

1. **Extract:** a LangChain chain sends your code to GPT-4o-mini with instructions to document only what is in the file.
2. **Structure:** a Pydantic output parser checks the reply against a fixed schema (`ModuleDoc` and `FunctionDoc`), so the rest of the app works with typed data instead of free text.
3. **Render:** the result is turned into Markdown.
4. **Inject:** Python's `ast` module finds where each function body starts, so docstrings land in the right place even with multi-line signatures, async functions or existing docstrings.

| File | What it does |
| --- | --- |
| `app.py` | Streamlit interface |
| `chain.py` | Prompt, model and LangChain chain |
| `parser.py` | Pydantic schema for the documentation |
| `utils.py` | Markdown output and docstring injection |
| `tests/` | Tests for docstring injection |

## Run it locally

You need Python 3.10 or newer and an [OpenAI API key](https://platform.openai.com/api-keys).

```bash
git clone https://github.com/omckinnell/doc-generator.git
cd doc-generator
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` (Git ignores this file, so your key stays private):

```toml
OPENAI_API_KEY = "your-key-here"
```

Then start the app:

```bash
streamlit run app.py
```

To run the tests:

```bash
pip install pytest
pytest
```

## Limitations

- The descriptions are written by an AI model, so check them before you rely on them.
- Your code is sent to OpenAI to be analyzed. Don't use it on code you need to keep private.
- Functions are matched by name, so two with the same name (such as `__init__` in two classes) get the same docstring.
- It handles one file at a time.

## Built with

Python, Streamlit, LangChain, Pydantic and OpenAI's GPT-4o-mini
