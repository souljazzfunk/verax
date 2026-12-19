import sys,json
from playwright.sync_api import sync_playwright
jobs=json.loads(sys.argv[1]); out=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/home/user/chrome/chrome-headless-shell-linux64/chrome-headless-shell')
    pg=b.new_page(viewport={'width':1280,'height':720}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    for i,q in enumerate(jobs):
        pg.goto('file:///home/user/fx/test.html?'+q); pg.wait_for_timeout(700); pg.screenshot(path=f'{out}_{i}.png')
    print('errors',errs); b.close()
