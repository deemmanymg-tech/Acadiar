#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import pathlib
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def run() -> int:
    failures = []
    count = 0
    for p in sorted(pathlib.Path("tests").glob("test_*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p)
        mod = importlib.util.module_from_spec(spec)
        try:
            assert spec.loader is not None
            spec.loader.exec_module(mod)
            for name in dir(mod):
                if name.startswith("test_"):
                    fn = getattr(mod, name)
                    count += 1
                    try:
                        if fn.__code__.co_argcount == 1 and fn.__code__.co_varnames[0] == "tmp_path":
                            with tempfile.TemporaryDirectory() as d:
                                fn(Path(d))
                        else:
                            fn()
                        print(f"PASS {p.name}::{name}")
                    except Exception as exc:  # pragma: no cover - diagnostic path
                        failures.append((p.name, name, traceback.format_exc()))
                        print(f"FAIL {p.name}::{name}: {exc}")
        except Exception as exc:  # pragma: no cover - diagnostic path
            failures.append((p.name, "IMPORT", traceback.format_exc()))
            print(f"FAIL {p.name}::IMPORT: {exc}")
    print("\nSUMMARY", "PASS" if not failures else "FAIL", "tests=", count, "failures=", len(failures))
    if failures:
        for failure in failures:
            print("\n".join(failure))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
