# -*- coding: utf-8 -*-
"""Вес страницы по типам (gzip), что реально запросил браузер, отдельно до события load и после.

До load это загрузка первого экрана, её сверяй с бюджетом (reference/perf-budget.md). После load
то, что догружается в простое: three.js, первый кадр сцены, данные для 3D. Запросы fetch не считаются.
Запуск: python tools/weight.py http://localhost:3000/ru [--width 390]
Проверено на MyBrand (2026-12-11): поймало постер сцены, который грузился до load (310 КБ при бюджете 300).
"""
import sys, gzip, urllib.request, argparse
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("url")
ap.add_argument("--width", type=int, default=390)
a = ap.parse_args()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": a.width, "height": 844 if a.width < 600 else 900})
    urls, state = [], {"loaded": False}
    pg.on("load", lambda: state.update(loaded=True))
    pg.on("response", lambda r: urls.append((r.url, r.request.resource_type, state["loaded"])))
    pg.goto(a.url, wait_until="networkidle"); pg.wait_for_timeout(3000); b.close()
tot = {False: {}, True: {}}
for u, t, after in urls:
    if t == "fetch" or u.startswith("data:"):
        continue
    g = len(gzip.compress(urllib.request.urlopen(u).read())); tot[after][t] = tot[after].get(t, 0) + g
for after, name in ((False, "до load"), (True, "после load")):
    d = tot[after]
    print(name, {k: round(v / 1024, 1) for k, v in d.items()}, "всего", round(sum(d.values()) / 1024, 1), "КБ")
