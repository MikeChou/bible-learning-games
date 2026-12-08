"""各瀏覽器的「安裝」按鈕與說明（D-042）。用法：python3 tests/t_pwa_ua.py <web 資料夾絕對路徑>"""
import sys, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class S(socketserver.TCPServer): allow_reuse_address = True
srv = S(("127.0.0.1", 8767), functools.partial(Q, directory=sys.argv[1])); threading.Thread(target=srv.serve_forever, daemon=True).start()
UAS = {
 "Android Chrome": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
 "Android LINE":   "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 Line/14.20.0",
 "Samsung":        "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/26.0 Chrome/122.0.0.0 Mobile Safari/537.36",
 "iPhone Safari":  "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
 "Desktop":        None,
}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, ua in UAS.items():
        ctx = b.new_context(viewport={"width":390,"height":844} if ua else {"width":1200,"height":800}, **({"user_agent":ua} if ua else {}))
        pg = ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://127.0.0.1:8767/"); pg.wait_for_timeout(600)
        vis = pg.locator("#inst").is_visible(); pg.click("#inst"); pg.wait_for_timeout(150)
        print(f"{name}: 按鈕 {vis} | 說明：{pg.locator('#insthow').inner_text()[:40]}… | 錯誤 {errs}")
        if name == "Android Chrome": pg.screenshot(path="tests/out/android_help.png")
        ctx.close()
    b.close()
srv.shutdown()
