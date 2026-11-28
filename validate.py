#!/usr/bin/env python3
"""Validate CET reading passage JSON files against PLAN.md contract.

Checks: JSON parse, PLAN.md schema (via jsonschema if available),
word count range, glossary coverage of every tokenized word,
questions (3 x 4 unique options, answer 0-3), core vocab 8-10,
translation paragraph count == body paragraph count.
Usage: python3 validate.py data/cet4-d1.json [more files...]
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

WORKDIR = Path(__file__).resolve().parent
TOKEN_RE = re.compile(r"[A-Za-z]+(?:['\u2019\u2011\-][A-Za-z]+)*")
HAN_RE = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]")


def tokenize(paragraph):
    """Return list of tokens per PLAN.md rules."""
    return TOKEN_RE.findall(paragraph)


def norm(token):
    return (token.lower()
            .replace("\u2019", "'")
            .replace("\u2011", "-"))


def load_schema():
    text = (WORKDIR / "PLAN.md").read_text()
    blocks = re.findall(r"```json\n(.*?)\n```", text, re.S)
    schema = json.loads(blocks[0])
    return schema


def check_file(path, schema, validator=None):
    problems = []
    ok_notes = []
    try:
        data = json.loads(Path(path).read_text())
    except Exception as e:
        return [f"JSON parse failed: {e}"], []
    # schema validation
    if validator is not None:
        errs = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
        for e in errs:
            problems.append(f"schema: {'/'.join(str(p) for p in e.path)}: {e.message}")
    level = data.get("level", "")
    if data.get("collection") == "papers":
        lo, hi = (300, 350) if level == "CET-4" else (400, 460)
    else:
        lo, hi = (170, 190) if level == "CET-4" else (210, 230)
    # word count + glossary coverage
    glossary = data.get("glossary", {})
    total_words = 0
    missing = Counter()
    for pi, para in enumerate(data.get("bodyEn", []), start=1):
        toks = tokenize(para)
        total_words += len(toks)
        for wi, tok in enumerate(toks, start=1):
            key = norm(tok)
            pos_key = f"{key}@{pi}.{wi}"
            if key not in glossary and pos_key not in glossary:
                missing[key] += 1
    if not (lo <= total_words <= hi):
        problems.append(f"word count {total_words} outside {lo}-{hi}")
    else:
        ok_notes.append(f"words={total_words}")
    if missing:
        problems.append(f"glossary missing {len(missing)} forms: {dict(missing.most_common(15))}")
    else:
        ok_notes.append("glossary coverage OK")
    # glossary entry field sanity
    bad_gloss = 0
    for k, g in glossary.items():
        if not isinstance(g, dict):
            bad_gloss += 1
            continue
        for f in ("word", "pos", "ipa", "meaningZh", "definitionEn"):
            if not g.get(f):
                bad_gloss += 1
                break
        ipa = g.get("ipa", "")
        if ipa and not (ipa.startswith("/") and ipa.endswith("/")):
            bad_gloss += 1
    if bad_gloss:
        problems.append(f"{bad_gloss} glossary entries with missing/bad fields")
    # translation paragraphs
    if len(data.get("translationZh", [])) != len(data.get("bodyEn", [])):
        problems.append(
            f"translation paragraphs {len(data.get('translationZh', []))} != body paragraphs {len(data.get('bodyEn', []))}")
    # questions
    qs = data.get("questions", [])
    if len(qs) != 3:
        problems.append(f"questions count {len(qs)} != 3")
    for i, q in enumerate(qs):
        opts = q.get("options", [])
        if len(opts) != 4 or len(set(opts)) != 4:
            problems.append(f"Q{i+1}: options not 4 unique")
        for text in [q.get("prompt"), *opts]:
            if not isinstance(text, str) or not TOKEN_RE.search(text) or HAN_RE.search(text):
                problems.append(f"Q{i+1}: prompt and options must be in English")
                break
        if q.get("answer") not in (0, 1, 2, 3):
            problems.append(f"Q{i+1}: bad answer index {q.get('answer')}")
        if not q.get("explanation"):
            problems.append(f"Q{i+1}: missing explanation")
    # core vocab
    cv = data.get("coreVocabulary", [])
    if not (8 <= len(cv) <= 10):
        problems.append(f"coreVocabulary count {len(cv)} outside 8-10")
    for c in cv:
        if not c.get("exampleEn") or not c.get("meaningZh"):
            problems.append("coreVocabulary entry missing example/meaning")
            break
    # id/day/session/passage consistency
    if data.get("collection") == "papers":
        n = "4" if level == "CET-4" else "6"
        want = f"cet{n}-{data.get('session', '').replace('-', '')}-p{data.get('passage')}"
        if data.get("id") != want:
            problems.append(f"id/session/passage mismatch: {data.get('id')} vs {want}")
    elif data.get("id") not in (f"cet4-d{data.get('day')}", f"cet6-d{data.get('day')}"):
        problems.append(f"id/day mismatch: {data.get('id')} vs day {data.get('day')}")
    return problems, ok_notes


def main():
    files = sys.argv[1:]
    if not files:
        print("usage: validate.py <json files...>")
        sys.exit(2)
    schema = load_schema()
    validator = None
    try:
        import jsonschema
        jsonschema.Draft202012Validator.check_schema(schema)
        validator = jsonschema.Draft202012Validator(schema)
    except Exception as e:
        print(f"(jsonschema unavailable: {e}; skipping schema validation)")
    all_ok = True
    for f in files:
        problems, notes = check_file(f, schema, validator)
        status = "OK  " if not problems else "FAIL"
        if problems:
            all_ok = False
        print(f"[{status}] {f}  {'; '.join(notes)}")
        for p in problems:
            print(f"       - {p}")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
