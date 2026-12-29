# Ambedkarnagar – A. Adugodi Shared Boundary Diagnostic Review

**Project:** SUVIDHA  
**Review date:** 29 December 2026  
**Area:** Ambedkarnagar and A. Adugodi, Bengaluru  
**Source:** GBA December 2025 original KML

## 1. Purpose

Review the existing shared-boundary investigation script and identify the source of the remaining discrepancy between the candidate and reference ward geometries.

The objective is to establish whether the discrepancy represents an actual geographic boundary difference or a geometry-processing/reporting artifact.

## 2. Existing Candidate Validation

| Validation                   | Result          |
| ---------------------------- | --------------- |
| Ambedkarnagar candidate      | Valid           |
| A. Adugodi candidate         | Valid           |
| Candidate geometries empty   | No              |
| Candidate overlap area       | 0 square metres |
| Original source KML modified | No              |

## 3. Shared Boundary Measurements

| Measurement                         |         Length |
| ----------------------------------- | -------------: |
| Candidate shared boundary           | 1,267.802481 m |
| Reference shared boundary           | 1,270.853239 m |
| Difference between reported lengths |     3.050758 m |
| Reported missing geometry length    |     3.066601 m |

The difference between the two reported measurements requires further investigation.

## 4. Missing Geometry Observations

The diagnostic report identified five line components:

- Segment 1 and Segment 2 contain the same endpoints in reverse order.
- Segment 3 has effectively zero length.
- Segment 4 is approximately 0.015843 metres.
- Segment 5 has effectively zero length.

These observations indicate that the missing geometry requires further examination for duplicate and degenerate components.

They do not independently establish that the reference boundary is incorrect or that the candidate geometry needs coordinate modification.

## 5. Diagnostic Script Review

Script inspected:

`data/gis/diagnostics/investigate_ambedkarnagar_adugodi.py`

The reporting section:

- Calculates candidate shared-boundary length.
- Calculates reference shared-boundary length.
- Reports the missing geometry.
- Extracts line components.
- Sums the lengths of extracted components.

The reported total is calculated by summing individual line-component lengths.

Further inspection is required to determine how the missing geometry and its components are constructed.

## 6. Pending Investigation

1. Inspect the complete reference and candidate geometry construction logic.
2. Trace the operation used to calculate missing geometry.
3. Determine whether reversed components represent duplicate geometry.
4. Check for zero-length and near-zero-length artifacts.
5. Compare geometries in a suitable projected coordinate reference system.
6. Verify whether a genuine missing boundary exists.
7. Recalculate measurements after any justified diagnostic correction.

## 7. Data Integrity

- Original GBA KML must remain unchanged.
- Existing candidate files must be preserved.
- Diagnostic changes must be reproducible.
- Every proposed geometry correction must have an audit record.
- No repair should be accepted solely because shared-boundary lengths match.

## 8. Current Status

**Status: INVESTIGATION IN PROGRESS**

Both candidate geometries are valid and have zero reported overlap.

The remaining shared-boundary discrepancy has not yet been conclusively explained.

No additional coordinate repair is approved by this review.
