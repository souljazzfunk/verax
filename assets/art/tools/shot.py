import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/home/user/chrome/chrome-headless-shell-linux64/chrome-headless-shell')
    pg=b.new_page(viewport={'width':1280,'height':720})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    for s,h in [(0,0),(1,0),(2,0),(3,0),(1,3),(2,2)]:
        pg.goto(f'file:///home/user/fx/index.html?s={s}&h={h}'); pg.wait_for_timeout(1800)
        pg.locator('#scene').screenshot(path=f'/home/user/fx/shot_{s}_{h}.png')
    pg.set_viewport_size({'width':390,'height':844}); pg.goto('file:///home/user/fx/index.html?s=1'); pg.wait_for_timeout(1800); pg.screenshot(path='/home/user/fx/shot_mobile.png')
    print('errors:',errs); b.close()
