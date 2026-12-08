"""PWA 檢查（D-042）：以本機 http 伺服器提供 web/，檢查 manifest、可安裝性、Service Worker、離線重新載入
用法：python3 tests/t_pwa.py <web 資料夾絕對路徑>"""
import sys, threading, functools, http.server, socketserver, json
from playwright.sync_api import sync_playwright
web = sys.argv[1]
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=web)
class S(socketserver.TCPServer): allow_reuse_address = True
srv = S(("127.0.0.1", 8765), lambda *a, **k: H(*a, **k)); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:8765/"
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width":390,"height":844}); pg = ctx.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: m.type=="error" and "jsdelivr" not in m.text and "ERR_" not in m.text and errs.append(m.text))
    pg.goto(URL); pg.wait_for_timeout(1500)
    cdp = ctx.new_cdp_session(pg)
    man = cdp.send("Page.getAppManifest")
    print("manifest url:", man.get("url"), "| errors:", man.get("errors"))
    inst = cdp.send("Page.getInstallabilityErrors")
    print("installability errors:", inst.get("installabilityErrors"))
    pg.wait_for_function("navigator.serviceWorker.controller !== null || true"); pg.reload(); pg.wait_for_timeout(1000)
    print("SW controlling:", pg.evaluate("!!navigator.serviceWorker.controller"),
          "| caches:", pg.evaluate("caches.keys()"))
    ctx.set_offline(True); pg.reload(); pg.wait_for_timeout(800)
    print("offline reload title:", pg.title(), "| games on home:", pg.locator(".game").count())
    pg.click('[data-g="locate"]'); pg.click('[data-sc="all"]'); pg.wait_for_timeout(200)
    print("offline play: frag shown:", pg.locator(".frag").count()==1, "| cells:", pg.locator(".cell").count())
    ctx.set_offline(False)
    print("install button hidden (no prompt event in headless):", pg.locator("#inst").is_hidden())
    print("errors:", errs)
    # 框架內（模擬 claude.ai 試玩頁）不註冊、不加 manifest
    pg2 = ctx.new_page(); pg2.set_content(f'<iframe src="{URL}" width="400" height="600"></iframe>'); pg2.wait_for_timeout(1500)
    fr = pg2.frames[1]
    print("in iframe: manifest link =", fr.evaluate("!!document.querySelector('link[rel=manifest]')"))
    b.close()
srv.shutdown()
