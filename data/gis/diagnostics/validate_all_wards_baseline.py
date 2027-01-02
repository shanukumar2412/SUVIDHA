import csv
import json
import hashlib
import xml.etree.ElementTree as ET

from pathlib import Path
from collections import Counter

import shapely
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import transform
from shapely.strtree import STRtree
from shapely.errors import GEOSException
from pyproj import Transformer
# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[3]

KML_PATH = (
    PROJECT_ROOT
    / "data"
    / "gis"
    / "gba-369-wards-december-2025.kml"
)

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "gis"
    / "gba-wards-divisions-mapping.csv"
)

DIAGNOSTICS_DIR = Path(__file__).resolve().parent

# Coordinate reference systems
SOURCE_CRS = "EPSG:4326"
METRIC_CRS = "EPSG:32643"

TO_METRIC = Transformer.from_crs(
    SOURCE_CRS,
    METRIC_CRS,
    always_xy=True
).transform

def calculate_sha256(file_path: Path) -> str:
    """Calculate the SHA-256 hash of a source file."""
    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()

def get_local_name(tag: str) -> str:
    """Remove the XML namespace from an element tag."""
    return tag.split("}")[-1]


def get_simple_data(placemark) -> dict:
    """Extract all SimpleData fields from a KML Placemark."""
    attributes = {}

    for element in placemark.iter():
        if get_local_name(element.tag) == "SimpleData":
            field_name = element.attrib.get("name")
            field_value = element.text.strip() if element.text else ""

            if field_name:
                attributes[field_name] = field_value

    return attributes
def extract_polygon(polygon_element):
    """Extract one polygon while preserving its interior rings."""

    shell = None
    holes = []

    for boundary in polygon_element:
        boundary_type = get_local_name(boundary.tag)

        if boundary_type not in ("outerBoundaryIs", "innerBoundaryIs"):
            continue

        for ring in boundary.iter():
            if get_local_name(ring.tag) != "LinearRing":
                continue

            coordinates_text = None

            for child in ring:
                if get_local_name(child.tag) == "coordinates":
                    coordinates_text = child.text
                    break

            if not coordinates_text:
                continue

            coordinates = []

            for coordinate in coordinates_text.split():
                values = coordinate.split(",")

                if len(values) < 2:
                    continue

                coordinates.append(
                    (float(values[0]), float(values[1]))
                )

            if boundary_type == "outerBoundaryIs":
                shell = coordinates

            else:
                holes.append(coordinates)

    if not shell:
        raise ValueError("Polygon has no usable outer boundary")

    return Polygon(shell, holes)
def extract_ward_geometry(placemark):
    """Extract all polygon components belonging to one ward."""

    attributes = get_simple_data(placemark)
    polygon_components = []

    for element in placemark.iter():
        if get_local_name(element.tag) == "Polygon":
            polygon_components.append(
                extract_polygon(element)
            )

    return {
        "corporation": attributes.get("Corporation", ""),
        "ward_id": attributes.get("ward_id", ""),
        "ward_name": attributes.get("ward_name", ""),
        "attributes": attributes,
        "polygons": polygon_components,
    }
def load_csv_wards():
    """Read CSV records and carry forward blank hierarchy fields."""

    wards = []
    current = {
        "Corporation": "",
        "Zone": "",
        "Division": "",
        "Sub-division": "",
    }

    with CSV_PATH.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            for field in current:
                value = (row.get(field) or "").strip()

                if value:
                    current[field] = value

            wards.append({
                "corporation": current["Corporation"],
                "zone": current["Zone"],
                "division": current["Division"],
                "sub_division": current["Sub-division"],
                "ward_id": (row.get("Ward no") or "").strip(),
                "ward_name": (row.get("Ward name") or "").strip(),
            })

    return wards
def compare_ward_identities(kml_wards, csv_wards):
    """Compare corporation and ward ID combinations."""

    kml_keys = [
        (w["corporation"].strip().casefold(),
         w["ward_id"].strip())
        for w in kml_wards
    ]

    csv_keys = [
        (w["corporation"].strip().casefold(),
         w["ward_id"].strip())
        for w in csv_wards
    ]

    kml_counts = Counter(kml_keys)
    csv_counts = Counter(csv_keys)

    return {
        "kml_count": len(kml_keys),
        "csv_count": len(csv_keys),
        "kml_duplicates": {
            str(key): count
            for key, count in kml_counts.items()
            if count > 1
        },
        "csv_duplicates": {
            str(key): count
            for key, count in csv_counts.items()
            if count > 1
        },
        "missing_from_kml": sorted(set(csv_keys) - set(kml_keys)),
        "missing_from_csv": sorted(set(kml_keys) - set(csv_keys)),
    }
def convert_to_metric(geometry):
    """Project a geometry into EPSG:32643 for metric calculations."""
    return transform(TO_METRIC, geometry)
def calculate_ward_statistics(ward):
    """Calculate geometry statistics without repairing the geometry."""

    polygons = ward["polygons"]

    if len(polygons) == 1:
        combined = polygons[0]
    else:
        combined = MultiPolygon(polygons)

    metric_geometry = convert_to_metric(combined)

    return {
        "corporation": ward["corporation"],
        "ward_id": ward["ward_id"],
        "ward_name": ward["ward_name"],
        "polygon_count": len(polygons),
        "interior_ring_count": sum(
            len(p.interiors) for p in polygons
        ),
        "valid": combined.is_valid,
        "validity_reason": shapely.is_valid_reason(combined),
        "empty": combined.is_empty,
        "area_m2": metric_geometry.area,
        "perimeter_m": metric_geometry.length,
    }
def calculate_overlap_pair(ward_a, ward_b, geom_a, geom_b):
    """Calculate overlap and shared boundary for two valid wards."""

    base = {
        "ward_a": f"{ward_a['corporation']}-{ward_a['ward_id']}",
        "ward_b": f"{ward_b['corporation']}-{ward_b['ward_id']}",
        "overlap_area_m2": None,
        "overlap_percentage_smaller": None,
        "shared_boundary_m": None,
        "status": "",
    }

    if not geom_a.is_valid or not geom_b.is_valid:
        base["status"] = "NOT_ASSESSED_INVALID_INPUT"
        return base

    try:
        intersection = geom_a.intersection(geom_b)

        overlap_area = intersection.area

        shared_boundary = (
            geom_a.boundary.intersection(geom_b.boundary).length
        )

        smaller_area = min(geom_a.area, geom_b.area)

        percentage = (
            overlap_area / smaller_area * 100
            if smaller_area > 0
            else None
        )

        if overlap_area > 10:
            status = "SIGNIFICANT_OVERLAP"
        elif overlap_area >= 1:
            status = "INVESTIGATE_OVERLAP"
        elif overlap_area >= 0.01:
            status = "MINOR_OVERLAP"
        elif overlap_area > 0:
            status = "NEGLIGIBLE_OVERLAP"
        else:
            status = "NO_AREA_OVERLAP"

        base.update({
            "overlap_area_m2": overlap_area,
            "overlap_percentage_smaller": percentage,
            "shared_boundary_m": shared_boundary,
            "status": status,
        })

    except GEOSException as error:
        base["status"] = "GEOMETRY_OPERATION_ERROR"
        base["error"] = str(error)

    return base
def scan_candidate_overlaps(wards):
    """Scan spatially intersecting ward pairs."""

    geometries = []

    for ward in wards:
        polygons = ward["polygons"]

        if len(polygons) == 1:
            combined = polygons[0]
        else:
            combined = MultiPolygon(polygons)

        geometries.append(convert_to_metric(combined))

    tree = STRtree(geometries)

    results = []
    checked_pairs = set()

    for i, geom_a in enumerate(geometries):

        candidates = tree.query(geom_a)

        for candidate in candidates:
            j = int(candidate)

            if i >= j:
                continue

            pair = (i, j)

            if pair in checked_pairs:
                continue

            checked_pairs.add(pair)

            result = calculate_overlap_pair(
                wards[i],
                wards[j],
                geometries[i],
                geometries[j],
            )

            results.append(result)

    return results