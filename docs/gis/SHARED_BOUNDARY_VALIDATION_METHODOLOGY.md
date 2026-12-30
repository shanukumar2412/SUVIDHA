# SUVIDHA - Shared Boundary Validation Methodology

**Project:** SUVIDHA  
**Date:** 30 December 2026  
**GIS Reference:** Greater Bengaluru Authority, December 2025 ward KML  
**Implementation reviewed:** investigate_ambedkarnagar_adugodi.py

## 1. Objective

Establish a reproducible methodology for validating shared boundaries between adjacent municipal wards.

The validation process must distinguish genuine geographic discrepancies from geometry-processing artifacts and must preserve the original municipal boundary dataset.

## 2. Current Implementation

The existing diagnostic script uses:

- Python XML ElementTree for KML parsing.
- Shapely for polygon and boundary operations.
- Shapely make_valid() for invalid reference geometries.
- unary_union() for combining extracted polygon components.
- Haversine calculations for line-distance measurements.

## 3. Source Data Identification

The current diagnostic script reads:

data/gis/gba-369-wards-december-2025.kml

Ward identification uses the following attributes:

- Corporation
- ward_id
- ward_name

Current test wards:

| Corporation | Ward ID | Ward          |
| ----------- | ------- | ------------- |
| Central     | 27      | Ambedkarnagar |
| South       | 24      | A Adugodi     |

The original KML must remain unchanged.

## 4. Reference Geometry Processing

The script applies:

1. make_valid() to the original ward geometry.
2. Recursive extraction of polygon components.
3. unary_union() to combine extracted polygon components.

Reference geometry is subsequently used for shared-boundary comparison.

Important limitation:

The current polygon extraction does not preserve non-polygon components produced by make_valid(). This behaviour must be reviewed before adopting the method for all wards.

## 5. Candidate Geometry Processing

The existing Ambedkarnagar and A. Adugodi candidates are constructed by modifying specific coordinate sequences.

The candidate polygons are then evaluated for:

- Geometry validity.
- Empty geometry.
- Area difference.
- Shared boundary.
- Intersection and overlap.

The current implementation uses hardcoded coordinates and ward-specific assumptions. It is an investigation script, not yet a general-purpose ward repair engine.

## 6. Shared Boundary Calculation

For candidate geometries:

candidate_shared = candidate1.boundary.intersection(candidate2.boundary)

For reference geometries:

reference_shared = reference1.boundary.intersection(reference2.boundary)

The missing reference boundary is calculated as:

missing = reference_shared.difference(candidate_shared)

This operation identifies reference boundary portions not represented in the candidate shared boundary.

The result may contain multiple geometry components, including duplicated representations or degenerate components.

## 7. Distance Measurement

The current implementation uses the Haversine formula with an Earth radius of 6,371,000 metres.

Line lengths are calculated by summing the distances between consecutive coordinates.

This is an approximate geodesic measurement approach.

Future validation should also use an appropriate projected CRS suitable for Bengaluru, with the CRS recorded in the audit.

## 8. Identified Limitations

The current diagnostic implementation requires further improvement:

1. Only outer polygon rings are extracted from KML.
2. Hardcoded ward identifiers and coordinate sequences limit reusability.
3. Missing geometry components are not explicitly deduplicated.
4. Zero-length components are not explicitly filtered.
5. Candidate geometries are not independently repaired before comparison.
6. The measurement method and CRS assumptions should be explicitly recorded.
7. Geometry gaps and topology must be checked independently of shared-boundary length.

These are identified limitations, not confirmed causes of the current discrepancy.

## 9. Proposed Validation Procedure

Future ward-boundary validation should include:

1. Preserve the original source dataset.
2. Identify wards using verified administrative identifiers.
3. Record the original geometry validity.
4. Generate candidate geometries without modifying source data.
5. Validate candidate geometry and non-empty status.
6. Check candidate overlap area.
7. Calculate reference and candidate shared boundaries.
8. Calculate missing and excess boundary geometry.
9. Inspect duplicate and zero-length components.
10. Measure distances using a documented CRS or geodesic method.
11. Check for gaps and topology defects.
12. Generate machine-readable audit results.
13. Require manual review for unresolved discrepancies.

## 10. Acceptance Conditions

A repaired ward boundary should not be accepted solely because its shared-boundary length matches a neighbouring ward.

Acceptance requires:

- Valid and non-empty geometry.
- No unexplained overlap.
- No unexplained gaps.
- Consistent shared boundaries with relevant neighbours.
- Preserved source data.
- Documented correction method.
- Reproducible validation results.
- Recorded review and acceptance status.

## 11. Current Investigation Status

Ambedkarnagar and A. Adugodi are being investigated using the December 2025 GBA source dataset.

The current candidates were previously reported as valid, non-empty and having zero overlap.

The reported shared-boundary discrepancy requires further investigation, including duplicate and degenerate geometry-component analysis.

No additional coordinate repair is approved by this methodology document.

## 12. Future Development

The next engineering improvements should focus on:

- Reusable ward geometry loading.
- Robust KML Polygon and MultiGeometry support.
- Geometry component normalisation.
- Duplicate segment detection.
- Zero-length component filtering.
- Projected CRS measurements.
- Automated neighbouring-ward topology validation.
- Structured GIS audit reports.
