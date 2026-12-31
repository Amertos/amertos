# Azurira alt tekst za stats.svg u README-u iz scripts/stats_data.json.
# U repo-u se cita README.md; lokalno (ako README.md nije profilni) PROFILE_README.md.
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "stats_data.json"

data = json.loads(DATA.read_text(encoding="utf-8"))
langs = data["languages"][:5]
alt = (
    f"GitHub stats: {data['stars']} stars, {data['commits']} commits, {data['repos']} repositories, "
    f"{data['followers']} followers. Top languages: "
    + ", ".join(f"{l['name']} {l['pct']}%" for l in langs)
    + "."
)

target = None
for name in ("README.md", "PROFILE_README.md"):
    p = ROOT / name
    if p.exists() and "stats.svg" in p.read_text(encoding="utf-8"):
        target = p
        break

if target is None:
    raise SystemExit("No README with stats.svg found")

text = target.read_text(encoding="utf-8")
new_text, n = re.subn(r'(<img\b[^>]*stats\.svg[^>]*\balt=")[^"]*(")', lambda m: m.group(1) + alt + m.group(2), text)
if n == 0:
    raise SystemExit("stats.svg <img> tag with alt not found")
if new_text == text:
    print("alt already up to date in", target.name)
else:
    target.write_text(new_text, encoding="utf-8")
    print("updated alt in", target.name)
