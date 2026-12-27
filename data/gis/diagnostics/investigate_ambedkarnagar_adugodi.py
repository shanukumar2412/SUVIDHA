import xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon, LineString, MultiLineString, GeometryCollection
from shapely.validation import make_valid
from shapely.ops import unary_union
from math import radians, sin, cos, sqrt, atan2

ROOT = Path("data/gis")
KML = ROOT / "gba-369-wards-december-2025.kml"
OUT = ROOT / "diagnostics" / "ambedkarnagar-adugodi-shared-boundary-investigation.txt"

A  = (77.6058583875397, 12.9497873653408)
B  = (77.6058621582649, 12.9497741486475)
A2 = (77.6058583875397, 12.9497873653409)

def distance_m(p1, p2):
    R = 6371000
    lon1, lat1 = map(radians, p1)
    lon2, lat2 = map(radians, p2)
    dlon, dlat = lon2-lon1, lat2-lat1
    h = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlon/2)**2
    return 2*R*atan2(sqrt(h), sqrt(1-h))

def line_length_m(line):
    pts = list(line.coords)
    return sum(distance_m(pts[i], pts[i+1]) for i in range(len(pts)-1))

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
    if g.geom_type == "LineString":
        return [g]
    if hasattr(g, "geoms"):
        result = []
        for part in g.geoms:
            result.extend(line_parts(part))
        return result
    return []

def read_fields(pm):
    fields = {}
    for node in pm.findall(".//{*}SimpleData"):
        fields[node.get("name", "")] = (node.text or "").strip()
    return fields

def read_polygon(pm):
    node = pm.find(".//{*}outerBoundaryIs/{*}LinearRing/{*}coordinates")
    if node is None:
        raise RuntimeError("Outer ring coordinates not found")
    coords = []
    for item in (node.text or "").split():
        values = item.split(",")
        coords.append((float(values[0]), float(values[1])))
    return Polygon(coords), coords

def near(p, q, tol=1e-11):
    return abs(p[0]-q[0]) <= tol and abs(p[1]-q[1]) <= tol

def find_sequence(coords, expected):
    for i in range(len(coords)-2):
        if all(near(coords[i+j], expected[j]) for j in range(3)):
            return i
    raise RuntimeError("Expected three-coordinate sequence not found")

tree = ET.parse(KML)
root = tree.getroot()

targets = {
    ("Central", "27"): "Ambedkarnagar",
    ("South", "24"): "A Adugodi"
}

wards = {}

for pm in root.findall(".//{*}Placemark"):
    fields = read_fields(pm)
    corp = fields.get("Corporation", "")
    ward_id = fields.get("ward_id", "")
    name = fields.get("ward_name", "")

    for key, expected_name in targets.items():
        if corp.lower() == key[0].lower() and ward_id == key[1]:
            if name.lower() == expected_name.lower():
                original, coords = read_polygon(pm)
                wards[key] = (name, original, coords)

if len(wards) != 2:
    raise RuntimeError(
        "Could not find both wards. Found: " +
        str([(k, v[0]) for k, v in wards.items()])
    )

name1, original1, coords1 = wards[("Central", "27")]
name2, original2, coords2 = wards[("South", "24")]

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

# Build polygon-only make_valid reference geometries.
reference1 = unary_union(polygon_parts(make_valid(original1)))
reference2 = unary_union(polygon_parts(make_valid(original2)))

candidate_shared = candidate1.boundary.intersection(candidate2.boundary)
reference_shared = reference1.boundary.intersection(reference2.boundary)

missing = reference_shared.difference(candidate_shared)
missing_lines = line_parts(missing)

overlap = candidate1.intersection(candidate2)

# Approximate square metres at Bengaluru latitude.
lat = 12.95
metres_per_degree_lat = 110574
metres_per_degree_lon = 111320 * cos(radians(lat))
area_factor = metres_per_degree_lat * metres_per_degree_lon

lines = []
def log(value=""):
    lines.append(str(value))

log("AMBEDKARNAGAR - A. ADUGODI")
log("SHARED BOUNDARY INVESTIGATION")
log("=" * 65)
log("Source: GBA December 2025 original KML")
log("Original source modified: NO")
log()

for name, geom, candidate in [
    (name1, original1, candidate1),
    (name2, original2, candidate2)
]:
    log(f"WARD: {name}")
    log(f"Original valid: {geom.is_valid}")
    log(f"Candidate valid: {candidate.is_valid}")
    log(f"Candidate empty: {candidate.is_empty}")
    log(f"Original area: {geom.area:.16g}")
    log(f"Candidate area: {candidate.area:.16g}")
    log(f"Area difference: {abs(geom.area-candidate.area):.16g}")
    log()

log("CANDIDATE PAIR")
log("-" * 65)
log(f"Overlap area (square degrees): {overlap.area:.16g}")
log(f"Approximate overlap area (m2): {overlap.area*area_factor:.12g}")
log(f"Shared boundary type: {candidate_shared.geom_type}")
log(f"Shared boundary length (degrees): {candidate_shared.length:.15g}")
log(f"Shared boundary length (metres): {sum(line_length_m(x) for x in line_parts(candidate_shared)):.6f}")
log()

log("MAKE_VALID REFERENCE PAIR")
log("-" * 65)
log(f"Reference overlap area (square degrees): {reference1.intersection(reference2).area:.16g}")
log(f"Reference shared boundary length (degrees): {reference_shared.length:.15g}")
log(f"Reference shared boundary length (metres): {sum(line_length_m(x) for x in line_parts(reference_shared)):.6f}")
log()

log("MISSING REFERENCE SHARED-BOUNDARY SEGMENTS")
log("-" * 65)
log(f"Missing geometry type: {missing.geom_type}")
log(f"Missing total length (degrees): {missing.length:.15g}")
log(f"Missing total length (metres): {sum(line_length_m(x) for x in missing_lines):.6f}")
log(f"Number of line components: {len(missing_lines)}")
log()

for index, line in enumerate(missing_lines, 1):
    pts = list(line.coords)
    log(f"SEGMENT {index}")
    log(f"Length: {line_length_m(line):.6f} metres")
    log(f"Coordinate count: {len(pts)}")
    log(f"Start: ({pts[0][0]:.13f}, {pts[0][1]:.13f})")
    log(f"End:   ({pts[-1][0]:.13f}, {pts[-1][1]:.13f})")
    for p in pts:
        log(f"  ({p[0]:.13f}, {p[1]:.13f})")
    log()

log("FULL MISSING GEOMETRY WKT")
log("-" * 65)
log(missing.wkt)
log()
log("END OF REPORT")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(lines), encoding="utf-8")

print("SUCCESS: Investigation completed.")
print("Ambedkarnagar candidate valid:", candidate1.is_valid)
print("A. Adugodi candidate valid:", candidate2.is_valid)
print("Approximate overlap (m2):", f"{overlap.area*area_factor:.12g}")
print("Missing boundary components:", len(missing_lines))
print("Missing boundary length (metres):",
      f"{sum(line_length_m(x) for x in missing_lines):.6f}")
print("Report saved:", OUT)
