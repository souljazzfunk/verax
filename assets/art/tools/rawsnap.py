from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/home/user/chrome/chrome-headless-shell-linux64/chrome-headless-shell')
    pg=b.new_page(viewport={'width':1292,'height':560}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    for a in (0,12,24):
        pg.goto(f'file:///home/user/fx/raw.html?a={a}&b={a+12}'); pg.wait_for_timeout(500); pg.screenshot(path=f'/home/user/fx/raw_{a}.png')
    print(errs); b.close()
