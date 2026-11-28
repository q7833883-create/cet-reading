#!/usr/bin/env python3
"""Build the single-file site: merge data/*.json into site-template.html.

Usage: python3 build-site.py [--out site.html]
- Validates every data file with validate.py checks first (fails on error).
- Merges into {"articles": [...]}, sorted CET-4 Day 1-7 then CET-6 Day 1-7.
- Replaces /*__DATA_JSON__*/ in the template with the merged JSON.
- Prints article count, per-article word counts, and output size.
"""
import json
import re
import sys
from pathlib import Path

WORKDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(WORKDIR))
from validate import check_file, load_schema, TOKEN_RE


def exam_sources():
    """Read the source link for each indexed Section C passage."""
    sources = {}
    inventory = (WORKDIR / "papers-inventory.md").read_text()
    for row in inventory.splitlines():
        columns = [column.strip() for column in row.strip("|").split("|")]
        if len(columns) != 9 or not columns[0].isdigit():
            continue
        year, month, level, passage, *_details, url = columns
        session = year + ("06" if month == "6月" else "12")
        article_id = f"{level.lower().replace('-', '')}-{session}-p{passage[-1]}"
        if article_id in sources or not url.startswith("https://"):
            raise ValueError(f"Invalid or duplicate exam source: {article_id}")
        sources[article_id] = url
    return sources


def main():
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else WORKDIR / "site.html"
    schema = load_schema()
    validator = None
    try:
        import jsonschema
        jsonschema.Draft202012Validator.check_schema(schema)
        validator = jsonschema.Draft202012Validator(schema)
    except Exception as e:
        print(f"(jsonschema unavailable: {e}; schema validation skipped)")

    files = sorted((WORKDIR / "data").glob("cet[46]-d[1-7].json"))
    files += sorted((WORKDIR / "data").glob("cet[46]-20[0-9][0-9][0-9][0-9]-p[12].json"))
    if not files:
        print("no data files found in data/")
        sys.exit(1)
    articles = []
    for f in files:
        problems, notes = check_file(str(f), schema, validator)
        if problems:
            print(f"[FAIL] {f.name}: {problems}")
            sys.exit(1)
        articles.append(json.loads(f.read_text()))
    level_order = {"CET-4": 0, "CET-6": 1}
    coll_order = {"daily": 0, "papers": 1}
    articles.sort(key=lambda a: (coll_order.get(a.get("collection", "daily"), 0),
                                 level_order[a["level"]],
                                 a.get("day") or 0,
                                 a.get("session") or "",
                                 a.get("passage") or 0))
    ids = [a["id"] for a in articles]
    if len(ids) != len(set(ids)):
        print("duplicate article ids!")
        sys.exit(1)

    sources = exam_sources()
    paper_ids = {a["id"] for a in articles if a.get("collection") == "papers"}
    if paper_ids != sources.keys():
        sys.exit(f"exam source inventory mismatch: {sorted(paper_ids ^ sources.keys())}")
    payload = {"articles": articles, "examSources": sources}
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    blob = blob.replace("</script", "<\\/script")
    template = (WORKDIR / "site-template.html").read_text()
    assert "/*__DATA_JSON__*/" in template, "placeholder missing in template"
    html = template.replace("/*__DATA_JSON__*/", blob, 1)
    out.write_text(html)
    total_words = 0
    for a in articles:
        n = sum(len(TOKEN_RE.findall(p)) for p in a["bodyEn"])
        total_words += n
        print(f"  {a['id']}: {a['type']} {a['topic']} {n} words, glossary {len(a['glossary'])}")
    print(f"built {out} : {len(articles)} articles, {total_words} words total, {len(html)} bytes")


if __name__ == "__main__":
    main()
