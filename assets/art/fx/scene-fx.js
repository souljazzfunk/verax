/* SceneFX v0.3 — Snow Escape layered 2.5D scene renderer (Art Director 07)
   Pure DOM + SVG + Canvas2D. No libraries. Works on mobile Safari/Chrome.
   API:
     const fx = new SceneFX(containerEl);
     fx.load(sceneDef);          // sceneDef = {id, layers:[{svg, depth}], fx:{...}, grade}
     fx.setHeat(0..3);           // surveillance pressure
     fx.paintIn();               // 80s-style reveal on scene enter
     fx.setReducedMotion(bool);
     fx.setTime(date, tz);       // v0.2.1: game clock for CCTV stamp, e.g. ('2013-06-03T21:00:00+08:00','Asia/Hong_Kong'); ticks from there
     fx.setStates(['tv_on',...]);  // v0.3: show/hide [data-state] / [data-state-not] groups inside the scene SVGs
     fx.cutin(def, {states:[...]}); // v0.3: close-up panel over the scene; def = {id, svg}. Its own [data-state] groups follow opts.states only. Promise resolves on close.
     fx.closeCutin();               // v0.3: back to the scene
   sceneDef.focus=[x,y] (0..1): v0.2.1, point kept in view when the frame is not 16:9 (portrait phones). sceneDef.tzLabel: suffix for the stamp.
*/
(function(){
const NS='http://www.w3.org/2000/svg';
// Scenic details share the perspective and parallax of their host SVG layer.
function dressScene(id, file) {
  const repeat = (n, draw) => Array.from({length:n}, (_, i) => draw(i)).join('');
  const line = (d, color, width=2, alpha=1) => '<path d="'+d+'" fill="none" stroke="'+color+'" stroke-width="'+width+'" opacity="'+alpha+'"/>';
  const box = (x,y,w,h,c,a=1) => '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'" opacity="'+a+'"/>';
  const halo = (x,y,w,h,c) => '<svg x="'+(x-w)+'" y="'+(y-h)+'" width="'+2*w+'" height="'+2*h+'"><defs><radialGradient id="light'+x+'_'+y+'"><stop stop-color="'+c+'" stop-opacity=".53"/><stop offset="1" stop-color="'+c+'" stop-opacity="0"/></radialGradient></defs><rect width="100%" height="100%" fill="url(#light'+x+'_'+y+')"/></svg>';
  const light = '#b7ffed', ink = '#101625', gold = '#ffbf6e';
  const screen = (x,y,w,h) => '<g transform="translate('+x+' '+y+') scale('+w/300+' '+h/170+')">'+
    box(0,0,300,170,'#062338')+box(0,0,300,15,'#11627a')+box(6,5,42,4,light)+
    repeat(15,i=>box(12+(i%3)*8,23+i*9,37+(i*53)%104,3,i%5===0?gold:light,.78))+
    box(174,21,120,141,'#103d50')+repeat(10,i=>line('M180 '+(30+i*13)+'h108',light,1,.19))+
    repeat(23,i=>box(181+4.6*i,145-(i*17%39),3,8+i*17%39,light,.64))+
    line('M180 80l12 -4 7 -21 8 13 9 -27 12 36 11 -14 10 5 14 -22 9 12 12 -4',gold,3)+
    '<path fill="#bff" opacity=".07" d="M0 0H240L105 170H0Z"/></g>';
  const mail = (x,y,w,h) => '<g transform="translate('+x+' '+y+') scale('+w/300+' '+h/170+')">'+
    box(0,0,300,170,'#082238')+box(0,0,300,16,'#137487')+
    repeat(3,i=>box(8+i*11,5,6,6,i===0?gold:light))+
    repeat(6,i=>box(9,29+i*19,37+13*(i%3),5,light,.54))+
    box(83,18,216,152,'#103748')+repeat(5,i=>box(91,27+i*27,197,23,i===1?'#17677a':'#142d3f')+
      box(99,34+i*27,9,8,i===1?gold:light,.78)+box(117,34+i*27,60+i*21%80,4,light,.87)+box(117,42+i*27,124-i*11,2,light,.55))+'</g>';
  if(id==='hi_tunnel_ops'){
    if(file==='back.svg') return repeat(12,i=>line('M'+(i*155-60)+' 0L'+(504+i*54)+' 299',ink,3,.65))+
      repeat(7,i=>{const y=30+i*41, x=y*5/3;return line('M'+x+' '+y+'H'+(1600-x),ink,3,.65)})+
      repeat(4,i=>halo(609+153*i,134,134,55,light)+box(570+i*153,130,78,8,'#ecfff1'))+
      repeat(2,i=>'<g transform="translate('+(i?1600:0)+' 0) scale('+(i?-1:1)+' 1)">'+
        repeat(6,j=>line('M0 '+(130+j*10)+'L500 '+(318+j*4),j%2?ink:'#677478',6))+
        repeat(7,j=>box(14+56*j,289+j*7,47,248-j*12,ink)+repeat(9,k=>box(19+56*j,300+j*7+k*15,36,9,'#273039')+box(23+56*j,302+j*7+k*15,5,3,(k+j)%3?light:gold)))+'</g>');
    if(file==='front.svg') return screen(420,520,300,170)+mail(880,520,300,170)+
      halo(630,706,390,56,'#30bdce')+repeat(15,i=>box(330+i*24,711,21,6,ink));
    if(file==='mid.svg') return repeat(3,i=>line('M65 '+(424+i*86)+'H1535','#81bcb9',3,.38));
  }
  if(id==='hi_home_night' && file==='mid.svg') return halo(536,332,208,244,'#f99946')+line('M533 514L496 396 548 306',ink,12)+
    line('M534 510L499 396 551 306',gold,2)+box(500,511,76,9,ink)+
    '<path d="M522 332l26-38 38-4 35 42Z" fill="#813933"/><path d="M522 332h99l-8 7h-85Z" fill="#ffdd9c"/><path d="M529 339h82l75 180H484Z" fill="#ffb75b" opacity=".14"/>'+
    halo(576,351,95,50,gold)+box(562,503,62,16,'#79493a')+box(564,505,60,9,'#ffe1a2')+
    box(914,469,36,51,'#e4c194')+line('M950 477q28 0 0 30','#e4c194',6)+
    repeat(14,i=>box(1000,132+22*i,420,3,'#65eaff',.3))+

    mail(668,403,196,106)+halo(780,521,155,27,'#47ccda');
  if(id==='hi_tunnel_breakroom' && file==='mid.svg') return box(77,202,343,255,'#553c32')+box(89,214,319,230,'#936a46')+
    repeat(6,i=>'<g transform="translate('+(101+98*(i%3))+' '+(224+104*Math.floor(i/3))+') rotate('+(i*7%13-6)+')">'+box(3,5,90,94,ink,.4)+box(0,0,89,94,i===2?'#e3c87d':'#dfded0')+box(6,13,76,8,ink)+box(7,30,30,39,'#64716f')+repeat(7,j=>box(42,30+j*7,35-j%3*4,3,ink,.53))+box(40,1,8,7,'#a32e27')+'</g>')+
    line('M440 460H1600','#28343e',6,.3)+box(1050,415,520,155,'#7e8682')+
    repeat(4,i=>box(1054+i*129,422,124,144,'#d3d2bf')+box(1065+i*129,438,44,6,'#444c4e'))+
    line('M570 180h420l-5 6H570','#acdbff',3,.55)+halo(763,335,350,210,'#4982ca');
  if(id==='hk_mira_1014' && file==='mid.svg') return line('M166 595V167H425V595','#bb8463',4,.55)+line('M180 598V182H408V598','#544258',3)+
    box(353,375,29,93,'#927357')+box(326,411,50,10,gold)+box(357,382,21,13,ink)+
    repeat(8,i=>line('M'+(550+53*i)+' 97l-8 450','#de89a3',4,.14))+
    halo(990,313,114,260,'#697bed')+screen(789,420,241,127)+
    box(632,515,38,44,'#d9bd9c')+line('M670 521q27 1 0 25','#d9bd9c',5);
  if(id==='ru_svo_terminal_f' && file==='back.svg') return halo(954,451,326,178,'#ffca82')+
    '<path d="M625 480l141-12-63-60h34l116 55 109-4 50-54h14l-14 67-67 13-270 10Z" fill="#495768"/>'+
    repeat(19,i=>box(686+i*13,478-i*.5,7,4,'#fddda0'))+repeat(32,i=>box(412+i*25,528,5,4,i%4?gold:light));
  if(id.startsWith('hi_spot_') && file==='mid.svg') return line('M239 156Q735 69 1362 139','#9ddaff',5,.18)+line('M396 135L261 411M429 130L303 387','#dbefff',15,.044)+
    halo(946,582,281,172,'#137a99')+repeat(70,i=>box(265+(i*389%1065),154+(i*157%249),2+i%6,2,'#cae8ff',.28))+
    box(740,117,119,5,'#486580')+box(763,130,8,4,gold)+box(810,130,8,4,gold);
  return '';
}

class SceneFX{
  constructor(root){
    this.root=root; root.classList.add('sfx');
    root.innerHTML=`
      <svg width="0" height="0" style="position:absolute">
        <filter id="sfx-ca" x="-5%" y="-5%" width="110%" height="110%">
          <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r"/>
          <feOffset in="r" dx="-4" dy="0" result="r2"/>
          <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" result="gb"/>
          <feOffset in="gb" dx="3" dy="0" result="gb2"/>
          <feBlend in="r2" in2="gb2" mode="screen"/>
        </filter>
      </svg>
      <div class="sfx-stage"><div class="sfx-layers"></div><div class="sfx-grade"></div></div>
      <canvas class="sfx-canvas"></canvas>
      <div class="sfx-heat"><div class="scan"></div><i class="b tl"></i><i class="b tr"></i><i class="b bl"></i><i class="b br"></i>
        <div class="rec"><b></b><span class="ts"></span></div><div class="track"></div></div>
      <div class="sfx-cutin" hidden><div class="sfx-cutin__card"><div class="sfx-cutin__art"></div><div class="sfx-cutin__shine"></div></div></div>
      <div class="sfx-paint"></div>`;
    this.cutEl=root.querySelector('.sfx-cutin'); this.cutArt=root.querySelector('.sfx-cutin__art'); this.states=new Set();
    this.stage=root.querySelector('.sfx-stage'); this.layersEl=root.querySelector('.sfx-layers');
    this.grade=root.querySelector('.sfx-grade'); this.cv=root.querySelector('.sfx-canvas'); this.ctx=this.cv.getContext('2d');
    this.heatEl=root.querySelector('.sfx-heat'); this.paint=root.querySelector('.sfx-paint');
    this.heat=0; this.reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.px=0; this.py=0; this.tx=0; this.ty=0; this.t0=performance.now(); this.parts=[]; this.flash=0;
    const mv=(x,y)=>{const r=root.getBoundingClientRect(); this.tx=((x-r.left)/r.width-.5); this.ty=((y-r.top)/r.height-.5);};
    root.addEventListener('pointermove',e=>mv(e.clientX,e.clientY));
    addEventListener('deviceorientation',e=>{ if(e.gamma!=null){this.tx=Math.max(-.5,Math.min(.5,e.gamma/40)); this.ty=Math.max(-.5,Math.min(.5,(e.beta-45)/60));}});
    new ResizeObserver(()=>this.resize()).observe(root); this.resize();
    this.grain=this.makeGrain();
    const loop=t=>{this.frame(t); this.raf=requestAnimationFrame(loop)}; this.raf=requestAnimationFrame(loop);
  }
  resize(){const r=this.root.getBoundingClientRect(), d=Math.min(devicePixelRatio||1,2); this.w=r.width; this.h=r.height; this.cv.width=r.width*d; this.cv.height=r.height*d; this.ctx.setTransform(d,0,0,d,0,0); this.place();}
  place(){ // cover-fit the 16:9 art inside any frame shape, keeping sceneDef.focus [x,y] (0..1) in view
    const W=this.w,H=this.h; if(!W||!H||!this.layersEl) return; const sw=Math.max(W,H*16/9), sh=sw*9/16, f=(this.def&&this.def.focus)||[.5,.5];
    const cl=(v,lo)=>Math.min(0,Math.max(lo,v)), L=this.layersEl.style;
    L.width=sw+'px'; L.height=sh+'px'; L.left=cl(W/2-f[0]*sw,W-sw)+'px'; L.top=cl(H/2-f[1]*sh,H-sh)+'px'; L.right='auto'; L.bottom='auto';}
  setTime(date,tz){this.clock={t:new Date(date).getTime(),at:performance.now(),tz:tz||undefined};} // game clock for the CCTV stamp
  stampText(){
    if(!this.clock){const d=new Date(); return (this.def&&this.def.stamp||'')+' '+d.toTimeString().slice(0,8);}
    const d=new Date(this.clock.t+(performance.now()-this.clock.at));
    const o={timeZone:this.clock.tz,hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'};
    const p={}; new Intl.DateTimeFormat('en-CA',o).formatToParts(d).forEach(x=>p[x.type]=x.value);
    return `${p.year}-${p.month}-${p.day} ${p.hour}:${p.minute}:${p.second}`+((this.def&&this.def.tzLabel)?' '+this.def.tzLabel:'');}
  makeGrain(){const c=document.createElement('canvas'); c.width=c.height=128; const g=c.getContext('2d'), im=g.createImageData(128,128);
    for(let i=0;i<im.data.length;i+=4){const v=Math.random()*255; im.data[i]=im.data[i+1]=im.data[i+2]=v; im.data[i+3]=22;} g.putImageData(im,0,0); return c;}
  load(def){
    this.def=def; this.layersEl.innerHTML=''; this.layerEls=[];
    def.layers.forEach(L=>{const d=document.createElement('div'); d.className='sfx-layer'; d.innerHTML=L.svg.replace('</svg>', () => dressScene(def.id, L.file) + '</svg>'); d.dataset.depth=L.depth; this.layersEl.appendChild(d); this.layerEls.push(d);});
    this.grade.style.background=def.grade||'transparent'; this.grade.style.mixBlendMode=def.gradeBlend||'soft-light';
    this.parts=[]; const f=def.fx||{};
    if(f.rain) for(let i=0;i<f.rain;i++) this.parts.push(this.rainDrop(true));
    if(f.motes) for(let i=0;i<f.motes;i++) this.parts.push(this.mote(true));
    this.flash=0; this.place(); this.applyStates(); this.paintIn();
  }
  rainDrop(init){return {k:'r',x:Math.random()*1.2-.1,y:init?Math.random():-.1,z:.3+Math.random()*.7}}
  mote(){return {k:'m',x:Math.random(),y:Math.random(),z:Math.random(),p:Math.random()*6.28}}
  paintIn(){ if(this.reduced) return; const p=this.paint; p.classList.remove('go'); void p.offsetWidth; p.classList.add('go'); }
  setHeat(h){this.heat=h; this.root.dataset.heat=h;}
  setReducedMotion(b){this.reduced=b}
  setStates(list){this.states=new Set(list||[]); this.applyStates();}
  applyStates(){ this._apply(this.layersEl,this.states); }
  _apply(root,on){ const has=v=>v.split(/\s+/).some(t=>on.has(t));
    root.querySelectorAll('[data-state]').forEach(e=>e.style.display=has(e.dataset.state)?'':'none');
    root.querySelectorAll('[data-state-not]').forEach(e=>e.style.display=has(e.dataset.stateNot)?'none':''); }
  cutin(def,opts={}){
    this.closeCutin(true); const el=this.cutEl, card=el.firstElementChild;
    this.cutArt.innerHTML=def.svg; this.cutDef=def; this._apply(this.cutArt,new Set(opts.states||def.states||[])); el.hidden=false; el.dataset.id=def.id||'';
    const f=opts.from||def.from||[.5,.5]; card.style.transformOrigin=`${f[0]*100}% ${f[1]*100}%`;
    el.classList.remove('is-out'); void el.offsetWidth; el.classList.add('is-in');
    return new Promise(r=>this._cutDone=r); }
  closeCutin(instant){ const el=this.cutEl; if(!el||el.hidden) return; const done=()=>{el.hidden=true; el.classList.remove('is-in','is-out'); this.cutArt.innerHTML=''; this.cutDef=null; const r=this._cutDone; this._cutDone=null; r&&r();};
    if(instant||this.reduced){done();return;} el.classList.add('is-out'); setTimeout(done,260); }
  frame(t){
    const dt=Math.min(.05,(t-(this.last||t))/1000); this.last=t; const time=(t-this.t0)/1000, f=(this.def&&this.def.fx)||{};
    // camera: parallax + slow drift (alive fixed screen)
    const k=this.reduced?0:1; this.px+=(this.tx-this.px)*.06; this.py+=(this.ty-this.py)*.06;
    const dx=(Math.sin(time*.13)*.15+this.px)*k, dy=(Math.cos(time*.11)*.1+this.py)*k;
    (this.layerEls||[]).forEach(el=>{const d=+el.dataset.depth; el.style.transform=`translate3d(${-dx*d*40}px,${-dy*d*24}px,0) scale(${1.06+d*.02})`;});
    // animated SVG hooks: [data-flicker], [data-blink], [data-pulse]
    if(!this.reduced && this.layersEl){ const scope=[this.layersEl,this.cutArt];
      scope.flatMap(n=>[...n.querySelectorAll('[data-flicker]')]).forEach((e,i)=>{const n=Math.sin(time*31+i*7)*Math.sin(time*7.3+i); e.style.opacity=n>.93?.35:1;});
      scope.flatMap(n=>[...n.querySelectorAll('[data-blink]')]).forEach((e,i)=>{e.style.opacity=(Math.sin(time*(.7+i%5*.3)+i)>.2)?1:.15;});
      scope.flatMap(n=>[...n.querySelectorAll('[data-pulse]')]).forEach((e,i)=>{e.style.opacity=.75+.25*Math.sin(time*2+i);});
    }
    // canvas fx
    const c=this.ctx, W=this.w, H=this.h; c.clearRect(0,0,W,H);
    if(f.lightning && !this.reduced){ if(Math.random()<dt*f.lightning) this.flash=1; if(this.flash>0){c.fillStyle=`rgba(210,225,255,${this.flash*.45})`; c.fillRect(0,0,W,H); this.flash-=dt*3;} }
    for(const p of this.parts){
      if(p.k==='r'){ if(!this.reduced){p.y+=dt*(1.4+p.z*1.6); p.x+=dt*(f.wind||.08);} if(p.y>1.05){Object.assign(p,this.rainDrop(false)); if(f.splash&&Math.random()<.5) this.parts.push({k:'s',x:p.x,y:f.splash[0]+Math.random()*(f.splash[1]-f.splash[0]),a:1});}
        c.strokeStyle=`rgba(190,205,225,${.18+p.z*.3})`; c.lineWidth=p.z*1.4; c.beginPath(); c.moveTo(p.x*W,p.y*H); c.lineTo((p.x-(f.wind||.08)*.03)*W,(p.y-.035*p.z)*H); c.stroke(); }
      else if(p.k==='s'){ p.a-=dt*4; c.strokeStyle=`rgba(200,215,235,${Math.max(0,p.a)*.5})`; c.beginPath(); c.ellipse(p.x*W,p.y*H,(1-p.a)*8+1,(1-p.a)*2+.5,0,0,6.28); c.stroke(); }
      else if(p.k==='m'){ if(!this.reduced){p.y-=dt*.008*(p.z+.2); p.x+=Math.sin(time*.5+p.p)*dt*.004; if(p.y<0)p.y=1;}
        const a=(.25+.25*Math.sin(time*1.5+p.p))*(f.moteAlpha||1); c.fillStyle=(f.moteColor||'rgba(255,220,160,')+a+')'; c.beginPath(); c.arc(p.x*W,p.y*H,.6+p.z*1.6,0,6.28); c.fill(); }
    }
    this.parts=this.parts.filter(p=>p.k!=='s'||p.a>0);
    // vignette + grain
    const vg=c.createRadialGradient(W/2,H/2,H*.35,W/2,H/2,H*.95); vg.addColorStop(0,'rgba(0,0,0,0)'); vg.addColorStop(1,`rgba(0,0,0,${.45+this.heat*.08})`); c.fillStyle=vg; c.fillRect(0,0,W,H);
    c.globalCompositeOperation='overlay'; c.fillStyle=c.createPattern(this.grain,'repeat'); c.save(); c.translate(Math.random()*128|0,Math.random()*128|0); c.fillRect(-128,-128,W+256,H+256); c.restore();
    c.globalCompositeOperation='source-over';
    if(this.heat>=3 && !this.reduced && Math.random()<.08){ const y=Math.random()*H; c.drawImage(this.cv,0,y*2,W*2,10,(Math.random()-.5)*24,y,W,5); }
    const ts=this.root.querySelector('.ts'); if(ts) ts.textContent=this.stampText();
  }
}
window.SceneFX=SceneFX;
})();
