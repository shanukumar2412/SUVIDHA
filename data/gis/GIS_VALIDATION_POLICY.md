# SUVIDHA GIS Validation Policy

Source dataset:
GBA 369 Ward Boundaries - December 2025

## 1. Source Preservation
- Never modify the original KML or CSV.
- All repairs must be stored separately.
- Every repair must have an audit record.

## 2. Overlap Tolerance

Initial engineering thresholds (not official standards):

- Below 0.01 m2: Negligible; may be provisionally accepted and logged.
- 0.01 to 1 m2: Minor; monitor.
- 1 to 10 m2: Investigate.
- Above 10 m2: Significant; investigate before acceptance.

Also calculate overlap as a percentage of the smaller ward's area.

## 3. Geometry Validation
- Check validity and empty geometries.
- Check overlaps between neighbouring wards.
- Check gaps and disconnected components.
- Preserve all diagnostic results.
- Never silently discard geometry components.

## 4. Complaint Routing
- A complaint must be assigned to exactly one ward.
- Boundary ambiguity must be resolved deterministically.
- Never duplicate complaint assignments.

## 5. Review Status
- PENDING_REVIEW
- PROVISIONALLY_ACCEPTED
- ACCEPTED
- REJECTED
- REQUIRES_INVESTIGATION

## 6. Audit Requirements
Record:
- Corporation and ward IDs
- Neighbouring ward IDs
- Overlap area in square metres
- Percentage of smaller ward affected
- Geometry validity
- Repair method
- Source dataset and date
- Review status
- Reason for decision
