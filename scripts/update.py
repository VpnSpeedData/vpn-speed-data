"""Daily update of this dataset from the live file on vpnspeeddata.com.

Downloads https://vpnspeeddata.com/data/medians-30d.csv and:
  - replaces medians-30d.csv with it
  - adds it to history.csv as today's snapshot (a rerun on the same day replaces it)
  - refreshes the snapshot line in README.md (between the <!-- stats --> markers)

Run by .github/workflows/update.yml every day. Standard library only.
Stops with an error, changing nothing, if the download looks wrong.
"""

import csv
import io
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

SOURCE_URL = "https://vpnspeeddata.com/data/medians-30d.csv"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LATEST = os.path.join(ROOT, "medians-30d.csv")
HISTORY = os.path.join(ROOT, "history.csv")
README = os.path.join(ROOT, "README.md")
MIN_ROWS = 100  # far fewer rows than usual means something broke on the site


def fetch(url=SOURCE_URL):
    req = urllib.request.Request(url, headers={"User-Agent": "vpnspeeddata-github-dataset"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8")


def parse(text):
    rows = list(csv.reader(io.StringIO(text)))
    if not rows or rows[0][:2] != ["provider", "location_code"]:
        raise ValueError("the CSV does not start with the expected header")
    header, body = rows[0], [r for r in rows[1:] if r]
    if len(body) < MIN_ROWS:
        raise ValueError(f"only {len(body)} rows, expected at least {MIN_ROWS}")
    return header, body


def update_history(path, header, rows, day):
    """Add today's rows once; a column the site adds later goes at the end, blank for older days."""
    old_header, old_rows = ["snapshot_date"], []
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            r = list(csv.reader(f))
        if r:
            old_header, old_rows = r[0], [x for x in r[1:] if x and x[0] != day]
    new_header = list(old_header)
    for col in header:
        if col not in new_header:
            new_header.append(col)
    out = [[dict(zip(old_header, row)).get(c, "") for c in new_header] for row in old_rows]
    for row in rows:
        named = dict(zip(header, row), snapshot_date=day)
        out.append([named.get(c, "") for c in new_header])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(new_header)
        w.writerows(out)
    return len({r[0] for r in out})


def _long_date(iso):
    d = datetime.strptime(iso[:10], "%Y-%m-%d")
    return f"{d.day} {d:%B %Y}"


def stats_line(header, rows, day):
    col = {name: i for i, name in enumerate(header)}
    countries = {r[col["country"]] for r in rows}
    tests = sum(int(r[col["successful_tests"]] or 0) for r in rows)
    first = min(r[col["first_success"]] for r in rows if r[col["first_success"]])
    last = max(r[col["last_success"]] for r in rows if r[col["last_success"]])
    return (f"**Snapshot of {_long_date(day)}:** {len(rows)} provider–city rows, {len(countries)} countries, "
            f"built from {tests:,} successful tests run between {_long_date(first)} and {_long_date(last)}.")


def update_readme(path, line):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    new, n = re.subn(r"(<!-- stats -->\n).*?(\n<!-- /stats -->)", lambda m: m.group(1) + line + m.group(2),
                     text, flags=re.S)
    if n != 1:
        raise ValueError("README.md has no <!-- stats --> ... <!-- /stats --> block")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)


def main():
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    text = fetch()
    header, rows = parse(text)  # check everything before writing anything
    line = stats_line(header, rows, day)
    with open(LATEST, "w", encoding="utf-8", newline="\n") as f:
        f.write(text if text.endswith("\n") else text + "\n")
    days = update_history(HISTORY, header, rows, day)
    update_readme(README, line)
    print(f"{day}: {len(rows)} rows, {days} snapshot days in history.csv")


if __name__ == "__main__":
    sys.exit(main())
