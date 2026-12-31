# Preuzima GitHub statistiku za profil Amertos i cuva je u scripts/stats_data.json.
# Grafike od toga pravi scripts/make_stats_banner.py (stats.svg).
#
# Lokalno:      py -3 scripts/fetch_stats.py
# U Actionsu:   GITHUB_TOKEN se cita iz env (veci limit, nema 403).
# Ako neka ruta padne (rate limit), zadrzava se stara vrednost iz stats_data.json.
import json
import os
import time
import urllib.request
from pathlib import Path

USER = "Amertos"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "scripts" / "stats_data.json"
API = "https://api.github.com"

TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
HEADERS = {
    "User-Agent": "Amertos-profile-stats",
    "Accept": "application/vnd.github+json",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def get(url, tries=2):
    last = None
    for i in range(tries):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e
            if i + 1 < tries:
                time.sleep(1.0)
    raise last


def main():
    old = {}
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text(encoding="utf-8"))
        except Exception:
            old = {}

    data = {"user": USER, "stars": 0, "forks": 0, "commits": 0, "repos": 0, "followers": 0, "languages": []}

    user = get(f"{API}/users/{USER}")
    data["repos"] = user.get("public_repos", 0)
    data["followers"] = user.get("followers", 0)

    repos = []
    page = 1
    while True:
        chunk = get(f"{API}/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1

    for r in repos:
        data["stars"] += r.get("stargazers_count", 0)
        data["forks"] += r.get("forks_count", 0)

    # ukupno commitova autora (GitHub search API)
    try:
        s = get(f"{API}/search/commits?q=author:{USER}&per_page=1")
        data["commits"] = s.get("total_count", 0)
    except Exception as e:
        print("commits search failed, keeping old value:", e)
        data["commits"] = old.get("commits", 0)

    # jezici po bajtovima (samo repoi koje posesujes, bez forkova)
    totals = {}
    failed = 0
    for r in repos:
        if r.get("fork"):
            continue
        try:
            langs = get(f"{API}/repos/{USER}/{r['name']}/languages")
        except Exception as e:
            failed += 1
            print("languages failed for", r.get("name"), e)
            continue
        for name, nbytes in langs.items():
            totals[name] = totals.get(name, 0) + nbytes

    if failed and old.get("languages"):
        # nepotpuni podaci bi pokvarili procente -> zadrzi stare
        print(f"{failed} repo(s) failed; keeping old language stats")
        data["languages"] = old["languages"]
    elif totals:
        all_bytes = sum(totals.values()) or 1
        ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:6]
        data["languages"] = [
            {"name": name, "bytes": nbytes, "pct": round(100.0 * nbytes / all_bytes, 1)}
            for name, nbytes in ranked
        ]
    else:
        data["languages"] = old.get("languages", [])

    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
