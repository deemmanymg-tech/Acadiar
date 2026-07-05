# Acadiar Ultra-Fast System Index

**Last Updated**: 2026-07-04 21:48:00 UTC  
**System Version**: Enhanced Edition v2.0  
**Maintenance Status**: Active

---

## IMPORTANT: Update This Index When Changing Files

**Rules for Index Updates:**
1. **ANY file change** requires updating this index
2. Update the `last_modified` timestamp
3. Update file descriptions if functionality changes
4. Add new files to appropriate sections
5. Update dependency relationships if changed
6. Increment version number for breaking changes
7. Document any breaking changes in the changelog section

---

## Quick Reference

### File Statistics
- **Total Files**: 256
- **Python Files**: 204
- **Configuration Files**: 12
- **Documentation Files**: 8
- **Test Files**: 32

### Critical Files (Must Update Index When Changed)
- ⚠️ `acadiar/runtime/main.py` - Main entry point
- ⚠️ `acadiar/runtime/hybrid_data_manager.py` - Core data management
- ⚠️ `acadiar/runtime/advanced_analytics.py` - Analytics engine
- ⚠️ `acadiar/runtime/ultra_fast_api.py` - API server
- ⚠️ `acadiar/runtime/sportmicro_websocket.py` - WebSocket client
- ⚠️ `Dockerfile` - Container configuration
- ⚠️ `docker-compose.yml` - Orchestration configuration
- ⚠️ `.env.example` - Environment template

---

## System Architecture Overview

```
acadiar/
├── Core System (acadiar/)
│   ├── runtime/           # Main execution logic
│   ├── aegis/            # Safety and security
│   ├── core/             # Core types and config
│   ├── heart/            # Claims and verification
│   ├── oracle/           # Model gateway
│   ├── mnemos/           # Evidence storage
│   └── argus/            # Repository scanning
├── Configuration/       # System configuration
├── Documentation/        # All documentation
├── Tests/               # Test suites
└── Deployment/          # Docker and deployment
```

---

## File Index by Category

## 1. Core Runtime Files

### Main Entry Points

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `__main__.py` | CLI entry point | runtime/control_plane | 2026-07-04 | HIGH |
| `acadiar/__main__.py` | Package entry point | runtime/control_plane | 2026-07-04 | HIGH |
| `acadiar/runtime/main.py` | Enhanced system entry point | hybrid_data_manager, ultra_fast_api | 2026-07-04 21:30 | CRITICAL |

### Data Management

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/runtime/hybrid_data_manager.py` | Hybrid data orchestration | sportmicro_websocket, advanced_analytics, aegis | 2026-07-04 21:30 | CRITICAL |
| `acadiar/runtime/sportmicro_websocket.py` | WebSocket client | websockets, core/types | 2026-07-04 21:30 | CRITICAL |
| `acadiar/runtime/advanced_analytics.py` | Analytics engine | statistics, hybrid_data_manager | 2026-07-04 21:30 | CRITICAL |
| `acadiar/runtime/ultra_fast_api.py` | REST API server | hybrid_data_manager, core/safety | 2026-07-04 21:30 | CRITICAL |

### Original Acadiar Runtime

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/runtime/control_plane.py` | Original control plane | heart, oracle, mnemos | 2026-07-02 | MEDIUM |
| `acadiar/runtime/aizen_hollow_runtime.py` | Runtime implementation | core, heart | 2026-07-02 | MEDIUM |
| `acadiar/runtime/atomic_bridge.py` | Atomic operations | core | 2026-07-02 | LOW |
| `acadiar/runtime/authority_confusion.py` | Authority management | core | 2026-07-02 | LOW |
| `acadiar/runtime/axiom_seed.py` | Axiom seeding | core | 2026-07-02 | LOW |
| `acadiar/runtime/combo_memory.py` | Memory management | core | 2026-07-02 | LOW |
| `acadiar/runtime/consensus_fuse.py` | Consensus mechanism | core | 2026-07-02 | LOW |
| `acadiar/runtime/deep_audit.py` | Deep auditing | core, mnemos | 2026-07-02 | LOW |
| `acadiar/runtime/emergency_countermeasure.py` | Emergency procedures | core | 2026-07-02 | LOW |
| `acadiar/runtime/external_first_defense.py` | External defense | core | 2026-07-02 | LOW |
| `acadiar/runtime/external_null_beam.py` | Null protection | core | 2026-07-02 | LOW |
| `acadiar/runtime/maturity.py` | Maturity assessment | core | 2026-07-02 | LOW |
| `acadiar/runtime/null_seed.py` | Null seed handling | core | 2026-07-02 | LOW |
| `acadiar/runtime/omni_camera_event_horizon.py` | Event horizon monitoring | core | 2026-07-02 | LOW |
| `acadiar/runtime/omni_nullfield_body.py` | Null field management | core | 2026-07-02 | LOW |

## 2. Safety and Security Files (Aegis)

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/aegis/__init__.py` | Aegis package init | All aegis modules | 2026-07-02 | MEDIUM |
| `acadiar/aegis/gate.py` | Gate implementation | core/types | 2026-07-02 | HIGH |
| `acadiar/aegis/external_read_gate.py` | External read gate | core/types | 2026-07-04 21:30 | CRITICAL |
| `acadiar/aegis/permissions.py` | Permission management | core/types | 2026-07-02 | MEDIUM |
| `acadiar/aegis/prompt_injection.py` | Prompt injection protection | core/types | 2026-07-02 | MEDIUM |
| `acadiar/aegis/protected_actions.py` | Protected actions definition | core/types | 2026-07-02 | MEDIUM |
| `acadiar/aegis/sandbox_boundary.py` | Sandbox boundary enforcement | core/types | 2026-07-02 | MEDIUM |
| `acadiar/aegis/operator_betting_action_lock.py` | Betting action lock | core/types | 2026-07-02 | HIGH |

## 3. Core System Files

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/core/__init__.py` | Core package init | - | 2026-07-02 | LOW |
| `acadiar/core/config.py` | Configuration management | - | 2026-07-02 | MEDIUM |
| `acadiar/core/invariants.py` | System invariants | - | 2026-07-02 | MEDIUM |
| `acadiar/core/safety_contract.py` | Safety contract definition | types | 2026-07-02 | HIGH |
| `acadiar/core/types.py` | Core type definitions | - | 2026-07-02 | HIGH |

## 4. Heart Module (Claims and Verification)

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/heart/__init__.py` | Heart package init | All heart modules | 2026-07-02 | MEDIUM |
| `acadiar/heart/claims.py` | Claims definition | core/types | 2026-07-02 | HIGH |
| `acadiar/heart/continuity_core.py` | Continuity management | core/types | 2026-07-02 | MEDIUM |
| `acadiar/heart/status.py` | Status tracking | core/types | 2026-07-02 | MEDIUM |

## 5. Oracle Module (Model Gateway)

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/oracle/__init__.py` | Oracle package init | All oracle modules | 2026-07-02 | MEDIUM |
| `acadiar/oracle/critic.py` | Model critic | core/types | 2026-07-02 | LOW |
| `acadiar/oracle/demo.py` | Demo implementation | core/types | 2026-07-02 | LOW |
| `acadiar/oracle/model_gateway.py` | Model gateway | core/types | 2026-07-02 | HIGH |
| `acadiar/oracle/orchestrator.py` | Orchestration logic | core/types | 2026-07-02 | MEDIUM |
| `acadiar/oracle/planner.py` | Planning logic | core/types | 2026-07-02 | LOW |
| `acadiar/oracle/transport.py` | Data transport | core/types | 2026-07-02 | MEDIUM |
| `acadiar/oracle/verifier.py` | Verification logic | core/types | 2026-07-02 | LOW |

## 6. Mnemos Module (Evidence Storage)

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/mnemos/__init__.py` | Mnemos package init | All mnemos modules | 2026-07-02 | MEDIUM |
| `acadiar/mnemos/evidence_store.py` | Evidence storage | core/types | 2026-07-02 | MEDIUM |
| `acadiar/mnemos/reversal_receipt.py` | Reversal receipts | core/types | 2026-07-02 | LOW |
| `acadiar/mnemos/store.py` | Data store implementation | core/types | 2026-07-02 | HIGH |

## 7. Argus Module (Repository Scanning)

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/argus/__init__.py` | Argus package init | All argus modules | 2026-07-02 | MEDIUM |
| `acadiar/argus/repo_map.py` | Repository mapping | core/types | 2026-07-02 | LOW |
| `acadiar/argus/scanner.py` | Repository scanner | core/types | 2026-07-02 | HIGH |

## 8. Odds and Sports Data

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `acadiar/runtime/odds.py` | Original odds implementation | aegis, core | 2026-07-04 | MEDIUM |

## 9. Configuration Files

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `.env.example` | Environment template | - | 2026-07-04 21:30 | CRITICAL |
| `Dockerfile` | Container definition | - | 2026-07-04 21:30 | CRITICAL |
| `docker-compose.yml` | Container orchestration | Dockerfile | 2026-07-04 21:30 | CRITICAL |
| `pyproject.toml` | Python project configuration | - | 2026-07-02 | MEDIUM |
| `requirements-ultra.txt` | Enhanced dependencies | - | 2026-07-04 21:30 | HIGH |
| `Makefile` | Build automation | - | 2026-07-02 | LOW |

## 10. Documentation Files

| File | Purpose | Dependencies | Last Modified | Priority |
|------|---------|--------------|---------------|----------|
| `README.md` | Main system documentation | - | 2026-07-04 21:30 | HIGH |
| `ACADIAR_MANUAL.md` | Complete user manual | - | 2026-07-04 21:32 | CRITICAL |
| `ULTRA_FAST_DEPLOYMENT.md` | Deployment guide | - | 2026-07-04 21:30 | HIGH |
| `IMPLEMENTATION_SUMMARY.md` | Implementation details | - | 2026-07-04 21:30 | HIGH |
| `CHANGELOG.md` | Version history | - | 2026-07-02 | MEDIUM |
| `COMPILE_REPORT.md` | Compilation report | - | 2026-07-02 | LOW |
| `CORE_AXIOMS.md` | System axioms | - | 2026-07-02 | MEDIUM |
| `EXECUTION_POLICY.md` | Execution policies | - | 2026-07-02 | MEDIUM |
| `SECURITY.md` | Security guidelines | - | 2026-07-02 | HIGH |
| `CONTRIBUTING.md` | Contribution guidelines | - | 2026-07-02 | LOW |
| `LICENSE` | License information | - | 2026-07-02 | MEDIUM |
| `SYSTEM_INDEX.md` | This file | - | 2026-07-04 21:32 | CRITICAL |

## 11. Test Files

### Test Suite Structure

| Directory/File | Purpose | Dependencies | Last Modified | Priority |
|----------------|---------|--------------|---------------|----------|
| `tests/` | All test suites | - | 2026-07-02 | MEDIUM |
| `tests/test_odds_feed_adapter.py` | Odds adapter tests | runtime/odds, aegis | 2026-07-04 | HIGH |

---

## Dependency Graph

### Critical Dependencies

```
main.py (CRITICAL)
├── hybrid_data_manager.py (CRITICAL)
│   ├── sportmicro_websocket.py (CRITICAL)
│   │   └── websockets (external)
│   ├── advanced_analytics.py (CRITICAL)
│   │   └── statistics (stdlib)
│   └── aegis/external_read_gate.py (CRITICAL)
│       └── core/types.py (HIGH)
└── ultra_fast_api.py (CRITICAL)
    └── hybrid_data_manager.py (CRITICAL)
```

### Original Acadiar Dependencies

```
control_plane.py (MEDIUM)
├── heart/claims.py (HIGH)
├── oracle/model_gateway.py (HIGH)
└── mnemos/store.py (HIGH)
```

---

## File Change Tracking

### Recent Changes (2026-07-04)

| Time (UTC) | File | Change Type | Description |
|------------|------|-------------|-------------|
| 21:48 | acadiar/runtime/advanced_analytics.py | FIX | Fixed circular import by moving dataclasses |
| 21:48 | acadiar/runtime/hybrid_data_manager.py | FIX | Fixed import order to prevent circular dependency |
| 21:48 | SYSTEM_INDEX.md | UPDATE | Updated timestamp after circular import fixes |
| 21:45 | acadiar/runtime/sportmicro_websocket.py | FIX | Fixed import error (SafetyCheck -> SafetyVerdict) |
| 21:45 | SYSTEM_INDEX.md | UPDATE | Updated timestamp after fix |
| 21:39 | SYSTEM_INDEX.md | UPDATE | Final timestamp update before packaging |
| 21:38 | SYSTEM_INDEX.md | UPDATE | Updated timestamp after manual addition |
| 21:38 | ACADIAR_MANUAL.md | UPDATE | Added system maintenance reference in introduction |
| 21:35 | SYSTEM_INDEX.md | UPDATE | Updated timestamp after manual changes |
| 21:35 | ACADIAR_MANUAL.md | UPDATE | Added System Index Maintenance section |
| 21:32 | SYSTEM_INDEX.md | CREATE | Initial system index creation |
| 21:32 | ACADIAR_MANUAL.md | UPDATE | Added comprehensive analytics analysis |
| 21:30 | acadiar/runtime/main.py | UPDATE | Enhanced for 3,222 credit budget |
| 21:30 | acadiar/runtime/hybrid_data_manager.py | UPDATE | Enhanced polling and analytics integration |
| 21:30 | acadiar/runtime/advanced_analytics.py | CREATE | New analytics engine |
| 21:30 | acadiar/runtime/ultra_fast_api.py | UPDATE | Added analytics endpoints |
| 21:30 | acadiar/runtime/sportmicro_websocket.py | CREATE | WebSocket client implementation |
| 21:30 | Dockerfile | UPDATE | Enhanced configuration |
| 21:30 | docker-compose.yml | UPDATE | Enhanced environment variables |
| 21:30 | .env.example | UPDATE | Enhanced budget configuration |
| 21:30 | requirements-ultra.txt | CREATE | Enhanced dependencies |
| 21:30 | README.md | UPDATE | Enhanced edition documentation |
| 21:30 | ULTRA_FAST_DEPLOYMENT.md | UPDATE | Enhanced deployment guide |
| 21:30 | IMPLEMENTATION_SUMMARY.md | UPDATE | Enhanced capabilities summary |

---

## Version History

### v2.0 Enhanced Edition (2026-07-04)
- Added enhanced analytics engine
- Implemented WebSocket client
- Added advanced API endpoints
- Enhanced credit budget to 3,222
- Added comprehensive manual
- Created system index

### v1.0 Initial Release (2026-07-02)
- Original Acadiar v16.73 base system
- Basic odds feed adapter
- Core safety and security modules
- Docker deployment capability

---

## Maintenance Checklist

### When Adding New Files
- [ ] Add file to appropriate section in this index
- [ ] Document dependencies
- [ ] Set appropriate priority level
- [ ] Update dependency graph if needed
- [ ] Add to file statistics
- [ ] Update this timestamp

### When Modifying Existing Files
- [ ] Update `last_modified` timestamp
- [ ] Update description if functionality changes
- [ ] Update dependencies if changed
- [ ] Adjust priority level if needed
- [ ] Document breaking changes in changelog
- [ ] Update this timestamp

### When Removing Files
- [ ] Mark file as deprecated in index
- [ ] Update dependency graph
- [ ] Document removal reason
- [ ] Update file statistics
- [ ] Update this timestamp

---

## Breaking Changes Log

### v2.0 Breaking Changes
- **Credit Budget**: Changed from 1,000 to 3,222 credits
- **Polling Interval**: Changed from 5 minutes to 1 minute
- **API Endpoints**: Added new analytics endpoints
- **Dependencies**: Added websockets package requirement
- **Configuration**: New environment variables required

---

## Contact and Support

For questions about this index or system architecture:
- Review the comprehensive manual: `ACADIAR_MANUAL.md`
- Check deployment guide: `ULTRA_FAST_DEPLOYMENT.md`
- Review implementation details: `IMPLEMENTATION_SUMMARY.md`

---

## Index Maintenance

**Next Review Date**: 2026-07-11  
**Responsible Party**: System Administrator  
**Review Frequency**: Weekly  
**Update Trigger**: Any file modification

---

*This index must be updated whenever any file in the system is modified, added, or removed. Failure to maintain this index may result in system confusion and deployment issues.*
