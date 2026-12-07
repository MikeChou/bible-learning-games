import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.goto("file://"+sys.argv[1]); pg.wait_for_timeout(300)
    pg.click('.modes button[data-mode="leader"]')
    for g in ["locate","order"]:
        pg.select_option("#g",g)
        for i in range(pg.locator("#sc0 option").count()):
            pg.select_option("#sc0",index=i)
            print(g, pg.locator("#sc0 option").nth(i).inner_text(), "|", pg.locator("#avail").inner_text(), "| go disabled:", pg.locator("#go").is_disabled())
    b.close()
