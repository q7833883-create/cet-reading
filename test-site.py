#!/usr/bin/env python3
"""Headless functional test for the CET reading site (file:// build)."""
import json
import sys
from patchright.sync_api import sync_playwright

URL = "file:///home/hatch/workspace/cet-reading/site.html"
CHROME = "/home/hatch/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome"

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail else ""))


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(URL)
    page.wait_for_timeout(1200)

    check("no JS errors on load", not errors, errors[:3])
    title = page.text_content("h2.title")
    check("article title rendered", bool(title and title.strip()), title)
    n_words = page.locator(".w").count()
    check("word spans rendered", n_words > 100, f"{n_words} spans")
    meta = page.text_content(".meta")
    check("meta shows words+minutes", "词" in (meta or "") and "分钟" in (meta or ""), meta)

    # click a word -> sheet
    page.locator(".w").first.click()
    page.wait_for_timeout(400)
    sheet_visible = page.locator("#sheet").is_visible()
    sheet_text = page.text_content("#sheet-body") or ""
    check("word sheet opens", sheet_visible, sheet_text[:80])
    check("sheet shows meaning", "暂无释义" not in sheet_text and len(sheet_text) > 5, sheet_text[:80])
    # star it
    page.locator("#sheet-star").click()
    page.wait_for_timeout(300)
    vc = page.text_content("#vocab-count") or ""
    check("star saves to vocab", "(1)" in vc, vc)
    page.locator("#sheet-close").click()
    page.wait_for_timeout(300)

    # translation toggle
    page.locator("#tr-toggle").click()
    page.wait_for_timeout(300)
    check("translation expands", page.locator("#translation").is_visible())
    check("translation has text", len(page.text_content("#translation") or "") > 20)

    # quiz: answer all 3, submit
    for qi in range(3):
        page.locator(f'.opt[data-qi="{qi}"][data-oi="0"]').click()
        page.wait_for_timeout(150)
    submit = page.locator("#quiz-submit")
    check("submit enabled after 3 answers", submit.is_enabled())
    submit.click()
    page.wait_for_timeout(500)
    score = page.text_content(".score") or ""
    check("score shown after submit", "得分" in score, score)
    expl = page.locator(".expl.show").count()
    check("explanations shown", expl == 3, f"{expl} shown")
    prog = page.text_content("#progress") or ""
    check("progress updated (1/7 read)", "1 / 7" in prog, prog)

    # vocab view
    page.locator("#nav-vocab").click()
    page.wait_for_timeout(400)
    vlist = page.text_content("#vocab-list") or ""
    check("vocab book lists saved word", len(vlist) > 10, vlist[:80])
    # self-test mode
    page.locator("#selftest-btn").click()
    page.wait_for_timeout(200)
    check("self-test toggle", "开" in (page.text_content("#selftest-btn") or ""))

    # back to read, switch level (CET-6 now has articles in the full build)
    page.locator("#nav-read").click()
    page.locator("#tab-cet6").click()
    page.wait_for_timeout(400)
    cet6_title = page.text_content("h2.title") or ""
    check("level switch shows CET-6 article", cet6_title.strip() == "What a Pay Rise Leaves Out", cet6_title)

    # localStorage persisted
    stored = page.evaluate("() => JSON.parse(localStorage.getItem('cet-reading:v1:progress') || '{}')")
    check("progress in localStorage", bool(stored.get("completedOn")), str(stored)[:120])
    stored_v = page.evaluate("() => JSON.parse(localStorage.getItem('cet-reading:v1:vocabulary') || '{}')")
    check("vocab in localStorage", len(stored_v) == 1, f"{len(stored_v)} entries")

    page.locator("#tab-cet4").click()
    page.wait_for_timeout(400)
    page.screenshot(path="/tmp/cet-shot-mobile.png")
    browser.close()

fails = [r for r in results if not r[1]]
print(f"\n{len(results) - len(fails)}/{len(results)} checks passed")
sys.exit(1 if fails else 0)
