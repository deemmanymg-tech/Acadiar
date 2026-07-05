# Acadiar Architecture

Acadiar is an evidence-first, fail-closed runtime. Every claim of completion must
be backed by replayable evidence, and every powerful capability is expressed as a
bounded, reversible, receipt-writing operation. Nothing acts on the outside world
by default.

## Organs

| Organ | Responsibility |
| --- | --- |
| **Aegis** | Fail-closed gate. Screens every plan for prompt injection, clone-authority, destructive actions, and external targeting before anything runs. |
| **Heart** | Claim verification. No completion claim without evidence; no claim verifies itself. Derives confidence from evidence strength only. |
| **Mnemos** | Evidence store and run-replay index. Persists evidence, records ordered run stages, and enables full replay. |
| **Argus** | Read-only repository surface mapper. Turns a claim + declared change into an affected surface with a risk zone. |
| **Oracle** | Planning gateway. Blocks injected directives, flags overclaims for revision, otherwise proceeds. Offline by contract. |
| **Daedalus** | Forge / repair / rollback. No repair without a test target and a reversible rollback route. |

## Runtime bodies

The `acadiar/runtime` package contains the control plane plus a family of
defensive "bodies" and "switches": the omni/anti/preemptive nullfields, the
external-perimeter defenses, the source-law compiler, the public sensing meshes
(public data only), and the ultra switches (omni-root reversal, null-seed
continuity, twin-seed airlock, axiom-seal genesis seed, and the quorum consensus
fuse). `run_control_plane(**flags)` wires them into one fail-closed activation
surface.

## Control flow

```
load config -> assert safety locks -> open evidence store -> ready
per run: scope -> argus_surface -> aegis gate
  SAFE  -> write receipt -> store evidence -> heartbeat -> RUNTIME_EVIDENCED
  BLOCK -> fail closed -> log residual risk (no receipt)
```

## Safety invariants

- SAFE_SIMULATION_ONLY, NO_EXTERNAL_ACTION, and no clone-root authority are held
  as locks and asserted at boot.
- Promotions are never irreversible; a promotion reversal is always available.
- External scanning is denied unless explicitly gated by operator approval and
  network approval, and even then remains a stub, never live network I/O.
