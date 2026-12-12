"""Write reports/slides/tool_qr.svg: QR code for the Deal Desk artifact link, shown on deck v4's Questions slide.
The link only works for others once the artifact is shared publicly on claude.ai. Needs `pip install qrcode`.
Run from repo root:  python reports/slides/make_tool_qr.py"""
from pathlib import Path
import qrcode
import qrcode.image.svg

URL = "https://claude.ai/artifact/UXYnGJ5wgCK6oyHw9q9MSr"
img = qrcode.make(URL, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2,
                  error_correction=qrcode.constants.ERROR_CORRECT_M)
out = Path(__file__).resolve().parent / "tool_qr.svg"
img.save(out)
print("wrote", out, "for", URL)
