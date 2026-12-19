# Generates scenes.js (layered SVG scene defs) — v0.2 "Neo-Noir Diorama"
import json, random
R=random.Random(1014)
def S(inner,pid): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">{inner}</svg>'
def lg(id,stops,x2=0,y2=1): return f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+'</linearGradient>'
def rg(id,stops,cx=.5,cy=.5,r=.5): return f'<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+'</radialGradient>'
BLUR=lambda id,s: f'<filter id="{id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{s}"/></filter>'
scenes=[]

# ---------- 1. Kunia, Oahu — dusk ----------
p='ku'
back=S(f'''<defs>{lg(p+'sky',[(0,'#2B2350',1),(.45,'#8A3F62',1),(.75,'#F08A4B',1),(1,'#FFD08A',1)])}{rg(p+'sun',[(0,'#FFE7B0',1),(.3,'#FFB366',.6),(1,'#FF8040',0)])}</defs>
<rect width="1600" height="900" fill="url(#{p}sky)"/><circle cx="1120" cy="470" r="380" fill="url(#{p}sun)"/><circle cx="1120" cy="470" r="46" fill="#FFF1CC"/>
<path d="M0 470 L120 380 L230 420 L360 300 L470 360 L610 260 L760 350 L900 320 L1040 400 L1600 430 L1600 560 L0 560Z" fill="#4A3358" opacity=".85"/>
<path d="M0 520 L200 450 L420 480 L700 430 L1000 480 L1300 450 L1600 500 L1600 600 L0 600Z" fill="#3A2E4A"/>''',p)
mid=S(f'''<defs>{lg(p+'soil',[(0,'#8C3A2A',1),(1,'#5A2218',1)])}{lg(p+'grass',[(0,'#5C8A55',1),(1,'#2E5236',1)])}</defs>
<path d="M0 560 L1600 540 L1600 900 L0 900Z" fill="url(#{p}soil)"/>
{''.join(f'<path d="M800 545 L{-400+i*170} 900" stroke="#3E5A2E" stroke-width="{6+abs(i-14)*.6:.1f}" opacity=".9"/>' for i in range(29))}
<path d="M560 600 Q800 470 1080 600Z" fill="url(#{p}grass)"/>
<rect x="745" y="540" width="120" height="62" fill="#B8B0A2"/><rect x="745" y="540" width="120" height="8" fill="#D9D2C4"/><rect x="790" y="565" width="30" height="37" fill="#1A1A22"/>
<rect x="840" y="555" width="14" height="10" fill="#FFC870" data-pulse=""/>''',p)
front=S(f'''<defs>{rg(p+'lamp',[(0,'#FFC870',.8),(1,'#FFC870',0)])}</defs>
<circle cx="1330" cy="560" r="160" fill="url(#{p}lamp)" data-pulse=""/><rect x="1326" y="560" width="8" height="340" fill="#16121C"/><rect x="1300" y="552" width="56" height="12" rx="4" fill="#16121C"/><rect x="1310" y="562" width="36" height="5" fill="#FFE3A8"/>
{''.join(f'<rect x="{x}" y="700" width="5" height="200" fill="#16121C"/>' for x in range(0,1600,46))}
<path d="M0 712 L1600 712" stroke="#16121C" stroke-width="3"/><path d="M0 760 L1600 760" stroke="#16121C" stroke-width="3"/>
<path d="M0 712 {''.join(f"L{x} {706+(x//23%2)*8}" for x in range(0,1600,23))}" stroke="#16121C" stroke-width="2" fill="none"/>
<g fill="#120E18"><rect x="140" y="300" width="14" height="600"/>{''.join(f'<ellipse cx="147" cy="300" rx="150" ry="16" transform="rotate({a} 147 300) translate(120 0)"/>' for a in (-150,-120,-80,-40,-10,20,50))}</g>''',p)
scenes.append(dict(id='hi_kunia_dusk',title={'ja':'クニア・夕暮れ','en':'Kunia, dusk'},stamp='HI 2013-05-17',
  layers=[dict(svg=back,depth=.15),dict(svg=mid,depth=.45),dict(svg=front,depth=1)],
  fx=dict(motes=60,moteColor='rgba(255,215,150,'),grade='linear-gradient(180deg,rgba(80,40,120,.25),rgba(255,150,80,.15))'))

# ---------- 2. Mira room 1014 — thunderstorm night ----------
p='mr'
towers=''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{520-y}" fill="{c}"/>'+''.join(f'<rect x="{x+6+j*14}" y="{yy}" width="7" height="5" fill="{R.choice(["#FFD08A","#9FE7F0","#F7F7F2","#FF8FC0"])}" {"data-blink" if R.random()<.08 else ""}/>' for yy in range(y+10,500,16) for j in range((w-10)//14) if R.random()<.28)
  for x,y,w,c in [(R.randint(0,1500),R.randint(120,330),R.randint(50,110),R.choice(['#141A2C','#1A2236','#0F1424'])) for _ in range(30)])
back=S(f'''<defs>{lg(p+'sky',[(0,'#0B1020',1),(1,'#2A2346',1)])}</defs><rect width="1600" height="900" fill="url(#{p}sky)"/>{towers}
<path d="M0 500 {''.join(f"Q{x+40} {440+R.randint(0,40)} {x+80} 500 " for x in range(0,1600,80))} L1600 900 L0 900Z" fill="#0E2A22"/>
<path d="M0 540 {''.join(f"Q{x+30} {500+R.randint(0,30)} {x+60} 540 " for x in range(0,1600,60))} L1600 900 L0 900Z" fill="#0A1F19"/>''',p)
mid=S(f'''<defs>{lg(p+'wall',[(0,'#1C2338',1),(1,'#111626',1)])}{rg(p+'lampg',[(0,'#FFB45C',.9),(.4,'#FF9A40',.35),(1,'#FF9A40',0)])}{rg(p+'scr',[(0,'#7FE6F2',.7),(1,'#3FC8D6',0)])}{lg(p+'desk',[(0,'#5A4A44',1),(1,'#2E2624',1)])}{lg(p+'pil',[(0,'#F2EEE4',1),(1,'#B8B4AE',1)])}</defs>
<path d="M0 0 H1600 V900 H0Z M560 110 H1300 V520 H560Z" fill="url(#{p}wall)" fill-rule="evenodd"/>
<rect x="560" y="110" width="740" height="410" fill="none" stroke="#2C3550" stroke-width="18"/><rect x="924" y="110" width="12" height="410" fill="#2C3550"/>
<path d="M520 90 L610 90 L595 560 L505 560Z" fill="#3A2C3E"/><path d="M1250 90 L1340 90 L1355 560 L1265 560Z" fill="#3A2C3E"/>
<rect x="150" y="150" width="290" height="450" fill="#262E46"/><rect x="168" y="168" width="254" height="432" fill="#1E253A"/><circle cx="398" cy="400" r="8" fill="#C9B07A"/>
{''.join(f'<rect x="{160+i*68}" y="{560-(i%2)*5}" width="86" height="40" rx="18" fill="url(#{p}pil)"/>' for i in range(4))}
<rect x="0" y="600" width="1600" height="300" fill="#141022"/>
<circle cx="1420" cy="400" r="240" fill="url(#{p}lampg)" data-flicker=""/><path d="M1390 350 L1450 350 L1465 410 L1375 410Z" fill="#FFD49A"/><rect x="1416" y="410" width="8" height="150" fill="#1A1414"/>
<rect x="520" y="560" width="820" height="30" fill="url(#{p}desk)"/><rect x="545" y="590" width="20" height="310" fill="#120E10"/><rect x="1295" y="590" width="20" height="310" fill="#120E10"/>
<ellipse cx="890" cy="480" rx="280" ry="160" fill="url(#{p}scr)" data-pulse=""/>
<path d="M770 400 L1010 400 L1020 556 L760 556Z" fill="#0C0E14"/><path d="M781 411 L999 411 L1008 545 L772 545Z" fill="#2FA7B6"/>
{''.join(f'<rect x="796" y="{424+k*15}" width="{R.randint(60,180)}" height="5" fill="#E8FCFF" opacity=".85"/>' for k in range(7))}
<rect x="740" y="554" width="300" height="9" fill="#8A97A8"/>
<path d="M1050 478 L1180 478 L1186 556 L1044 556Z" fill="#0C0E14"/><path d="M1058 486 L1172 486 L1176 548 L1053 548Z" fill="#3BB37A" opacity=".8"/>
<path d="M600 506 L700 506 L705 556 L595 556Z" fill="#0C0E14"/><path d="M606 512 L694 512 L698 550 L602 550Z" fill="#6A5BD8" opacity=".7"/>
<path d="M1000 563 C1060 650 940 720 1020 900" stroke="#C9A227" stroke-width="4" fill="none"/><path d="M1150 563 C1170 680 1250 720 1210 900" stroke="#0A0A0A" stroke-width="5" fill="none"/>
<ellipse cx="1240" cy="552" rx="64" ry="9" fill="#C9CCD2"/><circle cx="1225" cy="546" r="13" fill="#E8E4D8"/><rect x="1258" y="538" width="28" height="11" fill="#7A3A2A"/>''',p)
front=S(f'''<defs>{lg(p+'hood',[(0,'#FF4A50',1),(1,'#9A1E24',1)])}</defs>
<path d="M440 900 L490 560 Q560 500 630 560 L690 900Z" fill="url(#{p}hood)"/><path d="M490 560 Q560 500 630 560 L615 600 Q560 552 505 600Z" fill="#5A0E12" opacity=".7"/>
<rect x="900" y="800" width="760" height="140" rx="40" fill="#2A2238"/><path d="M900 820 Q1100 780 1300 820 T 1660 810 L1660 940 L900 940Z" fill="#3A3150"/>''',p)
scenes.append(dict(id='hk_mira_1014',title={'ja':'ミラホテル 1014号室','en':'Mira Hotel, room 1014'},stamp='HK 2013-06-10',
  layers=[dict(svg=back,depth=.1),dict(svg=mid,depth=.5),dict(svg=front,depth=1.1)],
  fx=dict(lightning=.12,motes=25,moteColor='rgba(180,230,255,',moteAlpha=.6),grade='radial-gradient(ellipse at 35% 60%,rgba(63,200,214,.12),rgba(20,10,40,.35))'))

# ---------- 3. Nathan Road — rain ----------
p='nr'
cols=['#FF3D8B','#3FE0F0','#FFB347','#E0393E','#B26BFF','#5CFF9D']
signs=''
for i in range(16):
    x=R.randint(0,1500); y=R.randint(40,420); w=R.randint(50,170); h=R.randint(40,130); c=R.choice(cols)
    sh=''.join(f'<rect x="{x+12+j*(w-24)/3:.0f}" y="{y+14}" width="{(w-24)/3-8:.0f}" height="{h-28}" rx="3" fill="{c}" opacity=".85"/>' for j in range(3)) if R.random()<.6 else f'<circle cx="{x+w/2}" cy="{y+h/2}" r="{min(w,h)/2-12}" fill="none" stroke="{c}" stroke-width="7"/>'
    signs+=f'<g {"data-flicker" if R.random()<.3 else ""}><rect x="{x-30}" y="{y-30}" width="{w+60}" height="{h+60}" fill="{c}" opacity=".22" filter="url(#{p}b)"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#0A0C14" stroke="{c}" stroke-width="5"/>{sh}</g>'
back=S(f'''<defs>{lg(p+'sky',[(0,'#05060C',1),(1,'#1B1436',1)])}</defs><rect width="1600" height="900" fill="url(#{p}sky)"/>
{''.join(f'<rect x="{x}" y="{R.randint(0,80)}" width="{w}" height="700" fill="{R.choice(["#0D1020","#121630","#0A0C18"])}"/>' for x,w in [(i*140-20,150) for i in range(12)])}''',p)
mid=S(f'''<defs>{BLUR(p+'b',18)}{lg(p+'road',[(0,'#141428',1),(1,'#06060C',1)])}{BLUR(p+'r',6)}</defs>{signs}
<rect y="640" width="1600" height="260" fill="url(#{p}road)"/>
<g opacity=".55" filter="url(#{p}r)" transform="translate(0 1290) scale(1 -1)" data-pulse="">{signs}</g>
{''.join(f'<rect x="{x}" y="760" width="90" height="10" fill="#C9C2A0" opacity=".5"/>' for x in range(40,1600,200))}''',p)
front=S(f'''<defs>{lg(p+'bus',[(0,'#C9312F',1),(1,'#7A1A1A',1)])}{rg(p+'hl',[(0,'#FFF6D0',.9),(1,'#FFF6D0',0)])}</defs>
<rect x="980" y="420" width="560" height="300" rx="18" fill="url(#{p}bus)"/>
{''.join(f'<rect x="{1000+k*104}" y="446" width="90" height="70" rx="6" fill="#FFD9A0" opacity=".85"/><rect x="{1000+k*104}" y="550" width="90" height="70" rx="6" fill="#2A2238"/>' for k in range(5))}
<circle cx="1010" cy="690" r="120" fill="url(#{p}hl)"/><circle cx="1010" cy="690" r="16" fill="#FFF6D0"/>
<rect x="1040" y="700" width="70" height="40" rx="20" fill="#0A0A10"/><rect x="1400" y="700" width="70" height="40" rx="20" fill="#0A0A10"/>
<g fill="#07070C"><rect x="372" y="560" width="46" height="220" rx="16"/><circle cx="395" cy="540" r="22"/><path d="M300 548 Q395 470 490 548Z"/><rect x="393" y="500" width="4" height="60"/></g>''',p)
scenes.append(dict(id='hk_nathan_rain',title={'ja':'彌敦道・雨','en':'Nathan Road, rain'},stamp='HK 2013-06-23',
  layers=[dict(svg=back,depth=.1),dict(svg=mid,depth=.5),dict(svg=front,depth=1)],
  fx=dict(rain=260,wind=.12,splash=[.74,.98],lightning=0),grade='linear-gradient(180deg,rgba(255,60,140,.10),rgba(40,200,230,.12))',gradeBlend='screen'))

# ---------- 4. Sheremetyevo Terminal F ----------
p='sv'
rings=''.join(f'<ellipse cx="{800+(c-3)*240*s:.0f}" cy="{60+ (1-s)*250:.0f}" rx="{60*s:.0f}" ry="{18*s:.0f}" fill="none" stroke="#F4FFE6" stroke-width="{6*s:.1f}" data-flicker=""/>' for s in (1,.72,.52,.38) for c in range(7))
back=S(f'''<defs>{lg(p+'sky',[(0,'#B9C6CF',1),(1,'#E6ECEE',1)])}</defs><rect width="1600" height="900" fill="url(#{p}sky)"/>
<rect y="470" width="1600" height="430" fill="#5E6670"/><rect y="520" width="1600" height="6" fill="#E8E4D8" opacity=".5"/>
<g fill="#F2F4F5"><path d="M500 430 L1100 420 L1160 400 L1175 420 L1210 424 L1170 440 L540 450Z"/><path d="M1130 424 L1180 330 L1210 330 L1190 424Z"/></g><rect x="1180" y="340" width="26" height="40" fill="#1F3A78"/>''',p)
mid=S(f'''<defs>{lg(p+'ceil',[(0,'#7F8A80',1),(1,'#B3BCA8',1)])}{lg(p+'wall',[(0,'#8E8B7E',1),(1,'#5C5A52',1)])}{lg(p+'floor',[(0,'#A7A99A',1),(1,'#4C4E4A',1)])}{BLUR(p+'b',8)}</defs>
<path d="M0 0 H1600 V900 H0Z M420 330 H1180 V560 H420Z" fill="url(#{p}wall)" fill-rule="evenodd"/>
<path d="M0 0 H1600 L1180 330 H420Z" fill="url(#{p}ceil)"/><g filter="url(#{p}b)" opacity=".7">{rings}</g>{rings}
<path d="M0 900 L420 560 H1180 L1600 900Z" fill="url(#{p}floor)"/>
{''.join(f'<rect x="{420+i*95}" y="330" width="6" height="230" fill="#3A3C38"/>' for i in range(9))}
<path d="M1240 220 L1500 130 L1500 330 L1240 380Z" fill="#101410"/>
{''.join(f'<path d="M1256 {244+k*20} L1484 {160+k*27} L1484 {170+k*27} L1256 {252+k*20}Z" fill="{"#E0393E" if k==3 else "#F2A541"}" opacity=".9" {"data-blink" if k==3 else ""}/>' for k in range(6))}
<g><rect x="300" y="150" width="8" height="40" fill="#1A1A1A"/><circle cx="304" cy="198" r="24" fill="#1A1A1A"/><circle cx="310" cy="204" r="6" fill="#E0393E" data-blink=""/></g>''',p)
seats=''
for row,(y,s) in enumerate(((800,1),(690,.75),(620,.55))):
    for side in (-1,1):
        for i in range(5):
            x=800+side*(260+i*120)*s-(60*s if side<0 else 0)
            seats+=f'<rect x="{x:.0f}" y="{y-70*s:.0f}" width="{100*s:.0f}" height="{70*s:.0f}" rx="{8*s:.0f}" fill="#1F2A44"/><rect x="{x:.0f}" y="{y:.0f}" width="{100*s:.0f}" height="{14*s:.0f}" fill="#3A4A63"/>'
front=S(f'''{seats}<g fill="#22242A"><rect x="600" y="600" width="34" height="120" rx="12"/><circle cx="617" cy="585" r="16"/></g>''',p)
scenes.append(dict(id='ru_svo_terminal_f',title={'ja':'シェレメチェヴォ乗継区域','en':'Sheremetyevo transit zone'},stamp='SVO 2013-06-24',
  layers=[dict(svg=back,depth=.1),dict(svg=mid,depth=.45),dict(svg=front,depth=1)],
  fx=dict(motes=90,moteColor='rgba(240,255,230,',moteAlpha=.5),grade='linear-gradient(180deg,rgba(185,200,166,.25),rgba(40,60,50,.35))',gradeBlend='multiply'))

import os
OUT='/mnt/project-files/snowden-game/assets/art/scenes/'
for sc in scenes:
    os.makedirs(OUT+sc['id'],exist_ok=True)
    meta={k:v for k,v in sc.items() if k!='layers'}; meta['layers']=[]
    for L,name in zip(sc['layers'],['back','mid','front']):
        open(OUT+sc['id']+f'/{name}.svg','w').write(L['svg']); meta['layers'].append({'file':name+'.svg','depth':L['depth']})
    meta.update(version='0.2.0',viewBox=[1600,900],bleed='4% each edge (layers drawn edge to edge, renderer scales 1.06+)')
    json.dump(meta,open(OUT+sc['id']+'/scene.json','w'),indent=2,ensure_ascii=False)
open('/home/user/fx/scenes.js','w').write('window.SCENES='+json.dumps(scenes,ensure_ascii=False)+';')
import os
OUT='/mnt/project-files/snowden-game/assets/art/scenes/'
for sc in scenes:
    os.makedirs(OUT+sc['id'],exist_ok=True)
    meta={k:v for k,v in sc.items() if k!='layers'}; meta['layers']=[]
    for L,name in zip(sc['layers'],['back','mid','front']):
        open(OUT+sc['id']+f'/{name}.svg','w').write(L['svg']); meta['layers'].append({'file':name+'.svg','depth':L['depth']})
    meta.update(version='0.2.0',viewBox=[1600,900],bleed='4% each edge (layers drawn edge to edge, renderer scales 1.06+)')
    json.dump(meta,open(OUT+sc['id']+'/scene.json','w'),indent=2,ensure_ascii=False)
print(len(open('/home/user/fx/scenes.js').read())//1024,'KB')
