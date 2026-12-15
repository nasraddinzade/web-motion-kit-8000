# -*- coding: utf-8 -*-
"""Прокрутка колесом и тачпадом по закреплённой сцене (история по прокрутке, 3D по прокрутке).

Колесо: щелчки по 100 px от начала дорожки. Для каждого щелчка: на сколько сдвинулась страница (не перехвачена ли
прокрутка) и на сколько сдвинулся прогресс сцены. Итог: щелчков на переход между главами (цель 2-3) и сколько
щелчков ничего не двинули (залипание). Тачпад: 40 событий по 12 px, растёт ли прогресс на каждом.
Прогресс сцена отдаёт в окно, выражение передаётся ключом --progress (по умолчанию window.__progress, 0..1).
Запуск: python tools/wheel_check.py http://localhost:3000 --track ".scene__track" --chapters 6 --progress "window.__rpState.token"
Проверено на MyBrand (2026-12-11): до правки 44 % прокрутки между главами ничего не двигали, после 2,5 щелчка на переход.
"""
import sys, argparse
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("url")
ap.add_argument("--track", required=True, help="селектор высокой дорожки, внутри которой закреплена сцена")
ap.add_argument("--chapters", type=int, required=True, help="сколько глав или остановок")
ap.add_argument("--progress", default="window.__progress")
ap.add_argument("--ready", default="true", help="выражение, когда сцена готова (например document.querySelector('.rp--3d'))")
ap.add_argument("--width", type=int, default=1440)
a = ap.parse_args()
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=False, args=["--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": a.width, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(a.url, wait_until="load")
    pg.wait_for_function(a.ready, timeout=30000)
    g = pg.evaluate(f"(() => {{ const r = document.querySelector({a.track!r}); return {{ top: r.getBoundingClientRect().top + scrollY, span: r.offsetHeight - innerHeight }} }})()")
    per = g["span"] / (a.chapters - 1)
    print(f"дорожка {g['span']} px на {a.chapters - 1} переходов: {per:.0f} px на переход, {per / 100:.1f} щелчка")
    pg.evaluate(f"scrollTo(0, {g['top']})"); pg.mouse.move(a.width // 2, 450); pg.wait_for_timeout(800)
    prev = pg.evaluate(f"[scrollY, {a.progress}]")
    dead, moved, rows = 0, [], []
    while True:
        pg.mouse.wheel(0, 100); pg.wait_for_timeout(350)
        cur = pg.evaluate(f"[scrollY, {a.progress}]")
        ds, dp = cur[0] - prev[0], cur[1] - prev[1]
        rows.append((round(ds), round(dp, 3)))
        if cur[1] < 0.999:
            moved.append(dp)
            dead += dp < 0.005
        prev = cur
        if cur[1] >= 0.999 or len(rows) > 60:
            break
    print("щелчки (сдвиг страницы px, сдвиг прогресса):", rows)
    intercepted = [r for r in rows if abs(r[0] - 100) > 2]
    print(f"прокрутка перехвачена: {'да ' + str(intercepted) if intercepted else 'нет'}; щелчков без движения сцены: {dead}")
    if moved:
        print(f"щелчков на переход в среднем: {(1 / (a.chapters - 1)) / (sum(moved) / len(moved)):.1f}")
    pg.evaluate(f"scrollTo(0, {g['top']})"); pg.wait_for_timeout(800)
    tr = []
    for i in range(40):
        pg.mouse.wheel(0, 12); pg.wait_for_timeout(16); tr.append(pg.evaluate(a.progress))
    print(f"тачпад: прогресс рос на {sum(1 for x, y in zip(tr, tr[1:]) if y > x)} из 39 событий")
    print("ошибки страницы:", errs[:3] or "нет")
    b.close()
