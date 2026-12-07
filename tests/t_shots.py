import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,vp in [("desktop",{"width":1280,"height":800}),("mobile",{"width":390,"height":844})]:
        pg=b.new_page(viewport=vp); errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)))
        pg.goto("file://"+sys.argv[1]); pg.wait_for_timeout(300)
        pg.add_style_tag(content="select,input{color:#fff;-webkit-text-fill-color:#fff}")  # 深色主題模擬
        pg.click('.modes button[data-mode="leader"]'); pg.wait_for_timeout(150)
        pg.screenshot(path=f"tests/out/s_setup_{name}.png")
        pg.click("#go"); pg.wait_for_timeout(150); pg.click('.cell[data-ch="5"]'); pg.wait_for_timeout(100)
        pg.screenshot(path=f"tests/out/s_loc_{name}.png", full_page=True)
        pg.click("#ok"); pg.click('.cell[data-ch="12"]'); pg.click("#ok"); pg.click("#ok") if not pg.locator("#ok").is_disabled() else pg.click("#skip")
        pg.click("#rv"); pg.wait_for_timeout(100)
        pg.screenshot(path=f"tests/out/s_locrv_{name}.png", full_page=True)
        ow=pg.evaluate("()=>document.documentElement.scrollWidth>innerWidth")
        print(name,"overflow:",ow,"errors",errs)
    b.close()
