#!/usr/bin/env python3
"""Draw the fieldwork map on the CV page from iNaturalist observations.

Run from anywhere:  python3 scripts/fieldwork_map.py
Needs only Python 3. Observations within MERGE_KM of each other share
one dot. Land and country
borders: Natural Earth (public domain), land.json and borders.json.
"""
import json, math, pathlib, time, urllib.parse, urllib.request
from collections import Counter

USER = "tsuchan"
MERGE_KM = 10      # observations closer than this share a dot
RADIUS = 3.2       # dot size (map units; the map is 1000 wide)
WEST, EAST, SOUTH, NORTH = -122, 95, -66, 74
LAND, DOT = "#dfe4df", "#24614f"

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "assets" / "img" / "fieldwork-map.svg"


def fetch():
    points, last = [], 0
    while True:
        query = urllib.parse.urlencode({
            "user_login": USER, "per_page": 200, "order_by": "id", "order": "asc",
            "id_above": last, "fields": "(id:!t,location:!t)"})
        request = urllib.request.Request("https://api.inaturalist.org/v2/observations?" + query,
                                         headers={"User-Agent": "fieldwork-map"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=60) as r:
                    results = json.load(r)["results"]
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(10 * (attempt + 1))
        if not results:
            return points
        points += [tuple(map(float, o["location"].split(","))) for o in results if o.get("location")]
        last = results[-1]["id"]
        time.sleep(1)


def project(lat, lon):
    """Mercator projection; latitudes beyond 85 are cut, as the poles are infinitely far."""
    lat = max(-85, min(85, lat))
    return math.radians(lon), -math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


X0, X1 = project(0, WEST)[0], project(0, EAST)[0]
Y0, Y1 = project(NORTH, 0)[1], project(SOUTH, 0)[1]
K = 1000 / (X1 - X0)
HEIGHT = round((Y1 - Y0) * K)


def xy(lat, lon):
    x, y = project(lat, lon)
    return (x - X0) * K, (y - Y0) * K


def km(a, b):
    """Great-circle distance between two (lat, lon) points."""
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def merge(points):
    """Busiest places first; an observation gets its own dot unless one is within MERGE_KM."""
    places = Counter((round(lat, 2), round(lon, 2)) for lat, lon in points)
    dots = []
    for place, _ in sorted(places.items(), key=lambda p: (-p[1], p[0])):
        if all(km(place, d) >= MERGE_KM for d in dots):
            dots.append(place)
    return dots


def path(name, close=""):
    lines = json.loads((HERE / name).read_text())
    return "".join("M" + "L".join("%.1f,%.1f" % xy(lat, lon) for lon, lat in line) + close for line in lines)


def main():
    points = fetch()
    if not points:
        raise SystemExit("No observations returned; map left as it was.")
    dots = merge(points)
    circles = "".join('<circle cx="%.1f" cy="%.1f" r="%s"/>' % (*xy(*d), RADIUS) for d in sorted(dots))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {HEIGHT}" width="1000" height="{HEIGHT}">'
                   f'<path fill="{LAND}" d="{path("land.json", "Z")}"/>'
                   f'<path fill="none" stroke="#fff" stroke-width="1.3" stroke-linejoin="round" d="{path("borders.json")}"/>'
                   f'<g fill="{DOT}" fill-opacity=".7">{circles}</g></svg>\n')
    print(f"{len(points)} observations, {len(dots)} dots, {OUT.name}")


if __name__ == "__main__":
    main()
