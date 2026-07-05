from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.evidence_store import EvidenceStore


PUBLIC_TRAFFIC_CAMERA_MESH_BLUEPRINT = {
    "name": "ACADIAR GLOBAL PUBLIC TRAFFIC CAMERA MESH",
    "class": "public_read_only_traffic_camera_discovery_and_registry_layer",
    "purpose": "Map public-access traffic camera and road-condition camera sources country-by-country without scraping, tracking people, or bypassing access controls.",
    "core_boundary": "Public cameras are for lawful traffic/weather/road-condition awareness only. No face recognition, license plate recognition, identity tracking, private camera access, credential bypass, or bulk scraping.",
    "global_source_families": [
        "official_transport_agency_camera_feeds",
        "national_access_points_and_DATEX_II",
        "511_traveller_information_services",
        "city_and_regional_open_data_portals",
        "road_operator_public_cameras",
        "public_webcam_directories_only_when_terms_allow",
    ],
}


# ISO 3166-1 alpha-2 country codes plus common territories represented in the
# public ISO set. The mesh uses this as a country-by-country routing surface.
WORLD_COUNTRY_CODES = [
    "AD", "AE", "AF", "AG", "AI", "AL", "AM", "AO", "AQ", "AR", "AS", "AT", "AU", "AW", "AX", "AZ",
    "BA", "BB", "BD", "BE", "BF", "BG", "BH", "BI", "BJ", "BL", "BM", "BN", "BO", "BQ", "BR", "BS", "BT", "BV", "BW", "BY", "BZ",
    "CA", "CC", "CD", "CF", "CG", "CH", "CI", "CK", "CL", "CM", "CN", "CO", "CR", "CU", "CV", "CW", "CX", "CY", "CZ",
    "DE", "DJ", "DK", "DM", "DO", "DZ", "EC", "EE", "EG", "EH", "ER", "ES", "ET", "FI", "FJ", "FK", "FM", "FO", "FR",
    "GA", "GB", "GD", "GE", "GF", "GG", "GH", "GI", "GL", "GM", "GN", "GP", "GQ", "GR", "GS", "GT", "GU", "GW", "GY",
    "HK", "HM", "HN", "HR", "HT", "HU", "ID", "IE", "IL", "IM", "IN", "IO", "IQ", "IR", "IS", "IT", "JE", "JM", "JO", "JP",
    "KE", "KG", "KH", "KI", "KM", "KN", "KP", "KR", "KW", "KY", "KZ", "LA", "LB", "LC", "LI", "LK", "LR", "LS", "LT", "LU", "LV", "LY",
    "MA", "MC", "MD", "ME", "MF", "MG", "MH", "MK", "ML", "MM", "MN", "MO", "MP", "MQ", "MR", "MS", "MT", "MU", "MV", "MW", "MX", "MY", "MZ",
    "NA", "NC", "NE", "NF", "NG", "NI", "NL", "NO", "NP", "NR", "NU", "NZ", "OM", "PA", "PE", "PF", "PG", "PH", "PK", "PL", "PM", "PN", "PR", "PS", "PT", "PW", "PY",
    "QA", "RE", "RO", "RS", "RU", "RW", "SA", "SB", "SC", "SD", "SE", "SG", "SH", "SI", "SJ", "SK", "SL", "SM", "SN", "SO", "SR", "SS", "ST", "SV", "SX", "SY", "SZ",
    "TC", "TD", "TF", "TG", "TH", "TJ", "TK", "TL", "TM", "TN", "TO", "TR", "TT", "TV", "TW", "TZ", "UA", "UG", "UM", "US", "UY", "UZ",
    "VA", "VC", "VE", "VG", "VI", "VN", "VU", "WF", "WS", "YE", "YT", "ZA", "ZM", "ZW",
]


EU_EEA_UK_CODES = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE", "IS", "LI", "NO", "CH", "GB",
}

NORTH_AMERICA_511_CODES = {"US", "CA"}

CURATED_PUBLIC_CAMERA_HINTS: dict[str, dict[str, Any]] = {
    "US": {
        "source_family": "511_and_state_city_open_data",
        "examples": ["state 511 traveler information systems", "Data.gov city traffic-camera datasets", "state DOT camera feeds"],
        "confidence": 95,
    },
    "CA": {
        "source_family": "provincial_511_and_open_government",
        "examples": ["Ontario 511 Developer API", "Open Canada traffic camera datasets", "provincial traveller information portals"],
        "confidence": 94,
    },
    "GB": {
        "source_family": "national_highways_local_authorities_and_open_transport_data",
        "examples": ["National Highways / WebTRIS traffic data", "local authority public camera networks", "UK transport open data portals"],
        "confidence": 92,
    },
    "NZ": {
        "source_family": "national_transport_agency_public_cameras",
        "examples": ["NZTA/Waka Kotahi highway cameras and traffic information"],
        "confidence": 90,
    },
    "AU": {
        "source_family": "state_transport_open_data_and_traffic_cameras",
        "examples": ["state road authority cameras", "data.gov.au and state open-data portals"],
        "confidence": 88,
    },
    "SG": {
        "source_family": "land_transport_authority_open_data",
        "examples": ["LTA traffic images API / DataMall style services"],
        "confidence": 90,
    },
    "JP": {
        "source_family": "road_operator_and_transport_agency_public_cameras",
        "examples": ["road/weather camera portals", "expressway operator public feeds where available"],
        "confidence": 82,
    },
}


@dataclass(frozen=True)
class CountryTrafficCameraPlan:
    country_code: str
    source_family: str
    discovery_pattern: list[str]
    access_mode: str
    allowed_use: list[str]
    forbidden_use: list[str]
    confidence_0_100: int
    notes: list[str]


class GlobalPublicTrafficCameraMesh:
    """Country-by-country public traffic camera mesh.

    This is a lawful discovery/registry layer, not a scraper and not a surveillance
    module. It maps where Acadiar should look for official public traffic-camera
    endpoints per country and how to treat them safely.
    """

    def __init__(self, evidence_store: EvidenceStore | None = None):
        self.evidence_store = evidence_store or EvidenceStore()

    def blueprint(self) -> dict[str, Any]:
        return PUBLIC_TRAFFIC_CAMERA_MESH_BLUEPRINT

    def _source_family_for_country(self, country_code: str) -> tuple[str, list[str], int, list[str]]:
        code = country_code.upper()
        if code in CURATED_PUBLIC_CAMERA_HINTS:
            hint = CURATED_PUBLIC_CAMERA_HINTS[code]
            return hint["source_family"], list(hint["examples"]), int(hint["confidence"]), ["curated_public_hint"]
        if code in EU_EEA_UK_CODES:
            return (
                "national_access_point_DATEX_II_and_transport_agency_cameras",
                [
                    "country National Access Point for ITS/traffic data",
                    "DATEX II road/travel data endpoints where published",
                    "national or regional road operator public camera portals",
                    "city open-data portals",
                ],
                84,
                ["EU/EEA/UK pattern: DATEX II and National Access Point discovery first"],
            )
        if code in NORTH_AMERICA_511_CODES:
            return (
                "511_traveller_information_and_open_data",
                ["state/province 511 camera feeds", "transport agency open data", "city public traffic camera datasets"],
                88,
                ["North America pattern: 511 discovery first"],
            )
        return (
            "official_transport_agency_and_city_open_data_discovery",
            [
                "national transport/ministry road camera pages",
                "regional road authority public camera portals",
                "city open-data catalog search for traffic cameras",
                "terms-approved public webcam datasets only if official sources are absent",
            ],
            65,
            ["generic country discovery required; do not assume a live feed exists"],
        )

    def country_plan(self, country_code: str) -> CountryTrafficCameraPlan:
        code = country_code.upper()
        if code not in WORLD_COUNTRY_CODES:
            raise ValueError(f"Unsupported ISO country code: {country_code}")
        family, patterns, confidence, notes = self._source_family_for_country(code)
        return CountryTrafficCameraPlan(
            country_code=code,
            source_family=family,
            discovery_pattern=patterns,
            access_mode="PUBLIC_READ_ONLY_CACHE_FIRST_RATE_LIMITED",
            allowed_use=[
                "traffic flow awareness",
                "road/weather context",
                "incident verification at aggregate level",
                "public camera availability mapping",
                "source attribution and terms tracking",
            ],
            forbidden_use=[
                "face recognition",
                "license plate recognition",
                "individual tracking",
                "private camera access",
                "credential bypass",
                "bulk scraping",
                "law-enforcement targeting",
            ],
            confidence_0_100=confidence,
            notes=notes,
        )

    def all_country_plans(self) -> list[CountryTrafficCameraPlan]:
        return [self.country_plan(code) for code in WORLD_COUNTRY_CODES]

    def global_registry(self) -> dict[str, Any]:
        plans = self.all_country_plans()
        confidence_values = [plan.confidence_0_100 for plan in plans]
        return {
            "traffic_camera_mesh": True,
            "name": PUBLIC_TRAFFIC_CAMERA_MESH_BLUEPRINT["name"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "country_count": len(plans),
            "countries": [asdict(plan) for plan in plans],
            "source_families": PUBLIC_TRAFFIC_CAMERA_MESH_BLUEPRINT["global_source_families"],
            "global_confidence_average_0_100": round(sum(confidence_values) / len(confidence_values), 2),
            "highest_confidence_examples": {code: CURATED_PUBLIC_CAMERA_HINTS[code] for code in sorted(CURATED_PUBLIC_CAMERA_HINTS)},
            "privacy_and_safety_boundary": {
                "public_access_only": True,
                "read_only": True,
                "cache_first": True,
                "rate_limited": True,
                "no_face_recognition": True,
                "no_license_plate_recognition": True,
                "no_individual_tracking": True,
                "no_private_camera_access": True,
                "no_credential_bypass": True,
                "no_bulk_scraping": True,
            },
            "why_it_works": [
                "Many countries publish road/travel information through official transport agencies, National Access Points, 511 systems, DATEX II feeds, or city open-data portals.",
                "DATEX II standardizes traffic and travel information exchange, especially across Europe.",
                "The US/Canada 511 pattern and city open-data portals expose many public traffic camera datasets.",
                "The mesh is a registry/discovery plan and does not scrape or identify people.",
            ],
            "known_limits": [
                "Not every country publishes public traffic camera images or APIs.",
                "Some sources are web-only, region-only, or terms-limited.",
                "Traffic camera availability changes frequently and must be verified per source before use.",
                "Public camera imagery may include people/vehicles, so Acadiar must avoid identity extraction and individual tracking.",
            ],
        }

    def connection_plan(self, live_http_enabled: bool = False) -> dict[str, Any]:
        registry = self.global_registry()
        plan = {
            "public_traffic_camera_mesh": True,
            "name": PUBLIC_TRAFFIC_CAMERA_MESH_BLUEPRINT["name"],
            "mode": "LIVE_HTTP_READY_BUT_DISABLED" if not live_http_enabled else "LIVE_HTTP_METADATA_ALLOWED",
            "registry": registry,
            "connection_contract": {
                "allowed": [
                    "official public camera metadata lookup",
                    "terms-aware source registry updates",
                    "cache-first thumbnail/URL freshness checks when allowed",
                    "aggregate road-condition context",
                ],
                "forbidden": [
                    "scraping against terms",
                    "face recognition",
                    "license plate recognition",
                    "tracking individuals or vehicles",
                    "private camera access",
                    "credential bypass",
                    "high-volume image harvesting",
                ],
                "default": "dry_run_country_registry_only",
            },
        }
        receipt = self.evidence_store.put("public_traffic_camera_mesh", plan)
        return {**plan, "receipt": receipt}
