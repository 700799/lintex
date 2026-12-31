# Changelog

All notable changes to lintex are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/). While the version is 0.x, rule defaults and
severities may change between minor versions as they are tuned on real codebases.

## [Unreleased]

## [0.2.0] - 2026-11-05

### Added

- About 290 more LX101 entries for breaking changes in widely used libraries: NumPy 2.x, pandas
  2 and 3, SciPy 1.12-1.15, scikit-learn, Django 4 and 5, Werkzeug 3, Jinja2 3.1, Flask 3,
  SQLAlchemy 2, matplotlib 3.8/3.9, seaborn, networkx 3, Selenium 4 (`find_element_by_*`),
  Streamlit (`st.cache`, `st.experimental_*`), Transformers 5, huggingface_hub 1.0, datasets 3,
  LangChain 1.0, PyPDF2 3, pymongo 4, tweepy 4, python-telegram-bot 20, and abandoned packages
  (`nose`, `aioredis`, BeautifulSoup 3). Each was checked against the installed package, and
  the removal version was confirmed by installing the releases on either side.
- `scripts/verify_knowledge.py` checks curated third-party entries against whatever is
  installed: removed names are gone, deprecated names exist, rewrite targets are real.

- LX101 is aware of third-party versions. A removed or deprecated library API is not reported
  when the project is pinned below the version that removed it (`pydantic==1.10` with
  `pydantic.BaseSettings`). Versions come from `package-versions` in the config, lockfiles
  (`uv.lock`, `poetry.lock`, `pdm.lock`, `Pipfile.lock`), `requirements*.txt` pins and upper
  bounds in `pyproject.toml`.
- `lintex report` shows each rule's fix rate and points out rules that are caught often but
  rarely fixed, with how to downgrade them. `--json` gains `fix_rate` and `noisy` per rule.
- `scripts/corpus_check.py` and a CI job that lint pinned releases of ten popular packages and
  fail when any rule's count rises above the recorded baseline.

### Fixed

- `numpy.bool` and `numpy.long` are no longer reported: NumPy 2.0 brought both back.
- LangChain's legacy modules (`langchain.llms`, `langchain.schema`, `LLMChain`, ...) and
  `matplotlib.cm.get_cmap` are now errors with the right removal version (LangChain 1.0,
  matplotlib 3.9) instead of deprecation warnings; pydantic's `error_wrappers`, `generics`,
  `json` and `tools` shims, which still import, are warnings instead of errors.
- Version-aware skipping now also applies to method entries (`.parse_obj()`, `.applymap()`).

- `# lintex: ignore` and `# lintex: skip-file` are only honoured in real comments, not inside
  string literals or docstrings.
- A Python 2 name bound by a relative or star import (`from .compat import basestring`,
  `from . import apply`) is no longer reported by LX101. Found by the corpus check in requests
  and SQLAlchemy.
- LX102 no longer reports Windows- and macOS-only stdlib names (`ctypes.windll`,
  `subprocess.STARTUPINFO`, `signal.CTRL_C_EVENT`, ...) when lintex runs on Linux.
- An empty `lintex report` names the directory it looked up and says how to point it elsewhere.

- LX401 now catches elision comments such as `# ... existing validation logic unchanged.`
  (a wider set of nouns, paired with an explicit "unchanged / omitted / ..." marker so ordinary
  comments are not flagged).
- The Claude Code hook, `lintex report`, `lintex statusline` and `lintex doctor` now agree on where
  the session ledger lives when there is no config file (config dir, else enclosing git repo, else
  the working directory). Previously the hook keyed it on the edited file's own directory.
- `check --fix` could overwrite the wrong characters on Python 3.9-3.11, where `ast` reports wrong
  columns for names inside multi-line f-strings. Every autofix now carries the text it expects at
  its span and is skipped if it differs, and a fix that would make a valid file unparseable is
  never written.
- Explicitly named non-Python files (`lintex check README.md`, shell globs) are skipped instead of
  being reported as syntax errors.
- LX201 no longer flags English prose such as `f"Select a value from {menu}"`, and now detects SQL
  that starts with a `--` or `/* */` comment.
- `# lintex: ignore` on the last line of a short multi-line statement now suppresses it.

### Added

- LX101 now flags Python 2 builtins used as bare names (`xrange`, `unicode`, `raw_input`,
  `basestring`, `long`, `reduce`, ...), with `--fix` rewrites for the pure renames, and ~70 more
  Python 2 stdlib modules and functions (`md5`, `BaseHTTPServer`, `string.join`, `types.StringType`).
- Migration knowledge for the libraries agents get wrong most: pydantic 1 → 2 (`parse_obj_as`,
  `ConstrainedStr`, `.parse_obj()` → `.model_validate()`), openai 0.x → 1.x (`openai.Audio`,
  `openai.api_key`), LangChain 0.1 → 0.2+ (`langchain.schema`, `LLMChain`, `initialize_agent`),
  TensorFlow 1 → 2, plus Django, Flask, Pillow, scikit-learn, matplotlib and pytest removals.
- The typeshed sync can pull third-party `@deprecated` names from PyPI's `types-*` stub packages
  (`--stub-packages default`), so the generated pack now covers requests, PyYAML, setuptools,
  docutils and ~25 more libraries without a typeshed checkout.
- A Claude Code plugin (`/plugin marketplace add 700799/lintex`, then
  `/plugin install lintex@lintex`) that installs the edit hook plus `/lintex:check`,
  `/lintex:report` and `/lintex:doctor`. The hook finds lintex as a module, on PATH, or via
  `python -m lintex`, and if none exists tells Claude once per session how to install it.
- `lintex check --fix` applies the mechanical rewrites: pure renames of names that no
  longer exist (`collections.Mapping` → `collections.abc.Mapping`, `.iteritems()` → `.items()`,
  `sys.maxint` → `sys.maxsize`, `np.float` → `float`, `assertEquals` → `assertEqual`, ...).
  Findings that can be fixed are tagged `[fixable]` and carry an `autofix` in `--json`. Anything
  that would need a new import or a judgement call stays a text-only fix.
- `lintex init` writes a commented `[tool.lintex]` block into `pyproject.toml` (or a
  `.lintex.toml`), and `--hooks` installs the Claude Code hook, status line and git hook in one go.
- `lintex doctor` checks that lintex is on PATH, the config loads, which Python is targeted, the
  knowledge packs loaded, and whether the Claude Code hook, status line, git hook and ledger are
  wired up, with the command to run for each that isn't.

### Fixed

- Piping output into a pager or `head` no longer ends in a `BrokenPipeError` traceback;
  lintex exits quietly. Ctrl-C prints one line instead of a stack trace.
- `lintex rules` and `lintex explain` accept `--color` / `--no-color` like the other commands.

## [0.1.0] - 2026-10-23

First release.

### Rules

- **LX001** syntax-error: the file does not parse (often a truncated edit).
- **LX101** hallucinated-api: removed, deprecated or Python-2-only APIs, from a curated pack
  and a pack generated from typeshed. Stdlib removals are judged against the project's minimum
  Python (`requires-python` or `target-version`).
- **LX102** nonexistent-stdlib-name: names that don't exist in a stdlib module, with
  "did you mean" suggestions (Python 3.10+).
- **LX103** unresolvable-import (opt-in): imports that aren't installed, stdlib or local.
- **LX201** sql-string-interpolation: SQL built with f-strings, `.format()`, `%` or `+`.
- **LX202** raw-sql (opt-in): any raw SQL, for ORM-only projects.
- **LX203** dangerous-call: `eval`/`exec`, unsafe deserialization, `yaml.load` without a safe
  loader, `os.system`, `shell=True`, `verify=False`.
- **LX204** insecure-file-operation: `tempfile.mktemp`, world-writable modes, tar
  `extractall()` without `filter=`, hard-coded `/tmp` paths.
- **LX205** banned-api: project-specific banned modules and functions with custom messages.
- **LX301–LX305** agent bloat: function length, cyclomatic complexity, parameter count,
  nesting depth, module length.
- **LX401** placeholder-code: comments standing in for elided code, stub markers.
- **LX402** swallowed-exception, **LX403** bare-except.

### Tooling

- `lintex check` with `--format pretty|full|concise|github|json`, `--staged`, `--changed`,
  `--select`/`--ignore`/`--enable`, `--fail-on`, inline `# lintex: ignore[CODE]` and
  `# lintex: skip-file`.
- Configuration in `pyproject.toml` `[tool.lintex]`, `.lintex.toml` or `.lintex.yaml`.
- Claude Code `PostToolUse` hook that feeds findings (with `why` and `fix`) back to the agent.
- Session ledger with `lintex report` and a Claude Code status line (`lintex statusline`).
- Git pre-commit hook (`lintex install-hook git`) and a `.pre-commit-hooks.yaml`.
- `python -m lintex.knowledge.sync` to regenerate the typeshed knowledge pack.

[Unreleased]: https://github.com/700799/lintex/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/700799/lintex/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/700799/lintex/releases/tag/v0.1.0
