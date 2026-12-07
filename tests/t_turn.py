import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,vp in [("desktop",{"width":1200,"height":900}),("mobile",{"width":390,"height":844})]:
        pg=b.new_page(viewport=vp); errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)))
        pg.goto("file://"+sys.argv[1]); pg.wait_for_timeout(300); pg.click('.modes button[data-mode="leader"]')
        # ---- 經文定位：3 組，2 題，關計時
        pg.fill("#n","2"); pg.click("#tm"); pg.click("#go"); pg.wait_for_timeout(200)
        ch=pg.evaluate("()=>{const f=document.querySelector('.frag').textContent;return DATA.locate.find(q=>q.frag===f).ch}")
        who=pg.locator(".turn .who").inner_text().split("\n")[0]
        print(name,"Q1 turn:",who,"| ok disabled before pick:",pg.locator("#ok").is_disabled())
        pg.click(f'.cell[data-ch="{ch}"]'); pg.click("#ok"); pg.wait_for_timeout(100)
        picked_after=pg.locator(".cell.picked").count()
        print("  after team1 confirm: picked cells visible =",picked_after,"| status:",[pg.locator(".team .st").nth(k).inner_text() for k in range(3)])
        pg.click(f'.cell[data-ch="{ch+1 if ch<28 else ch-1}"]'); pg.click("#ok")
        pg.click("#skip"); pg.wait_for_timeout(100)
        print("  all done panel:",pg.locator(".turn .who").inner_text().split("\n")[0])
        pg.click("#rv"); pg.wait_for_timeout(100)
        print("  totals",[pg.locator(".team .tot").nth(k).inner_text() for k in range(3)],"st",[pg.locator(".team .st").nth(k).inner_text() for k in range(3)])
        print("  cells clickable after reveal:",pg.locator(".cell:not([disabled])").count())
        pg.click("#nx"); pg.wait_for_timeout(100)
        print("  Q2 first team:",pg.locator(".turn .who").inner_text().split("\n")[0],"| totals carried",[pg.locator(".team .tot").nth(k).inner_text() for k in range(3)])
        pg.click("#rvNow"); pg.wait_for_timeout(100); pg.click("#nx"); pg.wait_for_timeout(100)
        print("  final:",pg.locator(".hero h1").inner_text())
        # ---- 事件排序：2 組，3 題，計時 5 秒
        pg.click("#again"); pg.select_option("#g","order"); pg.fill("#n","3"); pg.fill("#m","2"); pg.locator("#m").dispatch_event("change")
        pg.click("#tm"); pg.fill("#sc","5"); pg.locator("#sc").dispatch_event("change"); pg.click("#go"); pg.wait_for_timeout(200)
        print(name,"order progress:",pg.locator(".progress span").first.inner_text(),"| turn:",pg.locator(".turn .who").inner_text().split("\n")[0])
        # 第 1 組排成正確順序
        for _ in range(6):
            ks=pg.eval_on_selector_all("#L .ocard","ls=>ls.map(l=>+l.dataset.k)")
            if ks==sorted(ks): break
            for pos in range(len(ks)):
                ks=pg.eval_on_selector_all("#L .ocard","ls=>ls.map(l=>+l.dataset.k)")
                j=ks.index(pos)
                while j>pos:
                    pg.locator("#L .ocard").nth(j).locator('[data-mv="up"]').click(); j-=1
        ks=pg.eval_on_selector_all("#L .ocard","ls=>ls.map(l=>+l.dataset.k)"); print("  team1 arranged:",ks)
        pg.click("#ok"); pg.wait_for_timeout(100)
        ks2=pg.eval_on_selector_all("#L .ocard","ls=>ls.map(l=>+l.dataset.k)")
        print("  team2 sees reshuffled (not team1 order):",ks2!=ks, ks2)
        pg.wait_for_timeout(5600)   # 讓時間到自動送出
        print("  after timeout panel:",pg.locator(".turn .who").inner_text().split("\n")[0])
        pg.click("#rv"); pg.wait_for_timeout(100)
        print("  totals",[pg.locator(".team .tot").nth(k).inner_text() for k in range(2)],"st",[pg.locator(".team .st").nth(k).inner_text() for k in range(2)])
        print("  next button:",pg.locator("#nx").inner_text())
        pg.screenshot(path=f"tests/out/turn_order_{name}.png",full_page=True)
        pg.click("#nx"); pg.wait_for_timeout(100)
        print("  Q2 progress:",pg.locator(".progress span").first.inner_text(),"| turn:",pg.locator(".turn .who").inner_text().split("\n")[0])
        # 1 組範圍提示
        pg.click('.modes button[data-mode="leader"]'); pg.wait_for_timeout(100); pg.select_option("#g","order"); pg.select_option("#sc0","s1")
        print("  s1 avail:",pg.locator("#avail").inner_text())
        print(name,"errors",errs)
    b.close()
