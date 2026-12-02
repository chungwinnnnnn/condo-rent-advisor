"""One-off: look up a centre point for each area with OpenStreetMap Nominatim (1 request per second,
per its usage policy). Output: tool/area_coords.csv (committed, so this never needs to run again)."""
import csv, json, time, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(ROOT / "tool" / "areas_to_geocode.csv")))
out = []
for r in rows:
    q = f"{r['area']}, {r['region']}, Malaysia"
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": q, "format": "json", "limit": 1, "countrycodes": "my"})
    req = urllib.request.Request(url, headers={"User-Agent": "condo-rent-advisor-coursework/1.0"})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=20))
    except Exception as e:
        res = []; print("fail", q, e)
    lat, lon = (res[0]["lat"], res[0]["lon"]) if res else ("", "")
    out.append({**r, "lat": lat, "lon": lon, "osm_name": res[0]["display_name"] if res else ""})
    print(q, lat, lon, flush=True)
    time.sleep(1.1)
with open(ROOT / "tool" / "area_coords.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
