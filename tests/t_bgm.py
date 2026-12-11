"""背景音樂（Q75～Q77）：預設關；按「音樂」開啟後播放並記住（<prefix>-ch-bgm）；
帶領者模式隱藏按鈕並停止；回個人模式繼續；重新載入後設定仍在，第一次點畫面後開始播；頁面到背景時暫停。
用法：python3 tests/t_bgm.py <index.html 絕對路徑>"""
import sys
from playwright.sync_api import sync_playwright
path = sys.argv[1]; fails = []
def check(c, m):
    print(("通過 " if c else "失敗 ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    for w in (390, 1200):
        pg = b.new_page(viewport={"width": w, "height": 844}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://" + path)
        st = lambda: pg.evaluate("({on:bgm.on, playing:bgm.playing, ctx:bgm.ctx&&bgm.ctx.state, key:Object.keys(localStorage).filter(k=>k.endsWith('-ch-bgm')).map(k=>localStorage[k])})")
        btn = pg.locator("#bgm")
        def opn():   # X9：音樂開關在 ⚙ 設定選單內
            if not pg.locator("#setmenu").is_visible(): pg.click("#setbtn")
        check(not btn.is_visible(), f"{w}px 音樂開關收在設定選單裡")
        opn()
        check(btn.is_visible() and btn.get_attribute("aria-pressed") == "false" and not st()["playing"], f"{w}px 預設關、打開設定選單後按鈕可見")
        btn.click(); pg.wait_for_timeout(300); s = st()
        check(s["on"] and s["playing"] and s["key"] == ["on"] and btn.get_attribute("aria-pressed") == "true", f"{w}px 按下開啟、播放、記住設定 {s}")
        pg.click("[data-mode=leader]"); pg.wait_for_timeout(200); opn()
        check(not btn.is_visible() and not st()["playing"], f"{w}px 帶領者模式：按鈕隱藏、音樂停止")
        pg.click("[data-mode=solo]"); pg.wait_for_timeout(200); opn()
        check(btn.is_visible() and st()["playing"], f"{w}px 回個人模式：繼續播放")
        pg.reload(); pg.wait_for_timeout(200)
        check(st()["on"] and not st()["playing"], f"{w}px 重新載入：設定仍為開，尚未播放（等使用者操作）")
        pg.click('.game[data-g="locate"]'); pg.wait_for_timeout(200)
        check(st()["playing"], f"{w}px 第一次點畫面後開始播放")
        pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true}); document.dispatchEvent(new Event('visibilitychange'))")
        check(not st()["playing"], f"{w}px 頁面到背景時暫停")
        pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false}); document.dispatchEvent(new Event('visibilitychange'))")
        check(st()["playing"], f"{w}px 回到前景繼續")
        opn(); btn.click(); pg.wait_for_timeout(200)
        check(not st()["on"] and not st()["playing"] and st()["key"] == ["off"], f"{w}px 再按關閉")
        ov = pg.evaluate("document.documentElement.scrollWidth > innerWidth")
        check(not ov, f"{w}px 頁首沒有橫向溢出")
        pg.screenshot(path=f"tests/out/bgm_{w}.png")
        check(not errs, f"{w}px 沒有 JS 錯誤 {errs}")
        pg.close()
    b.close()
print("全部通過" if not fails else f"失敗 {len(fails)} 項"); sys.exit(1 if fails else 0)
