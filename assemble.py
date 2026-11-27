#!/usr/bin/env python3
"""Fill this folder from ../DATA_RELEASE so it can be pushed as the public repo github.com/seniorlegit/care-provider-records.

Run DATA_RELEASE/build_release.py first. Then:  python3 -I assemble.py
Copies data/ (CSV + Parquet, about 6 MB in all; every file far under the 100 MB GitHub limit), CITATION.cff, .zenodo.json, LICENSE,
LICENSE-NOTE.md, METHOD.md and manifest.json, and writes datapackage.json (Frictionless Data Package) from the manifest.
Standard library only. Fails closed if the release is missing or a file is over 95 MB.
"""
import csv, json, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REL = HERE.parent / "DATA_RELEASE"
man_p = REL / "manifest.json"
if not man_p.exists():
    sys.exit("FAIL: run DATA_RELEASE/build_release.py first")
man = json.loads(man_p.read_text())

(HERE / "data").mkdir(exist_ok=True)
for f in man["files"]:
    for kind in ("csv", "parquet"):
        src = REL / f[kind]["path"]
        if src.stat().st_size > 95 * 1024 * 1024:
            sys.exit(f"FAIL: {src.name} is over 95 MB; switch it to Git LFS or a release asset")
        shutil.copyfile(src, HERE / f[kind]["path"])
for name in ("CITATION.cff", "LICENSE", "LICENSE-NOTE.md", "METHOD.md", "manifest.json", ".zenodo.json"):
    shutil.copyfile(REL / name, HERE / name)


def ftype(values):
    vals = [v for v in values if v != ""]
    if not vals:
        return "string"
    try:
        [int(v) for v in vals]
        return "integer" if all(not v.startswith("0") or v == "0" for v in vals) else "string"
    except ValueError:
        pass
    try:
        [float(v) for v in vals]
        return "number"
    except ValueError:
        return "string"


resources = []
for f in man["files"]:
    with open(HERE / f["csv"]["path"], newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    head, body = rows[0], rows[1:]
    fields = []
    for i, col in enumerate(head):
        t = "string" if col in ("ccn", "zip") else ftype([r[i] for r in body])
        fields.append({"name": col, "type": t})
    resources.append({"name": f["name"], "path": f["csv"]["path"], "format": "csv", "mediatype": "text/csv", "encoding": "utf-8",
                      "bytes": f["csv"]["bytes"], "hash": "sha256:" + f["csv"]["sha256"],
                      "description": f"{f['rows']:,} rows. CMS file: {f['cms_file']['title']} (modified {f['cms_file']['modified']}).",
                      "schema": {"fields": fields, "missingValues": [""]}})
pkg = {"name": man["name"], "title": "Senior Legit: US care provider records from CMS", "version": man["version"],
       "homepage": "https://seniorlegit.com/data/",
       "licenses": [{"name": "CC-BY-4.0", "path": "https://creativecommons.org/licenses/by/4.0/", "title": "Creative Commons Attribution 4.0"}],
       "sources": [{"title": "CMS Provider Data Catalog", "path": "https://data.cms.gov/provider-data/"},
                   {"title": "Senior Legit (source of truth for this compilation)", "path": "https://seniorlegit.com/data/"}],
       "description": "Per-provider summaries compiled from CMS Provider Data Catalog bulk files. An empty value means not in the federal record, never zero.",
       "resources": resources}
(HERE / "datapackage.json").write_text(json.dumps(pkg, indent=1) + "\n", encoding="utf-8")
print(json.dumps({"ok": True, "files": len(resources), "version": man["version"]}))
