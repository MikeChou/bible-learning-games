import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,vp in [("desktop",{"width":1300,"height":640}),("mobile",{"width":390,"height":844})]:
        pg=b.new_page(viewport=vp); errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)))
        pg.goto("file://"+sys.argv[1]); pg.wait_for_timeout(300)
        # 模擬：瀏覽器預設表單文字為白色（深色系統主題）
        pg.add_style_tag(content="select,input{color:#fff;-webkit-text-fill-color:#fff}")
        pg.click('.modes button[data-mode="leader"]'); pg.wait_for_timeout(300)
        print(sys.argv[2],name,[pg.eval_on_selector(s,"e=>getComputedStyle(e).webkitTextFillColor") for s in ["#g","#sc0","#n","#sc"]], "errs",errs)
        pg.screenshot(path=f"tests/out/sim_{sys.argv[2]}_{name}.png")
        if sys.argv[2]=="new":
            pg.click("#go"); pg.wait_for_timeout(300)
            # D-034 起帶領者改為畫面上輪流作答，已無各組答案選單；改查作答畫面的按鈕文字顏色
            print(" play button color", pg.eval_on_selector("#ok","e=>getComputedStyle(e).webkitTextFillColor"), "errs", errs)
            pg.screenshot(path=f"tests/out/sim_new_{name}_play.png")
    b.close()
