import {chromium} from '/tmp/pw/node_modules/playwright-core/index.mjs';
const url='file:///mnt/project-files/snowden-game/dist/index.html';
const out=process.argv[2]||'/tmp/mob/before';
const sizes=(process.argv[3]||'390x844,360x800').split(',').map(s=>s.split('x').map(Number));
const langs=(process.argv[4]||'ja,en').split(',');
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
const errs=[];const report=[];
for(const [w,hh] of sizes) for(const lang of langs){
 const ctx=await b.newContext({viewport:{width:w,height:hh},hasTouch:true,isMobile:w<700,deviceScaleFactor:1});
 const p=await ctx.newPage();p.on('pageerror',e=>errs.push(`${w}${lang}: ${e.message}`));
 await p.goto(url+'?lang='+lang);await p.evaluate(()=>localStorage.clear());await p.reload();await p.waitForTimeout(500);
 await p.click('.se-title__box .se-btn');await p.waitForTimeout(400);
 const drain=async()=>{for(let i=0;i<80;i++){const w=await p.evaluate(()=>__se.waiting||!!document.querySelector('#overlay'));if(!w)break;if(await p.$('#overlay')){await p.keyboard.press('Escape')}else await p.keyboard.press('Enter');await p.waitForTimeout(40)}await p.waitForTimeout(700)};
 const shot=async n=>{await p.waitForTimeout(350);await p.screenshot({path:`${out}/${w}${lang}_${n}.png`});
   report.push([`${w}x${hh} ${lang} ${n}`,await p.evaluate(()=>{const bad=[];document.querySelectorAll('button,input,[role=tab]').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&r.height&&getComputedStyle(e).visibility!=='hidden'&&(r.height<43.5||r.width<43.5))bad.push((e.textContent||e.getAttribute('aria-label')||e.tagName).trim().slice(0,14)+':'+Math.round(r.width)+'x'+Math.round(r.height));});
     const off=[];document.querySelectorAll('button').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>innerWidth+1||r.left<-1))off.push((e.textContent||'').trim().slice(0,12))});
     return {small:bad.slice(0,8),offscreen:off.slice(0,5),hscroll:document.documentElement.scrollWidth>innerWidth}})]);};
 await drain();await p.evaluate(()=>(()=>{const o=[];__se.engine._enter('p02_desk',o);__se.play(o);__se.renderGame?.()})());await drain();
 await shot('menu');
 const obj=await p.$('#cmds .se-obj');if(obj){await obj.click();await p.waitForTimeout(400);await shot('obj');await p.keyboard.press('Escape');await p.waitForTimeout(300)}
 await drain();await p.evaluate(()=>{const st=__se.engine.state;st.pending={options:[{label:{ja:'Tailsを起動したUSBから立ち上げ、Tor経由で暗号化メールを送る',en:'Boot Tails from the USB stick and send the encrypted mail over Tor'},detail:{ja:'時間はかかるが痕跡が残らない',en:'Slow, but leaves no trace'},actions:[]},{label:{ja:'自宅の回線でそのまま送る',en:'Send it from the home line'},actions:[]},{label:{ja:'やめておく',en:'Not now'},actions:[]}],rest:[],scene:st.scene,cancel:true};__se.play([{type:'choice',ui:'laptop',prompt:{ja:'どうやって連絡する？',en:'How do you make contact?'}}])});
 await shot('laptop');await p.evaluate(()=>{document.querySelector('#terminal')?.remove();__se.engine.state.pending=null});
 await drain();await p.evaluate(()=>{const st=__se.engine.state;st.pending={options:[{label:{ja:'パスポートを差し出す',en:'Hand over the passport'},actions:[]},{label:{ja:'「乗り継ぎです」と答える',en:'"I am in transit"'},actions:[]}],rest:[],scene:st.scene};__se.play([{type:'choice',ui:'counter',prompt:{ja:'係官が顔を上げた。',en:'The officer looks up.'}}])});
 await shot('counter');await p.keyboard.press('Escape');await p.evaluate(()=>{document.querySelector('#terminal')?.remove();__se.engine.state.pending=null});
 await p.evaluate(()=>(()=>{const o=[];__se.engine._enter('c2_08_escape',o);__se.play(o);__se.renderGame?.()})());await drain();await shot('countdown');
 await p.evaluate(()=>__se.play([{type:'say',text:{ja:'長い台詞のテスト。'.repeat(14),en:'This is a long line of dialogue to test wrapping and scrolling on a small phone screen. '.repeat(5)}}]));await p.waitForTimeout(900);await p.keyboard.press('Enter');await shot('longline');await drain();
 const nb=await p.$('#hud .se-btn:not(.se-btn--board):not(.se-btn--mute)');
 await p.evaluate(()=>(()=>{const o=[];__se.engine._enter('h_home',o);__se.play(o);__se.renderGame?.()})());await drain();
 await p.keyboard.press('b');await p.waitForTimeout(400);await shot('board');await p.keyboard.press('Escape');
 await ctx.close();
}
await b.close();
for(const r of report)console.log(r[0],JSON.stringify(r[1]));console.log('errors',errs);
