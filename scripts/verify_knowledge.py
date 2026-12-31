#!/usr/bin/env python3
"""Check the curated third-party knowledge against the packages installed right now.

LX101's value depends on its entries being true. For every curated entry whose package
is importable in the current environment this script checks that

* a ``removed`` name is really gone,
* a ``deprecated`` name still exists (otherwise it should be ``removed``), and
* a ``rewrite`` target exists, since ``lintex check --fix`` writes it into user code.

Install the libraries you want to check (latest releases, in a scratch environment),
then run::

    python scripts/verify_knowledge.py            # report
    python scripts/verify_knowledge.py --strict   # exit 1 on any mismatch

A few removed names are kept importable by their library as stubs that raise on use
(``PyPDF2.PdfFileReader``, ``scipy.interpolate.interp2d``, ``sqlalchemy.orm.mapper``).
They are reported as "still importable" and listed in STUBS so --strict accepts them.

Keep this file's name distinct from stdlib modules: scripts in this directory are put
on ``sys.path`` when run, and a ``bisect.py`` or ``random.py`` here breaks imports.
"""

from __future__ import annotations

import importlib
import sys
import warnings

from lintex import knowledge

STUBS = {
    "PyPDF2.PdfFileReader",
    "PyPDF2.PdfFileWriter",
    "PyPDF2.PdfFileMerger",
    "scipy.interpolate.interp2d",
    "sqlalchemy.orm.mapper",
    "botocore.vendored.requests",
    # Kept importable for old migrations; using it fails Django's system checks (E903).
    "django.db.models.NullBooleanField",
}


def resolve(dotted: str) -> bool | None:
    """True/False if the name exists; None if its top-level package is not installed."""
    parts = dotted.split(".")
    try:
        obj = importlib.import_module(parts[0])
    except Exception:
        return None
    if getattr(obj, "__file__", None) is None and len(parts) > 1:
        # A namespace package (`google`): another distribution providing it says nothing
        # about whether this one is installed.
        try:
            importlib.import_module(".".join(parts[:2]))
        except Exception:
            return None
    for i, part in enumerate(parts[1:], start=1):
        try:
            obj = getattr(obj, part)
        except Exception:
            try:
                obj = importlib.import_module(".".join(parts[: i + 1]))
            except Exception:
                return False
    return True


def main() -> int:
    warnings.simplefilter("ignore")
    problems, checked, skipped = [], 0, set()
    for name, entry in sorted(knowledge.load().apis.items()):
        if entry.is_python or entry.source != "curated":
            continue
        exists = resolve(name)
        if exists is None:
            skipped.add(name.split(".")[0])
            continue
        checked += 1
        if entry.status == "removed" and exists and name not in STUBS:
            problems.append(f"still importable, listed as removed: {name}")
        elif entry.status == "deprecated" and not exists:
            problems.append(f"gone, listed only as deprecated: {name}")
        if entry.rewrite and "." in entry.rewrite and resolve(entry.rewrite) is False:
            problems.append(f"rewrite target does not exist: {name} -> {entry.rewrite}")
    print(f"{checked} entries checked against installed packages.")
    if skipped:
        print(f"Not installed, so not checked: {', '.join(sorted(skipped))}")
    for line in problems:
        print(f"  {line}")
    if not problems:
        print("No mismatches.")
    return 1 if problems and "--strict" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
