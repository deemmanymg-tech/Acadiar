"""Argus real-repo scanner.

Walks an actual directory tree (not declared surfaces), parses Python imports
via the ast module, builds an intra-repo dependency graph, maps test targets by
convention, and detects stale intra-package references. Read-only. Respects a
per-file size ceiling and skips common ignore dirs.
"""
from __future__ import annotations

import ast
import os
from dataclasses import dataclass, field

_IGNORE_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", ".mypy_cache", ".pytest_cache", "dist", "build"}


@dataclass
class ScanReport:
    root: str
    modules: list[str] = field(default_factory=list)
    test_targets: list[str] = field(default_factory=list)
    import_graph: dict = field(default_factory=dict)
    stale_references: list[str] = field(default_factory=list)
    files_scanned: int = 0
    bytes_scanned: int = 0

    @property
    def passed(self) -> bool:
        # A scan "passes" when it walked real files and found no stale refs.
        return self.files_scanned > 0 and not self.stale_references


def _module_name(root: str, path: str) -> str:
    rel = os.path.relpath(path, root)
    rel = rel[:-3] if rel.endswith(".py") else rel
    parts = [p for p in rel.split(os.sep) if p != "__init__"]
    return ".".join(parts)


def scan(root: str, max_bytes: int = 2_000_000) -> ScanReport:
    root = os.path.abspath(root)
    report = ScanReport(root=root)
    module_set: set[str] = set()
    py_files: list[str] = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _IGNORE_DIRS]
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            full = os.path.join(dirpath, fn)
            py_files.append(full)
            mod = _module_name(root, full)
            module_set.add(mod)
            if fn.startswith("test_") or dirpath.rstrip(os.sep).endswith("tests"):
                report.test_targets.append(mod)

    report.modules = sorted(module_set)

    for full in py_files:
        try:
            size = os.path.getsize(full)
            if size > max_bytes:
                continue
            with open(full, "r", encoding="utf-8") as fh:
                src = fh.read()
            report.files_scanned += 1
            report.bytes_scanned += size
            tree = ast.parse(src, filename=full)
        except (OSError, SyntaxError):
            continue

        mod = _module_name(root, full)
        imports: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name)
        report.import_graph[mod] = sorted(imports)

        # Stale intra-repo reference: an acadiar.* import that no module provides.
        top = report.modules
        for imp in imports:
            if imp.startswith("acadiar"):
                if not any(m == imp or m.startswith(imp + ".") or imp.startswith(m + ".") or imp == m for m in top):
                    report.stale_references.append(f"{mod} -> {imp}")

    return report
