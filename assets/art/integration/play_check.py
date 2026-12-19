import json,sys
from playwright.sync_api import sync_playwright
steps=json.loads(sys.argv[1])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/home/user/chrome/chrome-headless-shell-linux64/chrome-headless-shell')
    pg=b.new_page(viewport={'width':1280,'height':800}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    pg.goto('file:///home/user/int/dist/index.html?lang=en'); pg.evaluate('localStorage.clear()'); pg.reload()
    pg.click('.se-title .se-btn:has-text("New game")'); pg.wait_for_timeout(800)
    def drain():
        for i in range(60):
            if not pg.evaluate('__se.waiting'): break
            pg.keyboard.press('Enter'); pg.wait_for_timeout(60)
    n=0
    for st in steps:
        if st[0]=='scene':
            drain(); pg.evaluate(f"__se.engine.state.scene='{st[1]}'; __se.play([{{type:'scene'}}])"); pg.wait_for_timeout(1500)
        elif st[0]=='cmd':
            drain(); pg.evaluate(f"__se.verb=null")
            pg.click(f'#cmds button:has-text("{st[1]}")'); pg.wait_for_timeout(200)
            pg.click(f'#cmds button:has-text("{st[2]}")'); pg.wait_for_timeout(900)
        elif st[0]=='shot':
            pg.screenshot(path=f'/home/user/int/p_{n}.png'); n+=1
        elif st[0]=='drain': drain(); pg.wait_for_timeout(500)
        elif st[0]=='flags': pg.evaluate(f"Object.assign(__se.engine.state.flags, {json.dumps(st[1])})")
        elif st[0]=='key': pg.keyboard.press(st[1]); pg.wait_for_timeout(900)
    print('scene', pg.evaluate('__se.engine.state.scene'), 'errors', errs); b.close()
