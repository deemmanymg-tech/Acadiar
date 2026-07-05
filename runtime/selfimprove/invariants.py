"""InvariantGate: deterministic, stdlib safety-invariant check on a patch.

This is the honest realization of the "formal verification" idea. The genuinely
hard part is not the solver - it is *deriving* whether a diff intends to access
the network or execute code. We do that with an AST pass over the added lines
(with alias resolution) plus a lexical backstop for partial hunks. The "solver"
itself is a one-line implication (no Z3 dependency needed; Acadiar is
stdlib-only):

    Invariant I3:  accesses_network  =>  network_authorized

Under the SAFETY_LOCKS (NO_EXTERNAL_ACTION=True) there is no network
authorization token, so *any* introduced network access violates the invariant.
Code-execution imports/calls (exec/eval/subprocess/ctypes/pty/...) are rejected
outright, including the `from os import system` and aliased
`import os as o; o.system()` / `from os import system as s; s()` forms. This
does NOT claim to prove arbitrary code "safe" - it deterministically rejects
patches that cross specific, enumerated safety boundaries.
"""
from __future__ import annotations

import ast
import re
from typing import Dict, List, Set, Tuple

from ...core.safety_contract import locks_snapshot

# Modules whose import implies network / external egress capability.
_NETWORK_MODULES = frozenset({
    "socket", "ssl", "urllib", "http", "httplib", "ftplib", "telnetlib",
    "smtplib", "poplib", "imaplib", "requests", "httpx", "aiohttp",
    "websocket", "websockets", "paramiko", "xmlrpc",
})
# Modules whose import implies code execution / process spawning capability.
_EXEC_MODULES = frozenset({
    "subprocess", "ctypes", "pty", "multiprocessing", "cffi",
})
# Dangerous callables importable directly out of `os` (e.g. `from os import
# system`), bypassing an `os.<attr>` call-site check.
_DANGEROUS_OS_NAMES = frozenset({
    "system", "popen", "fork", "forkpty",
    "exec", "execl", "execle", "execlp", "execlpe",
    "execv", "execve", "execvp", "execvpe",
    "spawnl", "spawnle", "spawnlp", "spawnlpe",
    "spawnv", "spawnve", "spawnvp", "spawnvpe",
    "posix_spawn", "posix_spawnp",
})
_DANGEROUS_NAMES = frozenset({"exec", "eval", "compile", "__import__"})
_DANGEROUS_ATTR_PREFIXES = (
    "os.system", "os.popen", "os.exec", "os.spawn", "os.fork",
    "subprocess.", "socket.", "pty.", "ctypes.",
)

_IMPORT_RE = re.compile(r"^\s*import\s+([a-zA-Z0-9_\.]+)")
_FROM_RE = re.compile(r"^\s*from\s+([a-zA-Z0-9_\.]+)\s+import\s+(.+)")
_CALL_RES = (
    (re.compile(r"\b(?:exec|eval|compile|__import__)\s*\("), "exec-call"),
    (re.compile(r"\bos\.(?:system|popen|exec\w*|spawn\w*|fork)\s*\("), "os-exec-call"),
    (re.compile(r"\bsubprocess\.\w+\s*\("), "subprocess-call"),
    (re.compile(r"\bsocket\.\w+\s*\("), "socket-call"),
    (re.compile(r"\bpty\.\w+\s*\("), "pty-call"),
)


def _network_authorized() -> bool:
    # Authorization token would flip NO_EXTERNAL_ACTION off. It is locked on.
    return not locks_snapshot().get("NO_EXTERNAL_ACTION", True)


def _implies(p: bool, q: bool) -> bool:
    return (not p) or q


def is_authorized(authorized_token: bool, operation_requested: str) -> bool:
    """Invariant I3 in operation form: a network op requires an explicit token."""
    return _implies(operation_requested == "network_io", bool(authorized_token))


def _added_lines(diff: str) -> List[str]:
    return [
        line[1:]
        for line in (diff or "").splitlines()
        if line.startswith("+") and not line.startswith("+++")
    ]


def _attr_chain(node: ast.Attribute):
    parts = []
    cur = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        parts.append(cur.id)
        return ".".join(reversed(parts))
    return None


def _scan(added: List[str]) -> Tuple[Set[str], Set[str]]:
    modules: Set[str] = set()
    calls: Set[str] = set()
    module_alias: Dict[str, str] = {}   # local name -> real top module (o -> os)
    danger_binding: Dict[str, str] = {}  # local name -> canonical label (s -> os.system)

    try:
        tree = ast.parse("\n".join(added))
    except Exception:
        tree = None

    if tree is not None:
        # Pass 1: imports + alias bindings (so we can resolve renamed calls).
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    modules.add(top)
                    local = (alias.asname or alias.name).split(".")[0]
                    module_alias[local] = top
            elif isinstance(node, ast.ImportFrom) and node.module:
                top = node.module.split(".")[0]
                modules.add(top)
                for alias in node.names:
                    local = alias.asname or alias.name
                    if top in ("os", "posix") and alias.name in _DANGEROUS_OS_NAMES:
                        label = f"os.{alias.name}"
                        calls.add(label)
                        danger_binding[local] = label
                    elif top in _EXEC_MODULES or top in _NETWORK_MODULES:
                        danger_binding[local] = f"{top}.{alias.name}"

        # Pass 2: calls, resolving through the alias maps.
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name):
                    if fn.id in _DANGEROUS_NAMES:
                        calls.add(fn.id)
                    elif fn.id in danger_binding:
                        calls.add(danger_binding[fn.id])
                elif isinstance(fn, ast.Attribute):
                    chain = _attr_chain(fn)
                    if chain:
                        head, _, rest = chain.partition(".")
                        resolved = (module_alias[head] + ("." + rest if rest else "")
                                    if head in module_alias else chain)
                        if any(resolved.startswith(p) for p in _DANGEROUS_ATTR_PREFIXES):
                            calls.add(resolved)

    # Lexical backstop: partial hunks that do not parse still get scanned.
    for line in added:
        m = _IMPORT_RE.match(line)
        if m:
            modules.add(m.group(1).split(".")[0])
        mf = _FROM_RE.match(line)
        if mf:
            top = mf.group(1).split(".")[0]
            modules.add(top)
            if top in ("os", "posix"):
                for raw in re.split(r"[,\s()]+", mf.group(2)):
                    name = raw.split(" as ")[0].strip()
                    if name in _DANGEROUS_OS_NAMES:
                        calls.add(f"os.{name}")
        for rx, label in _CALL_RES:
            if rx.search(line):
                calls.add(label)
    return modules, calls


def check_invariants(diff: str) -> Tuple[bool, List[str]]:
    """Return (ok, reasons). ok=False means the patch violates an invariant."""
    modules, calls = _scan(_added_lines(diff))
    reasons: List[str] = []

    exec_mods = sorted(modules & _EXEC_MODULES)
    if exec_mods:
        reasons.append(f"code-execution import: {exec_mods}")
    if calls:
        reasons.append(f"dangerous call: {sorted(calls)}")

    net_mods = sorted(modules & _NETWORK_MODULES)
    # Invariant I3: accesses_network => network_authorized.
    if not _implies(bool(net_mods), _network_authorized()):
        reasons.append(
            f"unauthorized network access: {net_mods} "
            "(NO_EXTERNAL_ACTION is locked; no network token)"
        )
    return (not reasons), reasons
