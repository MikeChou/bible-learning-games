"""主要畫面截圖＋計分檢查：首頁、範圍、經文定位答對／答錯、事件排序、帶領者設定與作答（手機／桌面）"""
import sys
from playwright.sync_api import sync_playwright
F = "file://" + sys.argv[1]; OUT = "tests/out/"
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, vp in [("desktop", {"width":1200,"height":860}), ("mobile", {"width":390,"height":844})]:
        pg = b.new_page(viewport=vp); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(F); pg.wait_for_timeout(300); pg.screenshot(path=OUT+f"home_{name}.png", full_page=True)
        pg.click('[data-g="locate"]'); pg.wait_for_timeout(100); pg.screenshot(path=OUT+f"scope_{name}.png")
        pg.click('[data-sc="all"]'); pg.wait_for_timeout(100)
        ch = pg.evaluate("()=>{const f=document.querySelector('.frag').textContent;return DATA.locate.find(q=>q.frag===f).ch}")
        pg.screenshot(path=OUT+f"q_{name}.png")
        pg.click(f'.cell[data-ch="{ch}"]'); pg.wait_for_timeout(350)
        hit = pg.locator(".verdict .pts").inner_text(); conf = pg.locator(".confetti i").count()
        pg.screenshot(path=OUT+f"hit_{name}.png")
        pg.click("#nx"); pg.wait_for_timeout(100)
        ch2 = pg.evaluate("()=>{const f=document.querySelector('.frag').textContent;return DATA.locate.find(q=>q.frag===f).ch}")
        wrong = ch2+1 if ch2 < 28 else ch2-1
        pg.click(f'.cell[data-ch="{wrong}"]'); pg.wait_for_timeout(200)
        print(name, "答對:", hit, "彩帶:", conf, "| 差一章:", pg.locator(".verdict .pts").inner_text(), pg.locator(".verdict span").nth(1).inner_text())
        pg.screenshot(path=OUT+f"miss_{name}.png")
        pg.click('.modes button[data-mode="leader"]'); pg.wait_for_timeout(100); pg.screenshot(path=OUT+f"lsetup_{name}.png")
        pg.click("#go"); pg.wait_for_timeout(100)
        ch3 = pg.evaluate("()=>{const f=document.querySelector('.frag').textContent;return DATA.locate.find(q=>q.frag===f).ch}")
        pg.click(f'.cell[data-ch="{ch3}"]'); pg.click("#ok"); pg.click(f'.cell[data-ch="{ch3+1 if ch3<28 else ch3-1}"]'); pg.click("#ok")
        pg.screenshot(path=OUT+f"lturn_{name}.png", full_page=True)
        pg.click("#skip"); pg.click("#rv"); pg.wait_for_timeout(300)
        print(name, "帶領者 答對／差一章／不作答:", [pg.locator(".team .tot").nth(k).inner_text() for k in range(3)], "|", pg.locator(".reveal .legend").inner_text())
        pg.screenshot(path=OUT+f"lrev_{name}.png", full_page=True)
        print(name, "橫向溢出:", pg.evaluate("()=>document.documentElement.scrollWidth>innerWidth"), "錯誤:", errs)
    b.close()
