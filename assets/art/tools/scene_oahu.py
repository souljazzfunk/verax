import json, os, sys
sys.path.insert(0,'/home/user/fx'); from lib import *
OUT='/mnt/project-files/snowden-game/assets/art/scenes/hi_oahu_day/'; os.makedirs(OUT,exist_ok=True)
p='od'
back=S(f'''<defs>{lg(p+'s',[(0,'#4E9AD0',1),(.7,'#BFE2F0',1),(1,'#F4EED8',1)])}</defs><rect width="1600" height="900" fill="url(#{p}s)"/>
{''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx*.3:.0f}" fill="#FFFFFF" opacity=".75"/>' for x,y,rx in ((300,120,140),(380,100,90),(1100,160,180),(1220,140,100)))}
<path d="M0 420 L180 260 L330 330 L470 210 L620 300 L760 240 L900 330 L1100 250 L1300 340 L1600 290 L1600 560 L0 560Z" fill="#5E8C6A"/>
<path d="M0 470 L250 400 L520 440 L800 390 L1100 450 L1400 410 L1600 440 L1600 600 L0 600Z" fill="#3E6E4E"/>
<rect y="560" width="1600" height="80" fill="#8C8A84"/>{''.join(f'<rect x="{x}" y="590" width="60" height="6" fill="#F4EED8"/>' for x in range(40,1600,140))}
{''.join(f'<g><rect x="{x}" y="{y}" width="{w}" height="38" rx="12" fill="{c}"/><rect x="{x+w*.2:.0f}" y="{y-20}" width="{w*.55:.0f}" height="26" rx="8" fill="{c}"/><rect x="{x+w*.25:.0f}" y="{y-16}" width="{w*.45:.0f}" height="16" fill="#BFE2F0" opacity=".8"/></g>' for x,y,w,c in ((120,548,150,'#C9312F'),(420,552,140,'#F2F2EE'),(980,548,160,'#3B6AA0'),(1300,552,150,'#D8C38A')))}''')
palm=lambda x,y,s: f'<g fill="#1E4A32"><path d="M{x} 900 Q{x+10*s} {y+200*s} {x+30*s} {y}" stroke="#5A4634" stroke-width="{14*s}" fill="none"/>'+''.join(f'<ellipse cx="{x+30*s}" cy="{y}" rx="{120*s}" ry="{16*s}" transform="rotate({a} {x+30*s} {y}) translate({90*s} 0)"/>' for a in (-170,-140,-100,-60,-25,5,35))+'</g>'
mid=S(f'''{palm(1420,180,1.1)}{palm(140,260,.8)}
<path d="M0 0 H1600 V120 H0Z" fill="#E8DCC0"/>{''.join(f'<path d="M{x} 120 l60 0 l-30 50z" fill="{"#C9312F" if (x//120)%2 else "#F4EED8"}"/>' for x in range(0,1600,60))}
<path d="M0 120 H1600 V170 Q800 190 0 170Z" fill="#E8DCC0" opacity=".0"/>
<rect x="0" y="660" width="1600" height="240" fill="#B8A688"/>{''.join(f'<rect x="{x}" y="660" width="4" height="240" fill="#A08E70"/>' for x in range(0,1600,100))}
<ellipse cx="800" cy="690" rx="420" ry="40" fill="#000" opacity=".12"/>
<rect x="420" y="560" width="760" height="22" rx="6" fill="#F2F2EE"/><rect x="780" y="582" width="40" height="300" fill="#C8C8C0"/><rect x="680" y="870" width="240" height="14" rx="6" fill="#C8C8C0"/>
{glow(p,760,500,200,'#3FC8D6',.25,'data-pulse=""')}<path d="M640 420 L880 420 L892 556 L628 556Z" fill="#1A1C22"/><path d="M652 432 L868 432 L878 544 L642 544Z" fill="#2FA7B6"/>
{''.join(f'<rect x="666" y="{446+k*14}" width="{R.randint(60,170)}" height="5" fill="#E8FCFF" opacity=".85"/>' for k in range(6))}
<rect x="610" y="554" width="300" height="9" fill="#8A97A8"/>
<g><rect x="960" y="480" width="56" height="80" rx="6" fill="#E8D8B0" opacity=".85"/><rect x="960" y="480" width="56" height="20" fill="#5A3A24" opacity=".6"/><rect x="984" y="440" width="6" height="50" fill="#E0393E"/></g>
<g data-state="phone_off"><rect x="1060" y="530" width="44" height="26" rx="5" fill="#0B0E14"/></g>''')
front=S(f'''<g fill="#2E2620"><rect x="250" y="640" width="160" height="20" rx="8"/><rect x="262" y="660" width="12" height="240"/><rect x="386" y="660" width="12" height="240"/><rect x="250" y="520" width="18" height="140"/></g>
<g fill="#E87AA0">{''.join(f'<circle cx="{x}" cy="{y}" r="10"/>' for x,y in ((1490,620),(1520,600),(1540,640),(1470,650)))}</g><g fill="#2E6A3A"><ellipse cx="1510" cy="700" rx="120" ry="60"/></g>''')
meta=dict(id='hi_oahu_day',title={'ja':'オアフ・昼の屋外カフェ','en':'Oahu, an open-air café by day'},stamp='OAHU 2013-05-16',tzLabel='HST',focus=[.5,.5],
  fx=dict(motes=40,moteColor='rgba(255,250,220,',moteAlpha=.5),grade='linear-gradient(180deg,rgba(255,240,200,.18),rgba(255,200,140,.08))',gradeBlend='soft-light',states=['phone_off'],version='0.3.1',viewBox=[1600,900],layers=[])
for svg_,n,d in ((back,'back',.12),(mid,'mid',.5),(front,'front',1.05)):
    open(OUT+n+'.svg','w').write(svg_); meta['layers'].append({'file':n+'.svg','depth':d})
json.dump(meta,open(OUT+'scene.json','w'),indent=2,ensure_ascii=False)
