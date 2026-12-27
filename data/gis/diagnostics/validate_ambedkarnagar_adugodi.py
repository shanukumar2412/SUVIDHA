import json
import xml.etree.ElementTree as ET
from pathlib import Path
from math import radians
from shapely.geometry import Polygon, mapping
from shapely.ops import transform, unary_union
from shapely.validation import make_valid
from pyproj import Transformer

ROOT = Path("data/gis")
KML = ROOT / "gba-369-wards-december-2025.kml"
OUT = ROOT / "diagnostics"
GEOJSON_OUT = OUT / "ambedkarnagar-adugodi-final-validation.geojson"
AUDIT_OUT = OUT / "ambedkarnagar-adugodi-final-validation-audit.json"

A  = (77.6058583875397, 12.9497873653408)
B  = (77.6058621582649, 12.9497741486475)
A2 = (77.6058583875397, 12.9497873653409)

# WGS84 geographic coordinates -> UTM Zone 43N
to_utm = Transformer.from_crs(
    "EPSG:4326", "EPSG:32643", always_xy=True
).transform

TARGETS = {
    ("Central", "27"): "Ambedkarnagar",
    ("South", "24"): "A Adugodi"
}

def read_fields(pm):
    return {
        node.get("name", ""): (node.text or "").strip()
        for node in pm.findall(".//{*}SimpleData")
    }

def read_polygon(pm):
    node = pm.find(
        ".//{*}outerBoundaryIs/{*}LinearRing/{*}coordinates"
    )
    if node is None:
        raise RuntimeError("Outer ring coordinates not found")

    coords = []
    for item in (node.text or "").split():
        values = item.split(",")
        coords.append((float(values[0]), float(values[1])))

    return Polygon(coords), coords

def near(p, q, tol=1e-11):
    return (
        abs(p[0] - q[0]) <= tol
        and abs(p[1] - q[1]) <= tol
    )

def find_sequence(coords, expected):
    for i in range(len(coords) - 2):
        if all(near(coords[i+j], expected[j]) for j in range(3)):
            return i
    raise RuntimeError("Expected coordinate sequence not found")

def polygon_parts(g):
    if g.geom_type == "Polygon":
        return [g]
    if hasattr(g, "geoms"):
        result = []
        for part in g.geoms:
            result.extend(polygon_parts(part))
        return result
    return []

def line_parts(g):
    if g.geom_type in ("LineString", "LinearRing"):
        return [g]
    if hasattr(g, "geoms"):
        result = []
        for part in g.geoms:
            result.extend(line_parts(part))
        return result
    return []

def polygonal_make_valid(g):
    parts = polygon_parts(make_valid(g))
    if not parts:
        raise RuntimeError("No polygonal geometry after make_valid")
    return unary_union(parts)

def geom_to_utm(g):
    return transform(to_utm, g)

def area_difference_percent(original, candidate):
    if original.area == 0:
        return None
    return abs(candidate.area - original.area) / original.area * 100

# Read all 369 source wards.
tree = ET.parse(KML)
root = tree.getroot()
wards = {}

for pm in root.findall(".//{*}Placemark"):
    fields = read_fields(pm)
    corp = fields.get("Corporation", "")
    ward_id = fields.get("ward_id", "")
    name = fields.get("ward_name", "")

    if not corp or not ward_id or not name:
        continue

    original, coords = read_polygon(pm)
    key = (corp, ward_id)

    if key in wards:
        raise RuntimeError(f"Duplicate source ward ID: {key}")

    wards[key] = {
        "name": name,
        "original": original,
        "coords": coords,
        "fields": fields
    }

if len(wards) != 369:
    raise RuntimeError(f"Expected 369 wards; found {len(wards)}")

# Reconstruct the two candidate repairs.
key1 = ("Central", "27")
key2 = ("South", "24")

if key1 not in wards or key2 not in wards:
    raise RuntimeError("Target ward IDs not found")

name1 = wards[key1]["name"]
name2 = wards[key2]["name"]

if name1.lower() != "ambedkarnagar":
    raise RuntimeError(f"Unexpected ward name: {name1}")
if name2.lower() != "a adugodi":
    raise RuntimeError(f"Unexpected ward name: {name2}")

original1 = wards[key1]["original"]
original2 = wards[key2]["original"]
coords1 = wards[key1]["coords"]
coords2 = wards[key2]["coords"]

# Ambedkarnagar: A -> B -> A2
# Remove A and B; preserve A2.
i1 = find_sequence(coords1, [A, B, A2])
candidate_coords1 = coords1[:i1] + coords1[i1+2:]
candidate1 = Polygon(candidate_coords1)

# A. Adugodi: A2 -> B -> A
# Remove B and A; preserve A2.
i2 = find_sequence(coords2, [A2, B, A])
candidate_coords2 = coords2[:i2+1] + coords2[i2+3:]
candidate2 = Polygon(candidate_coords2)

candidates = {
    key1: candidate1,
    key2: candidate2
}

# Convert candidates and originals into metres.
candidate1_m = geom_to_utm(candidate1)
candidate2_m = geom_to_utm(candidate2)
original1_m = geom_to_utm(original1)
original2_m = geom_to_utm(original2)

# Polygon-only make_valid references.
reference1 = polygonal_make_valid(original1)
reference2 = polygonal_make_valid(original2)
reference1_m = geom_to_utm(reference1)
reference2_m = geom_to_utm(reference2)

# Validate the target pair.
pair_overlap_m2 = candidate1_m.intersection(candidate2_m).area
pair_shared_m = (
    candidate1_m.boundary.intersection(candidate2_m.boundary).length
)
reference_pair_overlap_m2 = (
    reference1_m.intersection(reference2_m).area
)
reference_pair_shared_m = (
    reference1_m.boundary.intersection(
        reference2_m.boundary
    ).length
)

# Check each repaired ward against all other 368 wards.
neighbour_results = {}

for target_key, candidate in candidates.items():
    candidate_m = geom_to_utm(candidate)
    records = []

    for other_key, other in wards.items():
        if other_key == target_key:
            continue

        other_original = other["original"]
        other_valid = polygonal_make_valid(other_original)
        other_m = geom_to_utm(other_valid)

        overlap_m2 = candidate_m.intersection(other_m).area
        boundary_distance_m = (
            candidate_m.boundary.distance(other_m.boundary)
        )
        shared_boundary_m = (
            candidate_m.boundary.intersection(
                other_m.boundary
            ).length
        )

        # Record actual intersections and boundaries within 1 metre.
        if overlap_m2 > 0 or boundary_distance_m <= 1.0:
            records.append({
                "corporation": other_key[0],
                "ward_id": other_key[1],
                "ward_name": other["name"],
                "original_valid": other_original.is_valid,
                "overlap_area_m2": overlap_m2,
                "shared_boundary_m": shared_boundary_m,
                "boundary_distance_m": boundary_distance_m
            })

    records.sort(
        key=lambda x: (
            -x["overlap_area_m2"],
            x["boundary_distance_m"]
        )
    )
    neighbour_results[f"{target_key[0]}-{target_key[1]}"] = records

# Measure polygonal reference differences and collapsed remnants.
reference_details = {}

for key, original, candidate, reference in [
    (key1, original1, candidate1, reference1),
    (key2, original2, candidate2, reference2)
]:
    repaired_all = make_valid(original)
    all_polygon_parts = polygon_parts(repaired_all)
    collapsed_lines = line_parts(repaired_all)

    candidate_m = geom_to_utm(candidate)
    reference_m = geom_to_utm(reference)

    reference_details[f"{key[0]}-{key[1]}"] = {
        "ward_name": wards[key]["name"],
        "make_valid_geometry_type": repaired_all.geom_type,
        "polygon_component_count": len(all_polygon_parts),
        "collapsed_line_component_count": len(collapsed_lines),
        "collapsed_line_total_length_m": sum(
            geom_to_utm(line).length for line in collapsed_lines
        ),
        "candidate_vs_polygonal_reference_difference_m2":
            candidate_m.symmetric_difference(reference_m).area
    }

# Prepare final GeoJSON in original WGS84 coordinates.
features = []

for key, candidate in candidates.items():
    features.append({
        "type": "Feature",
        "properties": {
            "corporation": key[0],
            "ward_id": key[1],
            "ward_name": wards[key]["name"],
            "source": "GBA December 2025 original KML",
            "repair_method": "Targeted removal of degenerate A-B-A sequence",
            "review_status": "PENDING_FINAL_VALIDATION"
        },
        "geometry": mapping(candidate)
    })

geojson = {
    "type": "FeatureCollection",
    "name": "Ambedkarnagar_A_Adugodi_Final_Validation",
    "features": features
}

# Summarise neighbouring overlap results.
neighbour_summaries = {}

for key, records in neighbour_results.items():
    neighbour_summaries[key] = {
        "nearby_wards_checked": len(records),
        "overlapping_wards": [
            r for r in records if r["overlap_area_m2"] > 0
        ],
        "maximum_overlap_area_m2": max(
            [r["overlap_area_m2"] for r in records] or [0]
        )
    }

audit = {
    "source": "GBA December 2025 original KML",
    "source_modified": False,
    "source_ward_count": len(wards),
    "measurement_crs": "EPSG:32643 - WGS 84 / UTM zone 43N",
    "repair_method": (
        "Ambedkarnagar removes A and B, preserving A2. "
        "A Adugodi removes B and A, preserving A2."
    ),
    "candidate_results": {
        "Ambedkarnagar": {
            "valid": candidate1.is_valid,
            "empty": candidate1.is_empty,
            "area_change_percent": area_difference_percent(
                original1, candidate1
            ),
            "area_change_degrees_squared": abs(
                original1.area - candidate1.area
            )
        },
        "A Adugodi": {
            "valid": candidate2.is_valid,
            "empty": candidate2.is_empty,
            "area_change_percent": area_difference_percent(
                original2, candidate2
            ),
            "area_change_degrees_squared": abs(
                original2.area - candidate2.area
            )
        }
    },
    "target_pair": {
        "candidate_overlap_m2": pair_overlap_m2,
        "candidate_shared_boundary_m": pair_shared_m,
        "make_valid_reference_overlap_m2":
            reference_pair_overlap_m2,
        "make_valid_reference_shared_boundary_m":
            reference_pair_shared_m
    },
    "neighbour_checks": neighbour_summaries,
    "neighbour_details": neighbour_results,
    "make_valid_remnant_analysis": reference_details,
    "acceptance_status": "PENDING_MANUAL_REVIEW",
    "limitations": [
        "The December 2025 KML is the source snapshot, not proof of current legal boundaries.",
        "make_valid polygonal output is a comparison reference, not official ground truth.",
        "Boundary proximity does not independently prove that no gap exists.",
        "All neighbouring wards are repaired with make_valid for comparison."
    ]
}

OUT.mkdir(parents=True, exist_ok=True)
GEOJSON_OUT.write_text(
    json.dumps(geojson, indent=2),
    encoding="utf-8"
)
AUDIT_OUT.write_text(
    json.dumps(audit, indent=2),
    encoding="utf-8"
)

# Reopen and verify saved outputs.
saved_geojson = json.loads(GEOJSON_OUT.read_text(encoding="utf-8"))
saved_audit = json.loads(AUDIT_OUT.read_text(encoding="utf-8"))

assert len(saved_geojson["features"]) == 2
assert saved_audit["source_modified"] is False
assert candidate1.is_valid and not candidate1.is_empty
assert candidate2.is_valid and not candidate2.is_empty

print("SUCCESS: Independent validation completed.")
print("Source wards:", len(wards))
print("Ambedkarnagar valid:", candidate1.is_valid)
print("A. Adugodi valid:", candidate2.is_valid)
print("Target pair overlap (m2):", f"{pair_overlap_m2:.12g}")
print("Target pair shared boundary (m):", f"{pair_shared_m:.6f}")
print("Reference shared boundary (m):",
      f"{reference_pair_shared_m:.6f}")

for key, summary in neighbour_summaries.items():
    print()
    print("WARD:", key)
    print("Nearby wards:", summary["nearby_wards_checked"])
    print("Overlapping wards:", len(summary["overlapping_wards"]))
    print("Maximum overlap (m2):",
          f"{summary['maximum_overlap_area_m2']:.12g}")

print()
print("GeoJSON saved:", GEOJSON_OUT)
print("Audit saved:", AUDIT_OUT)
print("Original KML modified: NO")
print("Acceptance status: PENDING_MANUAL_REVIEW")
