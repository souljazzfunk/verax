import {chromium} from 'playwright-core';
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
const url='file:///mnt/project-files/snowden-game/design/ux/interactive_prototype/index.html';
const errs=[];
for(const [name,vp] of [['d',{width:1280,height:800}],['m',{width:390,height:844}]]){
 const p=await b.newPage({viewport:vp}); p.on('pageerror',e=>errs.push(name+': '+e.message)); p.on('console',m=>m.type()==='error'&&errs.push(name+' console: '+m.text()));
 await p.goto(url); await p.waitForTimeout(400);
 const adv=async()=>{await p.keyboard.press('Space');await p.waitForTimeout(100);await p.keyboard.press('Space');await p.waitForTimeout(100)};
 await adv();await adv();
 await p.screenshot({path:`/tmp/pw/${name}1.png`});
 await p.keyboard.press('4');await p.waitForTimeout(400);await p.keyboard.press('1');await p.waitForTimeout(1500);await adv();
 await p.keyboard.press('3');await p.waitForTimeout(400);await p.keyboard.press('1');await p.waitForTimeout(300);
 await p.screenshot({path:`/tmp/pw/${name}2_term.png`});
 await p.keyboard.press('3');await p.waitForTimeout(200);await p.keyboard.press('1');await p.waitForTimeout(1500);
 await p.screenshot({path:`/tmp/pw/${name}3_cap.png`});
 await p.click('#capRetry');await p.waitForTimeout(300);
 await p.keyboard.press('l');await p.keyboard.press('n');await p.waitForTimeout(400);
 await p.screenshot({path:`/tmp/pw/${name}4_nb.png`});
 console.log(name, await p.evaluate(()=>({heat:S.heat,facts:S.facts.length,lang:S.lang})));
}
console.log('errors',errs);await b.close();
