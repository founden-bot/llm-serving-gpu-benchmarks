"""Put today's rental prices beside the timed runs. Standard library only.

    python3 scripts/refresh.py

Runs once a day in GitHub Actions (.github/workflows/refresh.yml) and by hand on any machine. It rewrites
llm-serving-gpu-benchmarks.csv and the part of README.md between the "live" markers, and nothing else. The speeds in raw/
never change here; only prices and the cost per million tokens do. When FastGPU's API cannot be read, or says its prices are
stale, it stops without touching a file: an old price never gets a new date.
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://fastgpu.co/api/v1/serving-speeds?src=github"
UTM = "utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks"


def get(url):
    for attempt in range(4):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": "llm-serving-gpu-benchmarks refresh (github.com/founden-bot/llm-serving-gpu-benchmarks)"})
            return urllib.request.urlopen(r, timeout=60).read().decode()
        except Exception as e:  # noqa: BLE001
            if attempt == 3:
                sys.exit(f"{url}: {e}")
            time.sleep(10 * (attempt + 1))


def main():
    d = json.loads(get(API))
    if d.get("stale") or not d.get("rows") or not any(r["price_usd_hr"] for r in d["rows"]):
        sys.exit("the live prices are stale or missing: nothing changed")
    csv_path = ROOT / "llm-serving-gpu-benchmarks.csv"
    existing_rows = max(0, len(csv_path.read_text().splitlines()) - 1) if csv_path.exists() else 0
    if len(d["rows"]) < existing_rows:
        print(f"live API has {len(d['rows'])} rows vs {existing_rows} already published: keeping newer dataset until site deploy")
        return
    md = get(API + "&format=markdown")
    live = md.split("## How it was timed")[0].split("\n", 1)[1].strip()  # the table and the cheapest card per model
    live = re.sub(r"(https://fastgpu\.co/(?:gpus|llm)[^\s)?]*)(\?[^\s)]*)?", lambda m: m[1] + (m[2] + "&" if m[2] else "?") + UTM, live)
    live = re.sub(r"\. (https://fastgpu\.co/llm\S+)$", r". [Every card](\1)", live, flags=re.M).replace("## Cheapest", "### Cheapest")
    readme = ROOT / "README.md"
    s = readme.read_text()
    new, n = re.subn(r"(<!-- live -->\n).*?(<!-- /live -->)", lambda m: m[1] + live + "\n" + m[2], s, flags=re.S)
    if n != 1:
        sys.exit("README.md has no live part")
    readme.write_text(new)
    csv_path.write_text(get(API + "&format=csv"))
    print("prices of", d["prices_as_of"], "beside", len(d["rows"]), "runs")


if __name__ == "__main__":
    main()
