# Acadiar Public Satellite Coverage Mesh

## Runtime name

```text
ACADIAR PUBLIC SATELLITE COVERAGE MESH
```

## Purpose

Give Acadiar a safe public-satellite data connector map for global observation, verification, and coverage planning.

This is **data-only**. It does not command satellites.

## Hard boundary

```text
satellite_command_control: false
rf_transmission: false
tasking_satellites: false
private_feed_access: false
credential_bypass: false
public_data_only: true
```

## Why it works

Acadiar can connect to public satellite data because major public institutions expose open web services, APIs, imagery viewers, catalogs, and orbital-element feeds:

- NASA GIBS / Worldview: global imagery services and daily/near-real-time products.
- NASA Earthdata: open Earth observation data gateway.
- Copernicus Sentinel / Data Space: free/open Sentinel mission data and APIs.
- NOAA GOES: public real-time/latest geostationary weather imagery for the Western Hemisphere.
- NOAA GMGSI: geostationary ring mosaic from GOES, Meteosat, and Himawari sources.
- EUMETSAT: Meteosat and multimission geostationary ring products.
- JMA Himawari: public Asia-Pacific geostationary imagery.
- CelesTrak: public orbital-element catalogs for satellite position/coverage awareness.
- USGS/NASA Landsat: long-running global land imaging archive.

## Most global stack

```text
NASA_GIBS
+ NASA_EARTHDATA
+ COPERNICUS_SENTINEL
+ NOAA_GMGSI
+ NOAA_GOES
+ EUMETSAT_GEORING
+ JMA_HIMAWARI
+ CELESTRAK_GP
+ USGS_NASA_LANDSAT
```

## Coverage layers

```text
global_imagery_backbone:
  NASA_GIBS, NASA_EARTHDATA

global_multispectral_archive:
  COPERNICUS_SENTINEL, USGS_NASA_LANDSAT

near_real_time_geostationary_ring_60n_60s:
  NOAA_GMGSI, NOAA_GOES, EUMETSAT_GEORING, JMA_HIMAWARI

orbital_awareness:
  CELESTRAK_GP
```

## Gaps

```text
polar_geostationary_gap:
  Geostationary ring products are strongest from about 60N to 60S.
  Fill polar coverage with polar-orbiting data from NASA/Copernicus/NOAA archives.

real_time_limit:
  Public data is near-real-time/latest imagery, not command-grade operational control.

credential_limit:
  Some public archives or APIs require free accounts/API keys for download or high-volume access.
```

## Control plane

```bash
python -m acadiar.runtime.control_plane \
  --fixture toy_repo_claim \
  --activate-public-satellite-mesh \
  --operator-gate
```

## Core law

```text
Acadiar may observe public satellite data.
Acadiar may verify coverage and cache metadata.
Acadiar may not command, task, steer, transmit to, or control satellites.
```
