"""iOS：安裝按鈕顯示說明（D-042）。用法：python3 tests/t_pwa_ios.py <web 資料夾絕對路徑>"""
import sys, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=sys.argv[1])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class S(socketserver.TCPServer): allow_reuse_address = True
srv = S(("127.0.0.1", 8766), functools.partial(Q, directory=sys.argv[1])); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844}, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
    pg=ctx.new_page(); pg.goto("http://127.0.0.1:8766/"); pg.wait_for_timeout(800)
    print("iOS install btn visible:", pg.locator("#inst").is_visible()); pg.click("#inst"); pg.wait_for_timeout(200)
    print("help visible:", pg.locator("#insthelp").is_visible()); pg.screenshot(path="tests/out/ios_help.png")
    pg.click("#insthelpx"); print("help closed:", pg.locator("#insthelp").is_hidden())
    print("overflow:", pg.evaluate("document.documentElement.scrollWidth>innerWidth"))
    b.close()
srv.shutdown()
