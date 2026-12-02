"""Build reports/slides/deck.html from deck_src.html: embeds the tool demo video, its poster frame and the chance curves.
Run from repo root:  python reports/slides/build_deck.py"""
import base64, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.decision import Unit, chance_full_pays  # noqa: E402
D = ROOT / "reports" / "slides"
curves = {name: [round(chance_full_pays(u, q, n=2000)["p"], 3) for q in range(5000, 30001, 1250)]
          for name, u in [("cheras", Unit("c", "Cheras", size_sqft=900, rooms=3)), ("kajang", Unit("k", "Kajang", size_sqft=1000, rooms=3))]}
b64 = lambda p: base64.b64encode((D / p).read_bytes()).decode()
html = ((D / "deck_src.html").read_text()
        .replace("__VIDEO__", "data:video/mp4;base64," + b64("tool_demo.mp4"))
        .replace("__POSTER__", "data:image/jpeg;base64," + b64("tool_demo_poster.jpg"))
        .replace("__CHERAS__", json.dumps(curves["cheras"])).replace("__KAJANG__", json.dumps(curves["kajang"])))
(D / "deck.html").write_text(html)
print(f"wrote deck.html ({len(html)/1024:.0f} KB)")
