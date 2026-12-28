# Municipal Reference City Decision

**Project:** SUVIDHA  
**Decision date:** 28 December 2026  
**Reference city:** Bengaluru, Karnataka, India  
**Municipal reference:** Greater Bengaluru Authority (GBA)

## 1. Purpose

SUVIDHA will use Bengaluru as its initial reference city to design and validate its municipal administration hierarchy, geographic boundaries, complaint-routing system and departmental workflows.

The objective is to build the platform around real municipal structures rather than an assumed or generic city model.

## 2. Geographic Administration

The geographic model will account for:

- Greater Bengaluru Authority
- City corporations
- Zonal divisions
- Municipal wards
- Localities and streets

The exact relationships and identifiers between these levels must be verified against current official records before database implementation.

## 3. Geographic Data Requirements

The project requires:

- Official corporation boundary data.
- Official zone boundary data.
- Final ward boundary data.
- Ward identifiers and names.
- Ward-to-zone and ward-to-corporation mapping.
- Locality and street information where reliable data is available.

The final ward dataset and zone dataset must be independently inspected and validated before being accepted.

## 4. GIS Integration Plan

Proposed technology:

- Google Maps JavaScript API for interactive map display.
- GeoJSON for application-compatible geographic boundaries.
- KML as an input format where official datasets provide it.
- PostgreSQL with PostGIS for geographic storage and spatial queries.
- GPS coordinates for complaint location capture.
- Point-in-polygon analysis for determining the relevant ward.

## 5. SUVIDHA Applications

The geographic hierarchy will support:

- Automatic ward identification for complaints.
- Corporation, zone and ward filtering.
- Department-based complaint routing.
- Ward-level complaint statistics.
- Geographic complaint clustering and heatmaps.
- Officer dashboards and field-worker task assignment.

## 6. Validation and Data Governance

Before using any boundary dataset:

1. Identify its official publisher.
2. Record its publication or update date.
3. Verify coordinate reference systems.
4. Check geometry validity.
5. Check for gaps, overlaps and duplicate features.
6. Verify ward-to-zone relationships.
7. Preserve original source files.
8. Maintain an audit record for corrections.

Unverified boundaries must not be treated as authoritative.

## 7. Pending Work

- Download the official final ward boundary dataset.
- Download the relevant zone boundary dataset.
- Inspect KML attributes and ward identifiers.
- Validate corporation, zone and ward relationships.
- Convert validated boundaries into GeoJSON.
- Design the municipal geographic database schema.

## 8. Current Decision

Bengaluru is selected as SUVIDHA's initial reference city.

This decision establishes the geographic reference for development. It does not imply official government affiliation, access to government systems or authorisation to dispatch municipal personnel.
