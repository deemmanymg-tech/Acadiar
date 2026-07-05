# Acadiar Global Public Traffic Camera Mesh

## Runtime name

```text
ACADIAR GLOBAL PUBLIC TRAFFIC CAMERA MESH
```

## Purpose

Add lawful public-access traffic camera awareness to Acadiar's passive omni-source public observation layer.

This is a **country-by-country discovery and registry layer**. It tells Acadiar where and how to look for official public traffic/road-condition camera sources without scraping, tracking people, bypassing access controls, or assuming every country has a live public camera API.

## Hard boundary

```text
public_access_only: true
read_only: true
cache_first: true
rate_limited: true
no_face_recognition: true
no_license_plate_recognition: true
no_individual_tracking: true
no_private_camera_access: true
no_credential_bypass: true
no_bulk_scraping: true
```

## Global source families

```text
official_transport_agency_camera_feeds
national_access_points_and_DATEX_II
511_traveller_information_services
city_and_regional_open_data_portals
road_operator_public_cameras
public_webcam_directories_only_when_terms_allow
```

## Why it works

Public traffic camera access is fragmented by country, region, state/province, and city. The strongest safe approach is not one global scraper; it is a registry that routes each country to its lawful public source family.

Examples:

- Europe: National Access Points and DATEX II traffic/travel information exchanges.
- United States and Canada: state/province 511 systems, public DOT portals, city open-data datasets.
- United Kingdom: national highways, local authorities, open transport data portals.
- Singapore: Land Transport Authority open transport data patterns.
- Australia/New Zealand: state/national transport agency public traffic camera pages.
- Other countries: official transport ministry, regional road authority, or city open-data discovery first.

## Country coverage

The runtime maps all ISO 3166-1 alpha-2 country codes through `WORLD_COUNTRY_CODES` and creates a `CountryTrafficCameraPlan` for each.

Each country gets:

```text
country_code
source_family
discovery_pattern
access_mode
allowed_use
forbidden_use
confidence_0_100
notes
```

## Allowed use

```text
traffic flow awareness
road/weather context
incident verification at aggregate level
public camera availability mapping
source attribution and terms tracking
```

## Forbidden use

```text
face recognition
license plate recognition
individual tracking
private camera access
credential bypass
bulk scraping
law-enforcement targeting
```

## Runtime command

```bash
python -m acadiar.runtime.control_plane \
  --fixture toy_repo_claim \
  --activate-public-traffic-camera-mesh \
  --operator-gate
```

## Core law

```text
Acadiar may map public traffic camera sources.
Acadiar may use them only as lawful, aggregate, read-only road-condition context.
Acadiar may not identify people, identify plates, track individuals/vehicles, access private cameras, bypass credentials, or scrape against terms.
```
