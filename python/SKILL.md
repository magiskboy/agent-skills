---
name: python
description: >-
  Python conventions for style, performance, design, tooling, and library
  choice. Use when writing, reviewing, or refactoring Python, or when the user
  asks about PEP 8, Pylint, Ruff, Google-style docstrings, type annotations,
  Python 3.13, uv, mypy, unittest, argparse, async/threading/multiprocessing,
  or libraries for machine learning (scikit-learn, scipy, numpy, pandas,
  matplotlib, Jupyter) and web (FastAPI, pydantic, Django, Flask). If the
  project already chooses tools or a Python version, follow that setup.
  Vietnamese triggers: "quy tắc viết code Python", "viết Python", "hiệu năng",
  "thư viện Python".
---

# Python

## Coding rules

1. Follow PEP 8.
2. Lint with Pylint, and run Ruff as well when it is available.
3. Write docstrings for every function, method, class, and module. Use Google style.
4. Use a comment to explain a statement, or a group of statements, that is hard to follow.
5. When a branch or a loop has a complicated condition, pull that condition into its own clearly named variable.
6. Naming:
    - Files: `snake_case`
    - Variables: `snake_case`
    - Classes: `PascalCase`
    - Constants: `UPPER_CASE`
7. Write type-safe code with Python's built-in type annotations and type checking.
8. Use the Python version the project specifies. If the project does not pin a version, use Python 3.13.
9. When a constant stands for a formula, write the formula rather than a precomputed number. Example: `SECONDS_PER_HOUR = 60 * 60`.
10. Do not call `os.getenv` at the point of use. Assign the value to a constant or a variable first. When the code needs many environment values, put them in a config module such as `config.py`.
11. Prefer a high-level API over a low-level one. Example: use `ThreadPool` rather than `threading.Thread`.
12. Initialize every variable and constant before it is used.
13. Put imports at the top of the module. Use a lazy import only to break a cyclic import.
14. For classes, use the mixin pattern common in the Python community.

## Performance

1. Improve the algorithm before reaching for hardware or architecture. Make the code fast on a single processing unit first.
2. For I/O-bound work such as network or filesystem access, prefer async. If async is not an option, use threading, or green threads such as greenlet or gevent.
3. For CPU-bound work such as matrix computation, use multiprocessing.
4. Do not call synchronous functions from async code. A sync call blocks the event loop.
5. When passing data between threads, processes, or async tasks, use that runtime's own types, such as `Queue`, `Event`, or `Pipe`, so data does not leak.
6. Prefer code whose behavior is predictable.
7. Handle every exception you can anticipate. In development, leave unexpected exceptions uncaught so the cause can be fixed. In production, catch unexpected exceptions and log them so they can be traced and the application does not crash.
8. Every loop and every recursive call must have a termination condition you can predict. If you cannot predict how it stops, do not use it.
9. For containers such as `list` and `dict`, the size at runtime must be predictable, and there must be a maximum size so memory cannot grow without bound.
10. Avoid `del`. Do not replace attributes on a module.

## Design

1. Start with the simple version. Do not add complexity the problem does not need.
2. Prefer code that is easy to read. Prefer a flat structure over deep nesting.
3. Give each module and package a clear boundary. Avoid large overlaps between them.
4. For stateless parts, prefer functional programming. For stateful parts, analyze the state carefully and design classes that follow ordinary OOP practice.
5. Prefer a stateless design over a stateful one.

## Tools

Follow the tools the project already uses. If it has no setup yet, use the tools below.

1. Use [uv](https://docs.astral.sh/uv/) to manage the project, the Python version, the virtual environment, dependencies, and packaging.
2. Use Ruff as the linter and the formatter.
3. Use mypy as the type checker.
4. Use the standard-library `unittest` package to write tests and to run them.
5. If the application needs a CLI framework, use the standard-library `argparse`.
6. Always use a virtual environment (`venv`) for the project.

## Recommended libraries

### Machine learning

Prefer small, effective libraries:

- scikit-learn for machine-learning algorithms
- SciPy for scientific computing, numerical methods, and optimization
- NumPy for multidimensional arrays and vectorized computation
- pandas to read and reshape tables, including CSV and Excel
- Matplotlib for charts and plots
- Jupyter Notebook when the work needs a notebook

### Web

Web projects usually fall into two kinds.

1. API only

- Prefer async code.
- Prefer FastAPI as the web framework.
- Use Pydantic for DTOs, validation, and serialization.
- Use `pydantic-settings` to load configuration from a file or from the environment.
- Use asyncpg or aiomysql for the database. Do not reach for SQLModel, SQLAlchemy, or another ORM unless the project specifically needs one.
- Use Gunicorn as the web server, with the `uvicorn[standard]` worker class (the build that uses uvloop as the event loop).

2. HTML UI

- Use Django. For a small project, use Flask with Jinja2.
- Use Gunicorn as the web server.
