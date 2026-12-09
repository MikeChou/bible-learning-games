import sys
from playwright.sync_api import sync_playwright
url = "file://" + sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, vp in [("mobile",{"width":390,"height":844}),("desktop",{"width":1200,"height":900})]:
        pg = b.new_page(viewport=vp)
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type=="error" and errs.append(m.text))
        pg.goto(url); pg.wait_for_timeout(500)
        pg.click('.modes button[data-mode="leader"]'); pg.wait_for_timeout(300)
        for sel in ["#g","#sc0","#n","#m","#tm","#sc","#go"]:
            el = pg.locator(sel)
            box = el.bounding_box()
            hit = pg.evaluate("""([s,x,y])=>{const e=document.elementFromPoint(x,y);return e? (e.id||e.tagName)+'|'+(document.querySelector(s)===e||document.querySelector(s).contains(e)):'none'}""", [sel, box["x"]+box["width"]/2, box["y"]+box["height"]/2]) if box else None
            print(name, sel, "disabled=",el.is_disabled(), "box=",box and (round(box["x"]),round(box["y"]),round(box["width"]),round(box["height"])), "hit=",hit)
        try:
            pg.select_option("#g","order", timeout=2000); pg.select_option("#sc0", pg.locator("#sc0 option:not([disabled])").nth(1).get_attribute("value"), timeout=2000)  # 第一個可用的段落（停用的段落不能選，D-033）
            pg.fill("#n","5",timeout=2000); pg.click("#tm",timeout=2000)
            print(name,"interact OK", pg.locator("#avail").inner_text())
        except Exception as e: print(name,"INTERACT FAIL", str(e)[:300])
        print(name,"errors",errs)
        pg.screenshot(path=f"tests/out/setup_{name}.png", full_page=True)
    b.close()
