"""每局題數上限（M 對話，Q70～Q72）。
- 個人模式經文定位：每局題數＝min(10, 該範圍題數的一半（無條件捨去，至少 1）)；範圍按鈕顯示「每局抽 N 題」
- 個人模式事件排序：不變（出該範圍全部題組）
- 帶領者經文定位：實際題數＝min(題數設定, 範圍題數的一半)，並提示；事件排序不受此限

用法：python3 tests/t_round.py <index.html 絕對路徑>
"""
import json
import sys

from playwright.sync_api import sync_playwright

path = sys.argv[1]
html = open(path, encoding="utf-8").read()
data = json.loads(html.split("const DATA = ", 1)[1].split(";\n", 1)[0])
fails = []


def check(c, m):
    print(("通過 " if c else "失敗 ") + m)
    if not c:
        fails.append(m)


scopes = [("all", 1, data["chapters"], "全書")] + [(f"s{i+1}", a, b, n) for i, (a, b, n) in enumerate(data["sections"])]
cnt = {k: sum(1 for q in data["locate"] if a <= q["ch"] <= b) for k, a, b, _ in scopes}
ordn = {k: sum(1 for o in data["order"] if all(a <= c["ch"] <= b for c in o["cards"])) for k, a, b, _ in scopes}
exp = {k: min(10, max(1, n // 2)) for k, n in cnt.items()}

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + path)
    for k, a, z, name in scopes:
        pg.evaluate("localStorage.clear()")
        pg.reload()
        pg.click('.game[data-g="locate"]')
        label = pg.locator(f'[data-sc="{k}"] .r').inner_text()
        pg.click(f'[data-sc="{k}"]')
        pg.wait_for_selector(".progress")
        prog = pg.locator(".progress").first.inner_text()
        got = prog.split("/ ")[1].split(" 題")[0] if "/ " in prog else "?"
        hint_ok = (f"每局抽 {exp[k]} 題" in label) == (cnt[k] > exp[k])
        check(got == str(exp[k]) and hint_ok, f"個人・{name}：{cnt[k]} 題 → 每局 {got} 題（應為 {exp[k]}）；按鈕「{label}」")
    # 事件排序不變
    for k, a, z, name in scopes[1:2]:
        pg.reload(); pg.click('.game[data-g="order"]'); pg.click(f'[data-sc="{k}"]')
        pg.wait_for_selector(".progress")
        prog = pg.locator(".progress").first.inner_text()
        check(f"/ {ordn[k]}" in prog, f"個人事件排序・{name}：仍出全部 {ordn[k]} 組（{prog.strip()[:30]}）")
    # 帶領者
    pg.reload()
    pg.click("text=帶領者")
    pg.wait_for_selector("#sc0")
    for k, a, z, name in scopes:
        pg.select_option("#g", "locate"); pg.select_option("#sc0", k)
        pg.fill("#n", "30"); pg.dispatch_event("#n", "change")
        msg = pg.locator("#avail").inner_text()
        k2 = min(30, max(1, cnt[k] // 2))
        check(f"這一輪會出 {k2} 題" in msg or (k2 == 30 and "這一輪" not in msg), f"帶領者・{name}：{msg}")
    pg.select_option("#g", "order"); pg.select_option("#sc0", "s1"); pg.fill("#n", "1"); pg.dispatch_event("#n", "change")
    check("一半" not in pg.locator("#avail").inner_text(), "帶領者事件排序不受一半限制")
    # 帶領者實際出題數（第一段，設定 30）
    pg.select_option("#g", "locate"); pg.select_option("#sc0", "s1"); pg.fill("#n", "30"); pg.dispatch_event("#n", "change")
    pg.click("#go"); pg.wait_for_selector(".progress")
    prog = pg.locator(".progress").first.inner_text()
    check(f"/ {max(1, cnt['s1'] // 2)} 題" in prog, f"帶領者實際出題：{prog.strip()[:40]}")
    check(not errs, f"沒有 JS 錯誤 {errs}")
    b.close()
print("全部通過" if not fails else f"失敗 {len(fails)} 項")
sys.exit(1 if fails else 0)
