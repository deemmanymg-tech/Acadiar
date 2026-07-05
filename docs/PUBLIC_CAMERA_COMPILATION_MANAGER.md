# Acadiar Absolute Public Camera Compilation Manager

## Runtime name

```text
ACADIAR ABSOLUTE PUBLIC CAMERA COMPILATION MANAGER
```

## Purpose

Build the largest safe compilation layer for public camera source plans and individual public-camera records.

This layer gives Acadiar registry-level management over individual public camera records:

```text
camera_id
country_code
source_family
public_url
owner_type
access_mode
terms_status
status
trust_score_0_100
allowed_operations
forbidden_operations
last_checked
record_hash
```

## Meaning of “absolute access”

In Acadiar, “absolute access” means:

```text
exhaustive public-source discovery coverage
+ per-camera registry governance
+ terms-aware metadata management
+ cache-first aggregate event scheduling
```

It does **not** mean unrestricted access or control.

## Hard boundary

```text
physical_camera_control: false
pan_tilt_zoom_control: false
settings_control: false
private_camera_access: false
credential_bypass: false
bulk_scraping: false
face_recognition: false
license_plate_recognition: false
individual_tracking: false
vehicle_tracking: false
aggregate_events_only: true
```

## Exponential powers granted safely

```text
global_public_camera_source_family_discovery
per_country_registry_generation
per_camera_metadata_governance
terms_status_tracking
trust_score_assignment
cache_first_poll_scheduling
stale_feed_quarantine
aggregate_event_permissioning
source_attribution_receipts
no_identity_firewall_binding
```

## Explicit non-powers

```text
camera_control
pan_tilt_zoom
settings_changes
private_camera_access
credential_bypass
bulk_scraping
face_recognition
license_plate_recognition
tracking_individuals_or_vehicles
```

## Individual camera management

Allowed registry operations:

```text
register_public_source_metadata
check_source_freshness_when_terms_allow
schedule_cache_first_poll
extract_aggregate_road_condition_features
write_attribution_receipt
quarantine_stale_or_terms_unknown_record
```

Forbidden physical/surveillance operations:

```text
control_camera
pan_tilt_zoom
change_camera_settings
access_private_camera
credential_bypass
bulk_scrape_images
face_recognition
license_plate_recognition
individual_or_vehicle_tracking
```

## Control plane

```bash
python -m acadiar.runtime.control_plane \
  --fixture toy_repo_claim \
  --activate-public-camera-compilation \
  --operator-gate
```

## Core law

```text
Manage records, not physical cameras.
Access public metadata and aggregate road-condition events, not identities.
Absolute means exhaustive lawful registry coverage, not unrestricted control.
```
