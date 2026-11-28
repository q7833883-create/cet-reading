#!/usr/bin/env python3
"""Headless functional test for the CET reading site v2 (papers library).

Covers: daily still works, papers list + filters, open paper, quiz on a
paper, level-switch counterpart, back button, vocab label, progress.
"""
import os
import sys
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    from patchright.sync_api import sync_playwright

URL = Path(__file__).resolve().with_name("index.html").as_uri()
CHROME = os.environ.get("CHROMIUM_EXECUTABLE")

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
    check("daily CET-4 Day 1 renders",
          (page.text_content("h2.title") or "").strip() == "When the Shuttle Needs Help")
    prog = page.text_content("#progress") or ""
    check("progress shows daily 0/7 + papers 0/44",
          "0 / 7" in prog and "0 / 44" in prog, prog)

    # --- papers library ---
    page.locator("#nav-papers").click()
    page.wait_for_timeout(400)
    check("papers view visible", page.locator("#view-papers").is_visible())
    check("year filters = 7", page.locator("#filter-year button").count() == 7)
    check("session filters = 3", page.locator("#filter-session button").count() == 3)
    n_all = page.locator(".paper-item").count()
    check("CET-4 papers list = 22", n_all == 22, f"{n_all} items")
    source_urls = page.locator(".paper-item a.paper-open").evaluate_all(
        "links => links.map(link => link.href)"
    )
    check("each CET-4 passage has a distinct original exam link",
          len(set(source_urls)) == 22 and all("/cet4/sections/" in url for url in source_urls))
    # filter year 2021 -> 4 items (2 sessions x 2 passages)
    page.locator("#filter-year button", has_text="2021年").click()
    page.wait_for_timeout(300)
    n_2021 = page.locator(".paper-item").count()
    check("year 2021 filter = 4", n_2021 == 4, f"{n_2021} items")
    # reset year, filter session 6月 -> 12 items (6 June sessions x 2)
    page.locator("#filter-year button", has_text="全部年份").click()
    page.locator("#filter-session button", has_text="6月").click()
    page.wait_for_timeout(300)
    n_jun = page.locator(".paper-item").count()
    check("session 6月 filter = 12", n_jun == 12, f"{n_jun} items")
    # combined: 2021 + 6月 -> 2 items
    page.locator("#filter-year button", has_text="2021年").click()
    page.wait_for_timeout(300)
    n_both = page.locator(".paper-item").count()
    check("2021 + 6月 filter = 2", n_both == 2, f"{n_both} items")
    # reset filters
    page.locator("#filter-year button", has_text="全部年份").click()
    page.locator("#filter-session button", has_text="全部场次").click()
    page.wait_for_timeout(300)

    # --- open first paper (CET-4 2021-06 P1) ---
    page.locator(".paper-item .paper-practice").first.click()
    page.wait_for_timeout(500)
    title = (page.text_content("h2.title") or "").strip()
    check("paper opens (CET-4 2021-06 P1)", title == "Learning by Making Things", title)
    meta = page.text_content(".meta") or ""
    check("paper meta shows session+passage", "2021年6月" in meta and "Passage 1" in meta, meta)
    check("back button visible in paper view", page.locator("#back-to-papers").is_visible())
    check("daystrip hidden in paper view", not page.locator("#daystrip").is_visible())
    check("practice question stems and options are marked as English",
          page.locator('#quiz .prompt[lang="en"], #quiz .opt[lang="en"]').count() == 15)
    # word click in paper
    page.locator(".w").first.click()
    page.wait_for_timeout(400)
    sheet_text = page.text_content("#sheet-body") or ""
    check("word sheet opens in paper", page.locator("#sheet").is_visible(), sheet_text[:60])
    page.locator("#sheet-star").click()
    page.wait_for_timeout(300)
    check("star saves from paper", "(1)" in (page.text_content("#vocab-count") or ""))
    page.locator("#sheet-close").click()
    page.wait_for_timeout(300)
    # translation toggle in paper
    page.locator("#tr-toggle").click()
    page.wait_for_timeout(300)
    check("translation expands in paper", page.locator("#translation").is_visible())
    # quiz on paper
    for qi in range(3):
        page.locator(f'.opt[data-qi="{qi}"][data-oi="0"]').click()
        page.wait_for_timeout(150)
    page.locator("#quiz-submit").click()
    page.wait_for_timeout(500)
    check("score shown on paper quiz", "得分" in (page.text_content(".score") or ""))
    prog2 = page.text_content("#progress") or ""
    check("papers progress 1/44 after submit", "1 / 44" in prog2, prog2)
    # level switch -> CET-6 counterpart (same session/passage)
    page.locator("#tab-cet6").click()
    page.wait_for_timeout(400)
    meta6 = page.text_content(".meta") or ""
    check("level switch jumps to CET-6 counterpart",
          "2021年6月" in meta6 and "Passage 1" in meta6, meta6)
    # back to list: switch to CET-4 (the completed paper's level) and check ✓
    page.locator("#back-to-papers").click()
    page.wait_for_timeout(400)
    page.locator("#tab-cet4").click()
    page.wait_for_timeout(400)
    done_items = page.locator(".paper-item", has_text="✓").count()
    check("completed paper marked ✓ in list", done_items >= 1, f"{done_items} marked")
    # CET-6 list shows 22 papers too
    page.locator("#tab-cet6").click()
    n6 = page.locator(".paper-item").count()
    check("CET-6 papers list = 22", n6 == 22, f"{n6} items")
    source_urls = page.locator(".paper-item a.paper-open").evaluate_all(
        "links => links.map(link => link.href)"
    )
    check("each CET-6 passage has a distinct original exam link",
          len(set(source_urls)) == 22 and all("/cet6/sections/" in url for url in source_urls))
    # vocab book label for paper word
    page.locator("#nav-vocab").click()
    page.wait_for_timeout(400)
    vlist = page.text_content("#vocab-list") or ""
    check("vocab label shows paper session", "2021年6月" in vlist and "P1" in vlist, vlist[:120])
    # localStorage persisted
    stored = page.evaluate("() => JSON.parse(localStorage.getItem('cet-reading:v1:progress') || '{}')")
    check("progress in localStorage (paper completed)",
          "cet4-202106-p1" in stored.get("completedOn", {}), str(stored)[:160])

    page.screenshot(path="/tmp/cet-v2-shot.png")
    browser.close()

fails = [r for r in results if not r[1]]
print(f"\n{len(results) - len(fails)}/{len(results)} checks passed")
sys.exit(1 if fails else 0)
