# R2 art (v0.6): HKG/SVO counters, HK hiding flats + atmosphere, Mira escape, Hawaii comms spots,
# Moscow lounge, prologue slides. Writes scenes/<id>/ and cutins/<id>.svg. No readable text anywhere.
import json, os, sys, math, random
sys.path.insert(0,'/home/user/fx'); from lib import *
ART='/mnt/project-files/snowden-game/assets/art/'
SC=[]; CI={}
def add(id,title,stamp,tz,focus,layers,fx=None,grade='',blend='soft-light'):
    SC.append(dict(id=id,title=title,stamp=stamp,tzLabel=tz,focus=focus,fx=fx or {},grade=grade,gradeBlend=blend,
        layers=[dict(svg=l,depth=d) for l,d in zip(layers,(.12,.5,1.05))],
        states=sorted(set(__import__('re').findall(r'data-state(?:-not)?="([^"]+)"',''.join(layers))))))
def C(id,body,bg=('#141B2B','#05070B'),title=''):
    gid='bg'+id
    CI[id]=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" preserveAspectRatio="xMidYMid slice"><title>{title}</title><defs>{rg(gid,[(0,bg[0],1),(1,bg[1],1)],.45,.4,.8)}</defs><rect width="960" height="540" fill="url(#{gid})"/>{body}</svg>'
Rr=random.Random(2026)
def lines(x,y,w,n,gap=18,c='#E8FCFF',h=6,op=.85):
    return ''.join(f'<rect x="{x}" y="{y+k*gap}" width="{w*Rr.uniform(.35,1):.0f}" height="{h}" rx="2" fill="{c}" opacity="{op}"/>' for k in range(n))
def P(pts): return 'M'+' L'.join(f'{x:.0f} {y:.0f}' for x,y in pts)+'Z'
def hood_back(x,y,s=1):
    """hero from behind: red hood + shoulders (never a face)"""
    return (f'<g><path d="M{x-150*s} {y} Q{x-150*s} {y-170*s} {x-60*s} {y-200*s} L{x+60*s} {y-200*s} Q{x+150*s} {y-170*s} {x+150*s} {y}Z" fill="#7A1C22"/>'
            f'<path d="M{x-70*s} {y-190*s} Q{x-80*s} {y-330*s} {x} {y-340*s} Q{x+80*s} {y-330*s} {x+70*s} {y-190*s}Z" fill="#E0393E"/>'
            f'<path d="M{x-40*s} {y-300*s} Q{x} {y-320*s} {x+40*s} {y-300*s}" stroke="#A82A30" stroke-width="{6*s}" fill="none"/>'
            f'<path d="M{x-70*s} {y-190*s} Q{x} {y-160*s} {x+70*s} {y-190*s}" stroke="#A82A30" stroke-width="{8*s}" fill="none"/></g>')
def rainglass(x,y,w,h,n=60,attr='data-state="rain"',col='#DDEBF2'):
    o=f'<g {attr}><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#9FB4C4" opacity=".14"/>'
    for i in range(n):
        xx=x+Rr.random()*w; yy=y+Rr.random()*h*.9; L=Rr.uniform(12,50)
        o+=f'<path d="M{xx:.0f} {yy:.0f} q{Rr.uniform(-3,3):.1f} {L*.5:.0f} {Rr.uniform(-2,2):.1f} {L:.0f}" stroke="{col}" stroke-width="{Rr.uniform(1.2,2.6):.1f}" opacity="{Rr.uniform(.35,.7):.2f}" fill="none"/>'
        if i%3==0: o+=f'<circle cx="{xx:.0f}" cy="{yy+L:.0f}" r="{Rr.uniform(2,4):.1f}" fill="{col}" opacity=".6"/>'
    return o+'</g>'
def towers(x0,x1,ybase,hmin,hmax,cols,lit='#FFD9A0',seed=1,wmin=60,wmax=140,litp=.35,laundry=False):
    r=random.Random(seed); o=''; x=x0
    while x<x1:
        w=r.randint(wmin,wmax); h=r.randint(hmin,hmax); c=r.choice(cols)
        o+=f'<rect x="{x}" y="{ybase-h}" width="{w}" height="{h}" fill="{c}"/>'
        for yy in range(ybase-h+14,ybase-10,22):
            for xx in range(x+8,x+w-12,18):
                if r.random()<litp: o+=f'<rect x="{xx}" y="{yy}" width="10" height="12" fill="{r.choice([lit,lit,"#BFE6F0","#F7C27A"])}" opacity="{r.uniform(.55,.95):.2f}"/>'
                if laundry and r.random()<.06: o+=f'<rect x="{xx-2}" y="{yy+12}" width="14" height="4" fill="{r.choice(["#E0393E","#F7F7F2","#3FC8D6","#F2A541"])}" opacity=".7"/>'
        x+=w+r.randint(2,14)
    return o
def ac_units(x0,x1,y0,y1,seed=3,c='#5A6266'):
    r=random.Random(seed); return ''.join(f'<rect x="{r.randint(x0,x1)}" y="{r.randint(y0,y1)}" width="26" height="18" fill="{c}"/>' for _ in range(18))

# =====================================================================
# 1. Immigration counters — HKG exit (warm-cyan, cleared) and SVO arrival (cold, denied). Same composition.
# =====================================================================
def counter(p, hk):
    wall=('#2E4A52','#16262C') if hk else ('#2E3138','#121418')
    glassC='#9FE7F0' if hk else '#B8C4CC'
    back=S(f'''<defs>{lg(p+'w',[(0,wall[0],1),(1,wall[1],1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>
''' + (f'''<rect x="0" y="60" width="1600" height="330" fill="#6E8C98" opacity=".5"/>{''.join(f'<rect x="{x}" y="60" width="12" height="330" fill="#22363E"/>' for x in range(0,1600,200))}
<path d="M1150 300 L1330 280 L1380 210 L1400 214 L1380 286 L1480 284 L1480 300 L1160 316Z" fill="#DCE4E8" opacity=".8"/>
{rainglass(0,60,1600,330,140,'')}''' if hk else f'''<rect x="0" y="60" width="1600" height="330" fill="#1A1E26"/>{''.join(f'<rect x="{x}" y="70" width="180" height="300" fill="#262C36"/>' for x in range(40,1600,220))}
{''.join(fluor(x,92,140,'') for x in range(60,1600,220))}''') + f'''
<rect y="390" width="1600" height="510" fill="{wall[1]}"/>''')
    lamp_on = '#3FC8D6' if hk else '#B8C4CC'
    booth=f'''
<rect x="300" y="110" width="640" height="56" rx="6" fill="#0E1418"/><rect x="316" y="122" width="608" height="32" rx="4" fill="{'#1D3A42' if hk else '#2A2E34'}"/>
<g><rect x="342" y="130" width="40" height="16" rx="3" fill="{lamp_on}" opacity=".85"/><rect x="396" y="132" width="250" height="12" rx="3" fill="#E8FCFF" opacity=".25"/></g>
<rect x="320" y="166" width="600" height="300" fill="#0B1014"/>
<rect x="336" y="176" width="568" height="280" fill="{'#1C3238' if hk else '#1E2228'}"/>
{glow(p,560,330,220,'#3FC8D6' if hk else '#7FA0B4',.55,'data-pulse=""')}
{seated(560,470,1.15,'#0A1216' if hk else '#0C0E12')}
<g data-state-not="denied"><rect x="660" y="300" width="190" height="130" rx="6" fill="#0C0E14"/><rect x="670" y="310" width="170" height="110" fill="{'#2FA7B6' if hk else '#5E7484'}" data-pulse=""/>{lines(684,326,140,4,22,'#E8FCFF',6,.7)}</g>
<g data-state="denied"><rect x="660" y="300" width="190" height="130" rx="6" fill="#0C0E14"/><rect x="670" y="310" width="170" height="110" fill="#E0393E" data-blink=""/><rect x="690" y="350" width="130" height="30" fill="#3A0A0E" opacity=".6"/></g>
<path d="M336 176 L520 176 L336 380Z" fill="#FFFFFF" opacity=".07"/><path d="M700 456 L904 230 L904 300 L770 456Z" fill="#FFFFFF" opacity=".05"/>
<rect x="336" y="176" width="568" height="280" fill="{glassC}" opacity=".08"/>
<rect x="320" y="166" width="10" height="300" fill="#4A5A62"/><rect x="910" y="166" width="10" height="300" fill="#4A5A62"/>
<rect x="590" y="430" width="120" height="26" rx="4" fill="#0B1014"/>
<path d="M260 466 L980 466 L1010 520 L230 520Z" fill="{'#8A9AA0' if hk else '#6A7076'}"/><rect x="230" y="520" width="780" height="150" fill="{'#3A4A50' if hk else '#2E3236'}"/>
<rect x="230" y="520" width="780" height="8" fill="#0B1014" opacity=".5"/>
<rect x="250" y="540" width="740" height="110" fill="{'#2E3C42' if hk else '#24272A'}"/>
<g data-state="checking">{glow(p+'a',356,138,70,'#F2A541',.9,'data-blink=""')}<rect x="342" y="130" width="40" height="16" rx="3" fill="#F2A541"/></g>
<g data-state="cleared">{glow(p+'g',356,138,70,'#5FD38A',.9)}<rect x="342" y="130" width="40" height="16" rx="3" fill="#5FD38A"/></g>
<g data-state="denied">{glow(p+'r',356,138,80,'#E0393E',.95,'data-blink=""')}<rect x="342" y="130" width="40" height="16" rx="3" fill="#E0393E"/></g>
<g data-state="passport"><g transform="rotate(-8 640 492)"><rect x="590" y="470" width="96" height="62" rx="6" fill="#1F2A5A"/><rect x="596" y="476" width="84" height="50" rx="4" fill="none" stroke="#C8A85A" stroke-width="2" opacity=".7"/><circle cx="638" cy="500" r="13" fill="none" stroke="#C8A85A" stroke-width="3"/></g>
<g data-state="cleared"><circle cx="672" cy="486" r="17" fill="none" stroke="#5FD38A" stroke-width="4" opacity=".9" transform="rotate(-8 640 492)"/></g></g>'''
    rope=''.join(f'<g><rect x="{x}" y="560" width="10" height="150" fill="#9AA4AA"/><circle cx="{x+5}" cy="556" r="10" fill="#C8D0D4"/></g>' for x in (1080,1260,1440))
    rope+=f'<path d="M1090 600 Q1180 630 1270 600 Q1360 630 1450 600" stroke="{"#1F3A78" if hk else "#6A1A1E"}" stroke-width="10" fill="none"/>'
    mid=S(booth+rope+(f'<g data-state="lawyer_far">{person(1350,560,.42,"#1A262C")}</g>' if hk else f'<g data-state="official">{person(1080,640,.95,"#0E1014","cap")}</g>'))
    front=S(f'''{hood_back(170 if hk else 1430,900,1.25)}<rect x="0" y="860" width="1600" height="40" fill="#0A0E10" opacity=".6"/>''')
    return back,mid,front
b,m,f=counter('hc',True)
add('hk_airport_counter',{'ja':'香港国際空港・出国審査','en':'HKG — departure immigration'},'HKG 2013-06-23 09:50','HKT',[.38,.4],[b,m,f],
    dict(motes=30,moteColor='rgba(200,245,255,',moteAlpha=.35),'linear-gradient(180deg,rgba(120,210,225,.14),rgba(10,30,36,.35))','soft-light')
b,m,f=counter('sp',False)
add('ru_svo_passport',{'ja':'シェレメチェボ・入国審査','en':'SVO — passport control'},'SVO 2013-06-23 17:10','MSK',[.38,.4],[b,m,f],
    dict(motes=40,moteColor='rgba(220,230,240,',moteAlpha=.3),'linear-gradient(180deg,rgba(180,190,200,.12),rgba(10,12,16,.5))','multiply')

# =====================================================================
# 2. Moscow lounge — the offer (climax). Low warm pool of light, two suits, folder on the table.
# =====================================================================
p='lg'
back=S(f'''<defs>{lg(p+'w',[(0,'#2A1C16',1),(1,'#0E0A08',1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>
<rect x="980" y="120" width="420" height="300" fill="#0A0E16"/><rect x="990" y="130" width="400" height="280" fill="#141C2A"/>
{''.join(f'<circle cx="{Rr.randint(1000,1380)}" cy="{Rr.randint(300,400)}" r="3" fill="{Rr.choice(["#F2A541","#F7F7F2","#E0393E"])}" opacity=".8"/>' for _ in range(30))}
<path d="M1000 360 L1180 350 L1220 330 L1230 334 L1222 352 L1300 350 L1300 362Z" fill="#3A4252"/>
<rect x="1186" y="130" width="8" height="280" fill="#0A0E16"/>
{''.join(f'<rect x="{x}" y="80" width="18" height="460" fill="#3A2A1E"/>' for x in range(60,960,150))}
<rect y="540" width="1600" height="360" fill="#1A120E"/>''')
mid=S(f'''{glow(p,620,420,420,'#FFC47A',.55)}
<rect x="520" y="60" width="200" height="16" rx="8" fill="#2A1E16"/><path d="M560 76 L680 76 L720 140 L520 140Z" fill="#FFD9A0" opacity=".9"/>
<path d="M520 140 L720 140 L900 560 L340 560Z" fill="#FFD9A0" opacity=".07"/>
{seated(360,560,1.25,'#0B0A0C')}{seated(880,560,1.2,'#0D0B0E')}
<path d="M300 560 Q300 470 360 470 L420 470 Q440 560 440 600 L300 600Z" fill="#3A1A14"/><path d="M820 560 Q820 470 880 470 L940 470 Q960 560 960 600 L820 600Z" fill="#3A1A14"/>
<path d="M440 540 L800 540 L840 600 L400 600Z" fill="#4A2E1E"/><rect x="400" y="600" width="440" height="20" fill="#2A1A10"/>
<rect x="470" y="548" width="44" height="30" rx="4" fill="#D8D4C8" opacity=".75"/><rect x="740" y="548" width="44" height="30" rx="4" fill="#D8D4C8" opacity=".75"/>
<g data-state-not="refused"><g transform="rotate(-4 620 560)"><rect x="570" y="540" width="110" height="40" rx="3" fill="#C8B48A"/><rect x="570" y="540" width="110" height="8" fill="#A89468"/>
<g data-state="offer"><rect x="566" y="534" width="118" height="52" rx="5" fill="none" stroke="#F2A541" stroke-width="3" data-pulse=""/></g></g></g>
<g data-state="refused"><g transform="rotate(14 700 566)"><rect x="660" y="552" width="110" height="34" rx="3" fill="#8A7A5C"/></g></g>''')
front=S(f'''{hood_back(1230,900,1.35)}<rect x="0" y="0" width="1600" height="900" fill="url(#{p}v)"/><defs>{rg(p+'v',[(0,'#000',0),(.65,'#000',0),(1,'#000',.75)],.45,.5,.75)}</defs>''')
add('ru_svo_lounge',{'ja':'乗り継ぎエリアの小部屋','en':'A small room in the transit zone'},'SVO 2013-06-23 19:00','MSK',[.4,.55],[back,mid,front],
    dict(motes=60,moteColor='rgba(255,215,160,',moteAlpha=.45),'linear-gradient(180deg,rgba(255,190,120,.08),rgba(20,8,2,.55))','multiply')

# =====================================================================
# 3. Hong Kong hiding flats — three distinct rooms, each with a window view. rain = 6/10-11, 6/14-16.
# =====================================================================
def flat(p, kind):
    if kind=='lck':   # Lai Chi Kok: public-housing tower, net curtain, opposite block close
        wall=('#5E6A5A','#3A4238'); view=f'''<rect x="900" y="140" width="420" height="340" fill="#1C2430"/>{towers(890,1330,480,300,340,['#3A4450','#343E48'],seed=11,wmin=200,wmax=260,litp=.45,laundry=True)}'''
    elif kind=='ssp': # Sham Shui Po: subdivided flat, barred window over a market street, signs (blank)
        wall=('#6A5A48','#3E3428'); view=f'''<rect x="900" y="140" width="420" height="340" fill="#18141E"/>{towers(890,1330,360,160,260,['#2A2430','#30283A'],seed=21,litp=.3)}
{''.join(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="3" fill="{c}" opacity=".85"/>' for x,y,w,c in ((920,250,90,'#E0393E'),(1030,280,70,'#3FC8D6'),(1120,240,110,'#F2A541'),(1240,300,60,'#5FD38A'),(960,320,120,'#C86AD8')))}
<rect x="900" y="360" width="420" height="120" fill="#2A2026"/>{''.join(f'<path d="M{x} 420 L{x+60} 400 L{x+120} 420Z" fill="{c}" opacity=".9"/>' for x,c in ((900,'#3A5A8A'),(1020,'#8A3A3A'),(1140,'#3A7A5A'),(1260,'#6A6A3A')))}
{''.join(glow(p,x,430,40,'#FFD9A0',.6) for x in (950,1080,1200))}'''
    else:             # Kennedy Town: higher floor, harbour + tram line, last night
        wall=('#4A5260','#2A2E38'); view=f'''<rect x="900" y="140" width="420" height="340" fill="#0E1626"/><rect x="900" y="330" width="420" height="150" fill="#132238"/>
{''.join(f'<path d="M{x} {y} h{Rr.randint(20,60)}" stroke="#FFD9A0" stroke-width="2" opacity=".5"/>' for x,y in ((Rr.randint(900,1300),Rr.randint(340,470)) for _ in range(22)))}
<path d="M900 330 L960 300 L1040 310 L1120 280 L1200 300 L1320 290 L1320 332 L900 332Z" fill="#1E2A3E"/>{''.join(f'<circle cx="{Rr.randint(900,1320)}" cy="{Rr.randint(292,328)}" r="2" fill="#FFD9A0"/>' for _ in range(30))}
{towers(890,1000,480,120,180,['#262C38'],seed=31,litp=.3)}'''
    back=S(f'''<defs>{lg(p+'w',[(0,wall[0],1),(1,wall[1],1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>{view}
<rect y="640" width="1600" height="260" fill="{wall[1]}"/>''')
    curtain = ''
    if kind=='lck': curtain=f'<path d="M880 130 L1010 130 Q990 300 1020 490 L880 490Z" fill="#E8E2D0" opacity=".55"/><path d="M1340 130 L1220 130 Q1240 300 1200 490 L1340 490Z" fill="#E8E2D0" opacity=".55"/>'
    if kind=='ssp': curtain=''.join(f'<rect x="{x}" y="140" width="8" height="340" fill="#1A1A1A"/>' for x in range(930,1320,44))
    if kind=='ken': curtain=f'<path d="M880 130 L960 130 L950 490 L880 490Z" fill="#3A4A6A"/><path d="M1340 130 L1270 130 L1280 490 L1340 490Z" fill="#3A4A6A"/>'
    win=f'''<rect x="880" y="120" width="460" height="380" fill="none" stroke="#C8CCC0" stroke-width="20"/><rect x="1104" y="130" width="12" height="360" fill="#C8CCC0"/>
{rainglass(890,130,440,360,70)}{curtain}'''
    furn={'lck':f'''<rect x="80" y="380" width="520" height="300" fill="#7A5A3A"/><rect x="90" y="392" width="500" height="120" fill="#D8D0B8"/><rect x="90" y="520" width="500" height="150" fill="#C8C0A8"/>
<rect x="100" y="400" width="120" height="70" rx="20" fill="#F2F0E8"/><path d="M220 520 Q400 470 590 520 L590 660 L90 660 L90 520Z" fill="#5A7A8A" opacity=".8"/>
<rect x="640" y="230" width="190" height="300" fill="#8A6A48"/>{''.join(f'<rect x="652" y="{246+k*70}" width="166" height="58" fill="#7A5A3A"/>' for k in range(4))}
<circle cx="735" cy="200" r="26" fill="#F2F0E8"/><rect x="733" y="160" width="4" height="40" fill="#2A2A2A"/>''',
          'ssp':f'''<rect x="70" y="160" width="300" height="520" fill="none" stroke="#5A5E62" stroke-width="12"/><rect x="70" y="300" width="300" height="14" fill="#5A5E62"/>
<rect x="82" y="256" width="276" height="44" fill="#B8C8D8"/><rect x="82" y="616" width="276" height="54" fill="#A8B898"/>
{''.join(f'<rect x="{90+k*30}" y="180" width="22" height="76" rx="3" fill="{c}"/>' for k,c in enumerate(['#3A5A8A','#8A3A3A','#5A7A3A','#8A7A3A','#3A3A5A','#7A3A6A']))}
<rect x="420" y="440" width="300" height="20" fill="#9A8A6A"/><rect x="430" y="460" width="14" height="200" fill="#6A5A40"/><rect x="696" y="460" width="14" height="200" fill="#6A5A40"/>
<g><circle cx="780" cy="200" r="60" fill="none" stroke="#2A2E30" stroke-width="10"/><circle cx="780" cy="200" r="40" fill="none" stroke="#2A2E30" stroke-width="3"/><g data-pulse="">{"".join(f"<ellipse cx=\"780\" cy=\"178\" rx=\"12\" ry=\"22\" fill=\"#3A4044\" transform=\"rotate({a} 780 200)\"/>" for a in (0,72,144,216,288))}</g><circle cx="780" cy="200" r="8" fill="#1A1E20"/><rect x="770" y="260" width="20" height="380" fill="#2A2E30"/></g>''',
          'ken':f'''<rect x="80" y="420" width="440" height="240" fill="#4A4038"/><rect x="90" y="430" width="420" height="80" fill="#C8C2B0"/>
<rect x="560" y="430" width="300" height="18" fill="#6A5A48"/><rect x="570" y="448" width="12" height="200" fill="#4A3E30"/><rect x="838" y="448" width="12" height="200" fill="#4A3E30"/>
<g data-state="packed"><rect x="140" y="500" width="160" height="110" rx="14" fill="#2A2E38"/><rect x="190" y="488" width="60" height="16" rx="6" fill="#1A1E24"/></g>'''}[kind]
    tv=f'''<g data-state="tv_on">{tv_news(420,230,190,120)}</g><g data-state-not="tv_on"><rect x="410" y="220" width="210" height="140" rx="8" fill="#0A0A0E"/><rect x="420" y="230" width="190" height="120" fill="#1A1E24"/></g>''' if kind!='ken' else ''
    papers=f'''<g data-state="papers"><g transform="rotate(-6 640 440)"><rect x="600" y="420" width="110" height="70" fill="#ECE8DC"/>{lines(610,430,90,4,14,'#4A4A4A',5,.7)}</g><rect x="690" y="430" width="90" height="60" fill="#F2EFE6" transform="rotate(5 735 460)"/></g>'''
    laptop=f'''<g data-state="laptop"><rect x="620" y="378" width="130" height="80" rx="4" fill="#0C0E14"/><rect x="628" y="386" width="114" height="64" fill="#2FA7B6" data-pulse=""/><path d="M600 458 L770 458 L780 470 L590 470Z" fill="#2A2E36"/></g>''' if kind=='ken' else ''
    mapst=f'''<g data-state="map"><rect x="560" y="390" width="170" height="40" fill="#C8D0C0" transform="rotate(-3 640 410)"/><path d="M580 410 C620 395 660 420 710 400" stroke="#E0393E" stroke-width="3" fill="none"/></g>''' if kind=='ken' else ''
    fam = f'''<g data-state="family">{seated(230 if kind!='ssp' else 560,650,.9,'#1E2420','long')}{seated(400 if kind!='ssp' else 650,650,.95,'#1A1E1C')}</g>''' if kind!='ken' else ''
    child = f'''<g data-state="child">{seated(560,650,.55,'#22282A')}</g>''' if kind=='ssp' else ''
    harrison = f'''<g data-state="harrison">{person(1420,720,.75,'#1A1C22','long')}</g>''' if kind=='ken' else ''
    mid=S(win+furn+tv+papers+laptop+mapst+fam+child+harrison)
    front=S(f'''<path d="M0 900 L0 780 Q300 740 620 800 L660 900Z" fill="#1A1E1C"/><g data-state="cube">{isocube(560,840,11,5)}</g>''' if kind!='ken' else f'<rect x="0" y="820" width="1600" height="80" fill="#14161C"/><g data-state="cube">{isocube(400,850,10,8)}</g>')
    return back,mid,front
for kind,id_,ti,st,grade in (
    ('lck','hk_flat_lck',{'ja':'ライチーコックの部屋','en':'A flat in Lai Chi Kok'},'HK 2013-06-10','linear-gradient(180deg,rgba(190,220,170,.14),rgba(20,30,20,.4))'),
    ('ssp','hk_flat_ssp',{'ja':'深水埗の部屋','en':'A room in Sham Shui Po'},'HK 2013-06-16','linear-gradient(180deg,rgba(255,200,150,.12),rgba(30,15,10,.45))'),
    ('ken','hk_flat_ken',{'ja':'ケネディタウンの部屋','en':'A room in Kennedy Town'},'HK 2013-06-22','linear-gradient(180deg,rgba(140,170,230,.12),rgba(8,12,26,.5))')):
    b,m,f=flat(id_[-3:] if False else 'x'+kind,kind)
    add(id_,ti,st,'HKT',[.42,.45],[b,m,f],dict(motes=30,moteColor='rgba(240,240,220,',moteAlpha=.35),grade,'multiply')

# =====================================================================
# 4. Mira escape — service corridor to the back door (car waiting)
# =====================================================================
p='sv'
back=S(f'''<defs>{lg(p+'w',[(0,'#B8B6A8',1),(1,'#7A7868',1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>
<path d="M0 0 L620 300 L980 300 L1600 0Z" fill="#9A9888"/><path d="M0 900 L620 560 L980 560 L1600 900Z" fill="#5A5A50"/>
<path d="M0 0 L620 300 L620 560 L0 900Z" fill="#A8A698"/><path d="M1600 0 L980 300 L980 560 L1600 900Z" fill="#8E8C7E"/>
{''.join(fluor(int(800-260*t),int(300-300*t*.95)+6,int(80+300*t),'data-flicker=""' if k==1 else '') for k,t in enumerate((.2,.55,.9)))}
<rect x="620" y="300" width="360" height="260" fill="#6A6A5E"/>''')
mid=S(f'''<g data-state-not="door_open"><rect x="680" y="330" width="240" height="230" fill="#4A5A5A"/><rect x="890" y="440" width="18" height="8" fill="#C8C8B8"/></g>
<g data-state="door_open"><rect x="680" y="330" width="240" height="230" fill="#E8EEF0"/>{rainglass(680,330,240,230,30,'')}
<rect x="680" y="480" width="240" height="80" fill="#6A7076"/><g data-state="car"><rect x="700" y="440" width="200" height="80" rx="18" fill="#1A1E26"/><rect x="730" y="448" width="140" height="34" rx="8" fill="#3A4A5A"/><circle cx="740" cy="520" r="16" fill="#0A0A0E"/><circle cx="860" cy="520" r="16" fill="#0A0A0E"/>{glow(p+'c',890,500,30,'#F2A541',.8,'data-blink=""')}</g>
<path d="M680 330 L600 300 L600 590 L680 560Z" fill="#4A5A5A"/></g>
<rect x="760" y="290" width="80" height="26" rx="4" fill="#1E6A3A"/><rect x="772" y="296" width="20" height="14" fill="#9FF0B8"/>
<g><rect x="240" y="470" width="200" height="200" fill="#D8D8CC"/><rect x="250" y="440" width="180" height="40" fill="#F2F0EA"/><circle cx="270" cy="690" r="14" fill="#2A2A2A"/><circle cx="410" cy="690" r="14" fill="#2A2A2A"/></g>
<g><rect x="1120" y="440" width="160" height="230" fill="#9A9888"/>{''.join(f'<rect x="1130" y="{450+k*44}" width="140" height="34" fill="{c}"/>' for k,c in enumerate(['#F2F0EA','#E8E4D8','#F2F0EA','#DCD8CC','#F2F0EA']))}</g>''')
front=S(f'''{hood_back(250,900,1.15)}''')
add('hk_mira_service',{'ja':'ミラ・ホテル 従業員通路','en':'The Mira — service corridor'},'HK 2013-06-10 11:40','HKT',[.5,.5],[back,mid,front],
    dict(motes=25,moteColor='rgba(240,255,230,',moteAlpha=.3),'linear-gradient(180deg,rgba(220,240,210,.1),rgba(20,24,20,.35))','multiply')

# =====================================================================
# 5. Hawaii comms spots — four distinct night places through the windshield, laptop glow on the wheel side.
# =====================================================================
def spot(p,kind):
    sky={'mall':('#0E1626','#2A2A3A'),'res':('#0A1222','#1E2A3A'),'beach':('#06101E','#16324A'),'lib':('#0C1420','#22303E'),'univ':('#0A1420','#1C2A36'),'hotel':('#100E1E','#2E2440'),'harbor':('#060E1A','#1A2C40'),'airport':('#0E1422','#3A3048'),'roof':('#0A101C','#24324A'),'town':('#081018','#1A2A26'),'kunia':('#1A1A2E','#6A4A4E')}[kind]
    o=f'<defs>{lg(p+"s",[(0,sky[0],1),(1,sky[1],1)])}</defs><rect width="1600" height="900" fill="url(#{p}s)"/>'
    o+=''.join(f'<circle cx="{Rr.randint(0,1600)}" cy="{Rr.randint(0,300)}" r="{Rr.choice([1,1,1.5,2])}" fill="#F7F7F2" opacity="{Rr.uniform(.3,.8):.2f}"/>' for _ in range(70))
    if kind=='mall':
        o+=f'''<rect x="140" y="250" width="1100" height="230" fill="#2A2C34"/><rect x="140" y="250" width="1100" height="20" fill="#3A3C46"/>
{''.join(f'<rect x="{x}" y="290" width="{w}" height="34" rx="4" fill="{c}" opacity=".75"/>' for x,w,c in ((200,180,'#E8E4D8'),(470,140,'#3FC8D6'),(700,220,'#E8E4D8'),(1000,160,'#F2A541')))}
<rect x="560" y="380" width="200" height="100" fill="#3A3A2C"/><rect x="570" y="390" width="180" height="90" fill="#FFE4B0" opacity=".25"/>
<rect y="480" width="1600" height="420" fill="#26262C"/>{''.join(f'<path d="M{x} 520 L{x-40} 640" stroke="#E8E4D8" stroke-width="4" opacity=".35"/>' for x in range(200,1500,150))}
{''.join(f'<g><rect x="{x}" y="200" width="8" height="300" fill="#3A3A40"/><rect x="{x-30}" y="194" width="68" height="10" fill="#3A3A40"/>{glow(p,x+4,214,170,"#FFB45C",.5)}</g>' for x in (420,980))}
<rect x="1060" y="500" width="160" height="60" rx="16" fill="#3A4250"/><rect x="1080" y="506" width="110" height="24" rx="8" fill="#5A6A7A"/>'''
    if kind=='res':
        for i,x in enumerate((60,420,780)):
            o+=f'<path d="M{x} 470 L{x} 330 L{x+150} 250 L{x+300} 330 L{x+300} 470Z" fill="{["#2A2E38","#30343E","#2A2C34"][i]}"/><path d="M{x-20} 336 L{x+150} 240 L{x+320} 336" stroke="#1A1C22" stroke-width="16" fill="none"/>'
            o+=''.join(f'<rect x="{x+wx}" y="360" width="56" height="50" fill="{c}" opacity=".9"/>' for wx,c in ((40,'#FFD49A'),(200,'#2A3E5A' if i!=1 else '#9FE7F0')))
        o+=''.join(f'<g><path d="M{x} 520 Q{x+10} 340 {x-10} 200" stroke="#14181E" stroke-width="16" fill="none"/>{"".join(f"<path d=\"M{x-10} 200 q{dx} {dy} {dx*2} {dy*2+30}\" stroke=\"#14181E\" stroke-width=\"12\" fill=\"none\"/>" for dx,dy in ((-60,-20),(60,-20),(-50,20),(50,20)))}</g>' for x in (1180,1380))
        o+=f'<rect y="470" width="1600" height="430" fill="#1C1E24"/><rect y="470" width="1600" height="20" fill="#3A3C42"/>{glow(p,1000,220,200,"#E8F0FF",.45)}<rect x="996" y="220" width="8" height="260" fill="#2A2C34"/>'
    if kind=='beach':
        o+=f'''{glow(p,1060,170,140,'#F7F2E0',.8)}<circle cx="1060" cy="170" r="34" fill="#F7F2E0"/>
<rect y="330" width="1600" height="160" fill="#0E2238"/><path d="M800 340 L1060 340 L1320 490 L800 490Z" fill="#F7F2E0" opacity=".12"/>
{''.join(f'<path d="M{Rr.randint(0,1500)} {Rr.randint(350,480)} h{Rr.randint(40,140)}" stroke="#9FC4E0" stroke-width="2" opacity=".35"/>' for _ in range(40))}
<path d="M0 470 Q400 440 800 470 T1600 460 L1600 520 L0 520Z" fill="#5A5440"/><rect y="520" width="1600" height="380" fill="#22221E"/>
<path d="M200 520 L240 420 L460 420 L500 520Z" fill="#2A2620"/><rect x="230" y="404" width="240" height="20" fill="#3A342A"/>
{''.join(f'<g><path d="M{x} 520 Q{x+30} 360 {x+10} 240" stroke="#0A0C10" stroke-width="18" fill="none"/>{"".join(f"<path d=\"M{x+10} 240 q{dx} {dy} {dx*2} {dy*2+40}\" stroke=\"#0A0C10\" stroke-width=\"12\" fill=\"none\"/>" for dx,dy in ((-70,-24),(70,-24),(-60,24),(60,24),(0,-40)))}</g>' for x in (640,1400))}'''
    if kind=='lib':
        o+=f'''<rect x="160" y="300" width="1000" height="190" fill="#2E3238"/><path d="M130 300 L1190 300 L1160 270 L160 270Z" fill="#3A3E46"/>
{''.join(f'<rect x="{x}" y="330" width="110" height="140" fill="#1E2E3A"/><rect x="{x}" y="330" width="110" height="140" fill="#9FE7F0" opacity=".08"/>' for x in range(200,1120,140))}
{glow(p,560,400,120,'#9FE7F0',.25)}<rect y="490" width="1600" height="410" fill="#20222A"/>
<rect x="840" y="420" width="70" height="80" rx="8" fill="#3A4A6A"/><path d="M846 420 Q875 400 904 420" fill="#3A4A6A"/>
{''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx*.8}" fill="#121820"/>' for x,y,rx in ((1260,330,110),(1380,300,130),(1500,340,100),(80,320,90)))}
{''.join(f'<rect x="{x}" y="320" width="14" height="180" fill="#121820"/>' for x in (1254,1376,1494))}'''

    K=random.Random(hash(kind)%999)
    if kind=='univ':   # campus: long low buildings, a lit stairwell, trees, empty lot
        o+=f'<rect x="80" y="300" width="900" height="180" fill="#262C34"/><rect x="980" y="250" width="420" height="230" fill="#2C323A"/>'
        o+=''.join(f'<rect x="{x}" y="{y}" width="60" height="22" fill="#2A3440"/>' for x in range(110,960,90) for y in (330,390))
        o+=f'<rect x="1150" y="270" width="70" height="210" fill="#E8E4C8" opacity=".55"/>{glow(p,1185,370,140,"#FFF2C8",.35)}'
        o+=''.join(f'<ellipse cx="{x}" cy="310" rx="90" ry="70" fill="#101820"/><rect x="{x-6}" y="330" width="12" height="160" fill="#101820"/>' for x in (60,1480))
        o+='<rect y="480" width="1600" height="420" fill="#1E2026"/>'+''.join(f'<path d="M{x} 520 L{x+50} 660" stroke="#E8E4D8" stroke-width="4" opacity=".3"/>' for x in range(100,1500,170))
    if kind=='hotel':  # warm porte-cochere, valet stand, palms
        o+=towers(300,1300,470,300,420,['#2A2436','#30283E'],seed=41,wmin=200,wmax=320,litp=.55)
        o+=f'<path d="M420 470 L1180 470 L1220 420 L380 420Z" fill="#4A3A2A"/>{glow(p,800,450,260,"#FFC880",.55)}<rect x="440" y="470" width="720" height="40" fill="#FFD9A0" opacity=".35"/>'
        o+=''.join(f'<rect x="{x}" y="420" width="16" height="110" fill="#5A4836"/>' for x in (460,1120))
        o+='<rect y="510" width="1600" height="390" fill="#221C20"/>'
        o+=''.join(f'<g><path d="M{x} 520 Q{x+20} 360 {x+6} 240" stroke="#0C0A10" stroke-width="16" fill="none"/>'+''.join(f'<path d="M{x+6} 240 q{dx} {dy} {dx*2} {dy*2+40}" stroke="#0C0A10" stroke-width="12" fill="none"/>' for dx,dy in ((-70,-24),(70,-24),(-60,24),(60,24)))+'</g>' for x in (200,1400))
    if kind=='harbor': # cranes, container stacks, water with reflections
        o+='<rect y="360" width="1600" height="140" fill="#0C1C2E"/>'+''.join(f'<path d="M{K.randint(0,1550)} {K.randint(370,490)} h{K.randint(30,120)}" stroke="#F2A541" stroke-width="2" opacity=".35"/>' for _ in range(30))
        for x,c in ((200,'#E0393E'),(560,'#3B6AA0'),(980,'#5FA36A')):
            o+=f'<rect x="{x}" y="160" width="16" height="200" fill="#2A3040"/><rect x="{x+180}" y="160" width="16" height="200" fill="#2A3040"/><rect x="{x-80}" y="150" width="360" height="22" fill="#2A3040"/><circle cx="{x+100}" cy="150" r="6" fill="{c}" data-blink=""/>'
        o+=''.join(f'<rect x="{x}" y="{y}" width="110" height="38" fill="{K.choice(["#5A2E2A","#2A4A6A","#3A5A3A","#6A5A2A"])}"/>' for x in range(1200,1600,114) for y in (420,458))
        o+='<rect y="496" width="1600" height="404" fill="#1A1C20"/>'
    if kind=='airport': # runway lights, a jet descending, perimeter fence
        o+=f'<rect y="440" width="1600" height="60" fill="#14161E"/>'+''.join(f'<circle cx="{x}" cy="470" r="4" fill="{"#3FC8D6" if i%2 else "#F2A541"}"/>' for i,x in enumerate(range(40,1600,60)))
        o+=f'<path d="M980 200 L1180 180 L1220 140 L1236 144 L1220 186 L1300 186 L1300 198 L990 214Z" fill="#3A3E50"/>{glow(p,990,207,40,"#F7F7F2",.8,"data-blink=\"\"")}'
        o+='<rect y="500" width="1600" height="400" fill="#1C1C22"/>'+''.join(f'<rect x="{x}" y="380" width="6" height="120" fill="#3A3C44"/>' for x in range(0,1600,120))+'<path d="M0 400 H1600 M0 440 H1600 M0 480 H1600" stroke="#3A3C44" stroke-width="2"/>'
    if kind=='roof':   # rooftop deck: parapet, lamp posts, skyline beyond
        o+=towers(0,1600,420,120,300,['#1E2636','#242C3C'],seed=51,litp=.4)
        o+='<rect y="420" width="1600" height="60" fill="#3A3E46"/><rect y="420" width="1600" height="8" fill="#5A5E66"/><rect y="480" width="1600" height="420" fill="#2A2C32"/>'
        o+=''.join(f'<g><rect x="{x}" y="250" width="10" height="230" fill="#3A3C44"/>{glow(p,x+5,256,140,"#E8F4FF",.4)}</g>' for x in (300,1100))
        o+=''.join(f'<path d="M{x} 520 L{x-20} 620" stroke="#F2D040" stroke-width="5" opacity=".4"/>' for x in range(150,1500,180))
    if kind=='town':   # country town: low storefronts with dark shutters, one bar sign glow, mountain ridge
        o+='<path d="M0 360 L200 260 L380 320 L600 220 L820 300 L1050 230 L1300 310 L1600 250 L1600 420 L0 420Z" fill="#14201C"/>'
        o+=''.join(f'<g><rect x="{x}" y="320" width="230" height="160" fill="{c}"/><rect x="{x+20}" y="390" width="190" height="90" fill="#1A1C1E"/>'+''.join(f'<rect x="{x+20}" y="{390+k*12}" width="190" height="3" fill="#2A2C2E"/>' for k in range(8))+'</g>' for x,c in ((60,'#3A3428'),(320,'#2E3430'),(580,'#3A2E2E'),(1100,'#30323A')))
        o+=f'<rect x="860" y="330" width="200" height="150" fill="#2A2430"/><rect x="880" y="340" width="160" height="30" rx="6" fill="#C86AD8" opacity=".7"/>{glow(p,960,355,120,"#C86AD8",.35)}'
        o+='<rect y="480" width="1600" height="420" fill="#1A1A1C"/><path d="M0 560 H1600" stroke="#E8E4D8" stroke-width="5" stroke-dasharray="60 50" opacity=".3"/>'
    if kind=='kunia':  # dusk parking lot outside the tunnel: grass mound, fence, guard post light
        o+=f'{glow(p,1200,420,500,"#F2A060",.35)}<path d="M0 470 Q400 300 800 320 Q1200 340 1600 460 L1600 500 L0 500Z" fill="#1E2A22"/>'
        o+='<path d="M640 500 Q800 420 960 500Z" fill="#0C0E10"/>'+''.join(f'<rect x="{x}" y="440" width="4" height="60" fill="#3A3E40"/>' for x in range(0,1600,40))+'<path d="M0 446 H1600" stroke="#3A3E40" stroke-width="3"/>'
        o+=f'<rect x="1260" y="420" width="90" height="80" fill="#2A2E30"/>{glow(p,1305,440,80,"#FFE6B0",.6)}<rect y="500" width="1600" height="400" fill="#1C1E22"/>'
        o+=''.join(f'<rect x="{x}" y="520" width="150" height="56" rx="16" fill="#2A2E36"/>' for x in (200,1100))

    # ---- R4 landmarks: one unmistakable, lit landmark per spot, kept clear of the laptop (x 760-1140, y 410-640) ----
    def flood(x,y,r,c='#FFE6B0',a=.45): return glow(p+'f',x,y,r,c,a)
    def walker(x,y,s=.2,c='#0A0C10',bag=True): return person(x,y,s,c)+(f'<rect x="{x+10*s/.2:.0f}" y="{y-300*s:.0f}" width="{16*s/.2:.0f}" height="{30*s/.2:.0f}" rx="4" fill="{c}"/>' if bag else '')
    if kind=='univ':
        o+=f'<rect y="440" width="1600" height="60" fill="#2E5A34"/>'  # lit quad lawn
        o+=flood(520,300,300,'#FFE6B0',.4)
        o+='<rect x="300" y="300" width="460" height="150" fill="#5A4A3E"/><path d="M290 300 L530 230 L770 300Z" fill="#4A3C32"/>'
        o+=''.join(f'<rect x="{x}" y="312" width="16" height="130" fill="#C8BCA8"/>' for x in range(320,750,48))
        o+='<rect x="490" y="120" width="80" height="200" fill="#6A584A"/><path d="M482 120 L530 60 L578 120Z" fill="#4A3C32"/><rect x="510" y="150" width="40" height="40" rx="20" fill="#F7F2E0"/>'
        o+='<path d="M530 170 V156 M530 170 L542 176" stroke="#2A2420" stroke-width="4"/>'+glow(p+'ck',530,170,60,'#FFF2C8',.5)
        o+='<path d="M620 500 Q700 470 760 440" stroke="#C8C0A8" stroke-width="22" fill="none" opacity=".6"/>'
        o+=''.join(walker(x,y,.17) for x,y in ((360,500),(420,490),(660,480),(1240,480)))
        o+='<rect x="1150" y="470" width="190" height="6" fill="#9AA4AA"/>'+''.join(f'<g stroke="#C8D0D4" stroke-width="4" fill="none"><circle cx="{x}" cy="500" r="16"/><circle cx="{x+36}" cy="500" r="16"/><path d="M{x} 500 L{x+16} 480 L{x+36} 500 M{x+16} 480 L{x+30} 480"/></g>' for x in (1160,1220,1280))
        o+='<rect x="660" y="330" width="8" height="140" fill="#3A3E44"/><rect x="630" y="300" width="68" height="52" rx="8" fill="#0E2A30" stroke="#3FC8D6" stroke-width="3"/>'+''.join(f'<path d="M{664-r} {336-r*.3:.0f} Q664 {330-r*1.1:.0f} {664+r} {336-r*.3:.0f}" stroke="#3FC8D6" stroke-width="4" fill="none"/>' for r in (8,16,24))+'<circle cx="664" cy="340" r="4" fill="#3FC8D6"/>'+glow(p+'wf',664,326,70,'#3FC8D6',.5,'data-pulse=""')
    if kind=='mall':
        o+=flood(560,380,260,'#FFE6B0',.5)+'<path d="M420 480 L420 330 Q560 260 700 330 L700 480Z" fill="#FFE8C0" opacity=".75"/><path d="M440 480 L440 340 Q560 284 680 340 L680 480Z" fill="#8A9AA8" opacity=".6"/>'
        o+=''.join(f'<g stroke="#C8CCD0" stroke-width="3" fill="none"><path d="M{x} 520 h46 l-6 24 h-34z"/><circle cx="{x+8}" cy="552" r="4"/><circle cx="{x+36}" cy="552" r="4"/></g>' for x in (1160,1196,1232))
    if kind=='res':
        o+=f'<rect x="300" y="430" width="12" height="60" fill="#3A3E44"/><rect x="288" y="410" width="36" height="24" rx="10" fill="#5A6E8A"/>{flood(570,380,120,"#FFD49A",.5)}<rect x="540" y="350" width="60" height="16" fill="#FFD49A" opacity=".8"/>'
        o+='<path d="M1150 520 Q1170 480 1230 476 L1300 476 Q1330 480 1340 520Z" fill="#3A4250"/>'
    if kind=='beach':
        o+=f'{flood(450,380,160,"#F7F2E0",.3)}<rect x="400" y="380" width="110" height="60" fill="#C8B080"/><path d="M390 380 L455 340 L520 380Z" fill="#B85A3A"/>'+''.join(f'<path d="M{a} 440 L{b} 520" stroke="#8A7A5A" stroke-width="8"/>' for a,b in ((410,390),(500,520)))
    if kind=='lib':
        o+=flood(640,330,260,'#FFE6B0',.35)+'<path d="M380 300 L640 220 L900 300Z" fill="#8A8478"/>'+''.join(f'<rect x="{x}" y="300" width="26" height="150" fill="#D8D2C2"/>' for x in range(400,890,70))
        o+='<path d="M360 450 L920 450 L940 490 L340 490Z" fill="#A8A294"/>'
    if kind=='hotel':
        o+=''.join(f'<g><rect x="{x}" y="300" width="6" height="170" fill="#C8C8C8"/><path d="M{x+6} 304 q30 -8 56 4 v32 q-26 -12 -56 -4z" fill="{c}"/></g>' for x,c in ((340,'#E0393E'),(1180,'#3B6AA0'),(1260,'#F2A541')))
    if kind=='harbor':
        o+='<path d="M300 420 L760 420 L730 480 L330 480Z" fill="#3A2A2A"/><rect x="420" y="370" width="160" height="50" fill="#E8E4D8"/>'+''.join(f'<rect x="{x}" y="382" width="14" height="10" fill="#FFD9A0"/>' for x in range(436,570,26))
    if kind=='airport':
        o+=flood(450,240,160,'#9FE7F0',.4)+'<rect x="430" y="240" width="40" height="220" fill="#3A3E48"/><path d="M400 240 L500 240 L486 180 L414 180Z" fill="#1E3A44"/><rect x="414" y="190" width="72" height="34" fill="#9FE7F0" opacity=".7"/><circle cx="450" cy="172" r="6" fill="#E0393E" data-blink=""/>'
    if kind=='roof':
        o+='<path d="M300 520 L560 520 L620 600 L240 600Z" fill="#3A3C42"/>'+''.join(f'<path d="M{x} 560 l20 -14 l20 14" stroke="#F2D040" stroke-width="6" fill="none"/>' for x in (380,420,460))
    if kind=='town':
        o+=f'{flood(1230,250,140,"#FFE6B0",.3)}<rect x="1180" y="170" width="110" height="80" rx="30" fill="#8A9098"/><path d="M1180 210 h110" stroke="#6A7078" stroke-width="6"/>'+''.join(f'<path d="M{a} 250 L{b} 330" stroke="#6A7078" stroke-width="8"/>' for a,b in ((1195,1175),(1275,1300)))
        o+='<path d="M380 330 L420 200 L460 330Z" fill="#3A3434"/><rect x="380" y="330" width="80" height="150" fill="#3A3434"/><rect x="408" y="360" width="24" height="40" rx="12" fill="#FFD49A" opacity=".7"/>'
    back=S(o)
    # car frame: windshield pillars, roof, dash; laptop on the right of the wheel; mirror (no reflection of face)
    lapx=780
    mid=S(f'''<path d="M0 0 H1600 V120 Q800 70 0 120Z" fill="#08090C"/><path d="M0 0 L0 900 L160 900 L260 120 L120 100Z" fill="#0A0B0E"/><path d="M1600 0 L1600 900 L1440 900 L1340 120 L1480 100Z" fill="#0A0B0E"/>
<rect x="720" y="104" width="160" height="50" rx="14" fill="#0A0B0E"/><rect x="730" y="112" width="140" height="34" rx="10" fill="#1A2230"/>
<path d="M0 700 Q800 610 1600 700 L1600 900 L0 900Z" fill="#101216"/><path d="M0 700 Q800 610 1600 700" stroke="#2A2E36" stroke-width="6" fill="none"/>
<circle cx="380" cy="780" r="190" fill="none" stroke="#0A0B0E" stroke-width="40"/><rect x="360" y="700" width="40" height="160" fill="#0A0B0E"/>
<g {'style="display:none"' if kind=='kunia' else ''}>{glow(p+'l',lapx+170,520,330,'#3FC8D6',.38,'data-pulse=""')}<rect x="{lapx}" y="420" width="340" height="210" rx="10" fill="#0C0E14"/><rect x="{lapx+12}" y="432" width="316" height="186" fill="#1C3A44"/>
<rect x="{lapx+24}" y="446" width="200" height="12" rx="3" fill="#9FE7F0" opacity=".7"/>
<g data-state-not="sending">{lines(lapx+28,474,250,5,24,'#E8FCFF',7,.55)}</g>
<g data-state="sending"><rect x="{lapx+28}" y="520" width="280" height="16" rx="6" fill="#0C1A20"/><rect x="{lapx+28}" y="520" width="180" height="16" rx="6" fill="#3FC8D6" data-pulse=""/>{''.join(f'<path d="M{lapx+170} {494-k*14} q{20+k*12} {-12-k*6} {40+k*24} 0" stroke="#3FC8D6" stroke-width="4" fill="none" opacity="{.9-k*.25}" data-blink=""/>' for k in range(3))}</g>
<path d="M{lapx-40} 630 L{lapx+380} 630 L{lapx+420} 680 L{lapx-80} 680Z" fill="#22262E"/></g>
<g data-state="usb"><rect x="{lapx+344}" y="560" width="34" height="14" rx="3" fill="#C8CCD0"/><rect x="{lapx+374}" y="563" width="10" height="8" fill="#3FC8D6"/></g>''')
    front=S(f'''<rect width="1600" height="900" fill="url(#{p}vg)"/><defs>{rg(p+'vg',[(0,'#000',0),(.7,'#000',0),(1,'#000',.6)],.5,.45,.75)}</defs>''')
    return back,mid,front
for kind,ti,st in (('mall',{'ja':'モールの駐車場','en':'Mall parking lot'},'OAHU 2012-12'),('res',{'ja':'住宅街の路上','en':'Residential street'},'OAHU 2013-01'),
                   ('beach',{'ja':'ビーチパークの駐車場','en':'Beach park lot'},'OAHU 2013-02'),('lib',{'ja':'図書館の前','en':'Outside the library'},'OAHU 2013-04')):
    b,m,f=spot('s'+kind[:2],kind)
    add('hi_spot_'+kind,ti,st,'HST',[.45,.45],[b,m,f],dict(motes=20,moteColor='rgba(180,240,255,',moteAlpha=.35),'linear-gradient(180deg,rgba(60,120,160,.1),rgba(0,6,14,.45))','multiply')

# =====================================================================
# CUT-INS (960x540)
# =====================================================================
# HK night car ride (rear seat, rain, neon bokeh streaking)
C('ci_hk_night_car',''.join(f'<circle cx="{Rr.randint(80,880)}" cy="{Rr.randint(80,330)}" r="{Rr.randint(10,34)}" fill="{Rr.choice(["#E0393E","#F2A541","#3FC8D6","#C86AD8","#5FD38A","#FFD9A0"])}" opacity="{Rr.uniform(.25,.6):.2f}"/>' for _ in range(46))
  +''.join(f'<path d="M{Rr.randint(60,900)} {Rr.randint(100,320)} h{Rr.randint(60,200)}" stroke="{Rr.choice(["#F2A541","#E0393E","#FFD9A0"])}" stroke-width="{Rr.randint(3,8)}" stroke-linecap="round" opacity=".45"/>' for _ in range(14))
  +rainglass(60,40,840,320,90,'data-flicker=""')
  +'<path d="M0 0 H960 V40 H0Z M0 360 Q480 330 960 360 V540 H0Z" fill="#06070A"/><path d="M0 0 L60 40 L60 360 L0 400Z M960 0 L900 40 L900 360 L960 400Z" fill="#06070A"/>'
  +seated(300,560,1.05,'#0E1014')+seated(660,560,1.0,'#121418','long')+'<path d="M420 540 Q480 410 540 540Z" fill="#E0393E" opacity=".0"/>'
  +'<path d="M420 560 L436 420 Q480 380 524 420 L540 560Z" fill="#7A1C22"/><path d="M446 420 Q440 330 480 320 Q520 330 514 420Z" fill="#E0393E"/>',('#1A1424','#05060A'),'Night ride across Kowloon')
# View from the Lai Chi Kok window (looked through a curtain gap): opposite block, laundry poles, a lit kitchen
C('ci_hk_window',towers(0,960,540,380,520,['#3A4450','#2E3844','#34404A'],seed=5,wmin=180,wmax=260,litp=.5,laundry=True)
  +''.join(f'<path d="M{x} {y} h120" stroke="#8A9298" stroke-width="3"/>' for x,y in ((80,220),(360,160),(640,300)))
  +''.join(f'<rect x="{x+k*22}" y="{y+3}" width="16" height="{Rr.randint(22,40)}" fill="{Rr.choice(["#F7F7F2","#3FC8D6","#E0393E","#F2A541","#9AA4AE"])}"/>' for x,y in ((86,220),(366,160),(646,300)) for k in range(5))
  +glow('wk',520,420,90,'#FFD9A0',.6)+'<rect x="470" y="380" width="100" height="80" fill="#FFD9A0" opacity=".7"/>'+seated(520,470,.22,'#5A4A3A')
  +'<path d="M0 0 L330 0 Q300 270 340 540 L0 540Z" fill="#E8E2D0" opacity=".85"/><path d="M960 0 L630 0 Q660 270 620 540 L960 540Z" fill="#E8E2D0" opacity=".85"/>'
  +rainglass(330,0,300,540,40),('#2A3440','#0A0E14'),'Through the curtain gap')
# Sham Shui Po street from above at night (stalls packing up, tarps)
C('ci_hk_street','<rect width="960" height="540" fill="#14101A"/>'+towers(0,960,200,120,200,['#221C28','#2A2230'],seed=8,litp=.35)
  +''.join(f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="3" fill="{c}" opacity=".9"/>' for x,y,w,c in ((40,70,120,'#E0393E'),(220,40,80,'#3FC8D6'),(380,90,140,'#F2A541'),(620,60,100,'#5FD38A'),(780,100,130,'#C86AD8')))
  +'<path d="M0 200 L960 200 L960 540 L0 540Z" fill="#2A242C"/><path d="M380 200 L580 200 L760 540 L200 540Z" fill="#3A3238"/>'
  +''.join(f'<g><path d="M{x} {y} L{x+150} {y-20} L{x+160} {y+60} L{x+10} {y+80}Z" fill="{c}" opacity=".85"/>{glow("st",x+80,y+40,70,"#FFD9A0",.55)}<rect x="{x+20}" y="{y+40}" width="110" height="40" fill="#1A161C"/>{"".join(f"<rect x=\"{x+28+k*20}\" y=\"{y+46}\" width=\"14\" height=\"10\" fill=\"{Rr.choice(["#3FC8D6","#F2A541","#C8CCD0","#5FD38A"])}\"/>" for k in range(5))}</g>' for x,y,c in ((60,260,'#3A5A8A'),(80,400,'#8A3A3A'),(700,250,'#3A7A5A'),(740,390,'#6A6A3A')))
  +''.join(person(Rr.randint(330,620),Rr.randint(300,520),.16,'#0A080C') for _ in range(9))
  +rainglass(0,0,960,540,80,''),('#20182A','#06040A'),'Sham Shui Po at night')
# Street food: a takeaway box handed through, steam, a stall at night
C('ci_hk_food',glow('fd',480,250,380,'#FFB45C',.45)+'<rect x="0" y="0" width="960" height="300" fill="#1A1410"/>'
  +'<rect x="80" y="80" width="800" height="40" fill="#E0393E" opacity=".75"/><rect x="80" y="120" width="800" height="12" fill="#7A1C22"/>'
  +''.join(f'<g><path d="M{x} 140 q-6 24 0 40" stroke="#C86A2A" stroke-width="6"/><ellipse cx="{x}" cy="{200}" rx="22" ry="34" fill="{c}"/></g>' for x,c in ((200,'#C8642A'),(260,'#A84A1E'),(320,'#D8823A')))
  +'<rect x="80" y="300" width="800" height="240" fill="#3A2C22"/><rect x="80" y="300" width="800" height="16" fill="#C8C0A8"/>'
  +''.join(f'<path d="M{x} 290 q-20 -60 0 -120 q20 -60 0 -120" stroke="#F7F2E8" stroke-width="16" fill="none" opacity=".18" data-pulse=""/>' for x in (520,600,680))
  +'<rect x="500" y="250" width="220" height="50" rx="10" fill="#5A5A5E"/><ellipse cx="610" cy="252" rx="110" ry="16" fill="#8A8A8E"/>'
  +'<path d="M300 540 Q330 420 420 400 L480 420 L470 540Z" fill="#C89A7A"/><path d="M380 360 L560 360 L540 470 L400 470Z" fill="#F2F0EA"/><path d="M380 360 L470 330 L560 360" fill="#E8E4D8"/>'
  +'<path d="M520 340 L580 250" stroke="#C8A86A" stroke-width="6"/><path d="M530 342 L600 256" stroke="#C8A86A" stroke-width="6"/>',('#3A2618','#0A0604'),'A takeaway box from a night stall')
# Mira lobby filling with press (seen from the mezzanine rail)
C('ci_lobby_press','<rect width="960" height="540" fill="#3A3026"/>'+glow('lb',480,120,420,'#FFE0A8',.5)
  +''.join(f'<rect x="{x}" y="0" width="40" height="300" fill="#5A4836"/>' for x in (120,440,800))
  +'<rect y="260" width="960" height="280" fill="#4A3C2E"/><path d="M380 260 L580 260 L600 140 L360 140Z" fill="#F2EEE6" opacity=".3"/>'
  +''.join(person(x,y,s,'#0E0C0E') for x,y,s in ((140,500,.42),(220,470,.36),(300,510,.44),(380,480,.38),(470,500,.42),(560,470,.36),(640,510,.44),(720,480,.4),(820,505,.43),(260,420,.3),(520,420,.3),(700,425,.3)))
  +''.join(f'<g><rect x="{x}" y="{y}" width="34" height="24" rx="4" fill="#0A0A0C"/><circle cx="{x+17}" cy="{y+12}" r="8" fill="#3A4A63"/></g>' for x,y in ((230,380),(480,380),(740,385),(390,400)))
  +''.join(f'<g data-blink="">{glow("fl",x,y,60,"#F7F7F2",.9)}</g>' for x,y in ((250,390),(760,395)))
  +''.join(f'<g><rect x="{x}" y="250" width="6" height="250" fill="#2A2A2E"/><rect x="{x-24}" y="230" width="54" height="36" fill="#F7F2E0" opacity=".85"/></g>' for x in (100,880))
  +'<rect y="0" width="960" height="40" fill="#1A140E"/><path d="M0 40 H960" stroke="#C8A86A" stroke-width="10"/>'+''.join(f'<rect x="{x}" y="40" width="8" height="70" fill="#C8A86A"/>' for x in range(20,960,60))+'<rect y="104" width="960" height="10" fill="#C8A86A"/>',
  ('#4A3A2A','#140E08'),'Press filling the lobby')
# Waiting car at the back door (rain)
C('ci_waiting_car','<rect width="960" height="540" fill="#7A8088"/><rect width="960" height="260" fill="#5A6068"/>'+towers(0,960,260,100,240,['#4A5058','#555B63'],seed=9,litp=.15)
  +'<rect y="300" width="960" height="240" fill="#3A3E44"/><path d="M0 300 H960" stroke="#9AA0A6" stroke-width="6"/>'
  +'<path d="M180 420 Q200 330 300 320 L600 320 Q680 330 720 380 L800 400 Q830 420 830 460 L180 460Z" fill="#14161C"/><path d="M320 330 L460 330 L460 384 L300 384Z" fill="#3A4A5A"/><path d="M480 330 L590 330 Q640 340 670 384 L480 384Z" fill="#3A4A5A"/>'
  +seated(400,384,.26,'#0A0C10')+'<path d="M480 330 L480 460 L430 500 L430 360Z" fill="#1E2028"/>'
  +'<circle cx="290" cy="465" r="36" fill="#0A0A0C"/><circle cx="700" cy="465" r="36" fill="#0A0A0C"/>'+glow('wc',808,420,44,'#F2A541',.85,'data-blink=""')+glow('wr',186,420,30,'#E0393E',.7)
  +rainglass(0,0,960,540,90,'')+'<path d="M0 0 H120 V540 H0Z M840 0 H960 V540 H840Z" fill="#2A2C30"/>',('#5A6068','#202428'),'The car at the back door')
# Prologue slides — self-made reconstructions in the game's glass-panel style. No seal, no text.
def slide(body):
    return ('<rect x="40" y="30" width="880" height="480" rx="16" fill="#0A1218" stroke="#3FC8D6" stroke-opacity=".35" stroke-width="2"/>'
            '<rect x="70" y="56" width="260" height="14" rx="4" fill="#9FE7F0" opacity=".55"/><rect x="70" y="80" width="160" height="8" rx="3" fill="#9FE7F0" opacity=".3"/>'
            '<rect x="800" y="54" width="90" height="20" rx="4" fill="#E0393E" opacity=".75"/>'+body)
# Pillar 1: call records — every phone feeds a single growing ledger (who/whom/when/how long; no content)
ph=[(Rr.randint(100,420),Rr.randint(130,470)) for _ in range(26)]
C('ci_pillar_calls',slide(''.join(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="#3FC8D6" stroke-width="1.5" opacity=".35"/>' for a,b in zip(ph,ph[3:]+ph[:3]))
  +''.join(f'<g><rect x="{x-8}" y="{y-13}" width="16" height="26" rx="3" fill="#E8FCFF"/><rect x="{x-5}" y="{y-9}" width="10" height="14" fill="#2FA7B6"/></g>' for x,y in ph)
  +''.join(f'<path d="M{x+10} {y} C 520 {y} 520 300 600 300" stroke="#F2A541" stroke-width="1.5" fill="none" opacity=".45"/>' for x,y in ph[::2])
  +'<rect x="600" y="130" width="280" height="350" rx="10" fill="#0E1C24" stroke="#3FC8D6" stroke-width="2"/>'
  +''.join(f'<g><rect x="620" y="{150+k*26}" width="50" height="12" rx="3" fill="#9FE7F0" opacity=".7"/><rect x="680" y="{150+k*26}" width="50" height="12" rx="3" fill="#9FE7F0" opacity=".7"/><rect x="740" y="{150+k*26}" width="40" height="12" rx="3" fill="#F2A541" opacity=".7"/><rect x="790" y="{150+k*26}" width="{Rr.randint(20,70)}" height="12" rx="3" fill="#E8FCFF" opacity=".5"/></g>' for k in range(12))
  +'<rect x="604" y="134" width="272" height="342" rx="8" fill="none" stroke="#9FE7F0" stroke-width="1" opacity=".4" data-pulse=""/>'),('#0E2030','#03060A'),'Call records, all of them')
# Pillar 2: PRISM — nine anonymous service tiles, each piping into one collection point
tiles=[(110+(i%3)*120,130+(i//3)*120) for i in range(9)]
tc=['#3B6AA0','#5FA36A','#E0393E','#F2A541','#3FC8D6','#8A6AD8','#C8CCD0','#D86A9A','#6AC8A0']
C('ci_pillar_prism',slide(''.join(f'<g><rect x="{x}" y="{y}" width="90" height="90" rx="20" fill="{c}" opacity=".85"/><circle cx="{x+45}" cy="{y+45}" r="20" fill="#0A1218" opacity=".55"/></g>' for (x,y),c in zip(tiles,tc))
  +''.join(f'<path d="M{x+90} {y+45} C 560 {y+45} 600 250 670 250" stroke="{c}" stroke-width="3" fill="none" opacity=".6" stroke-dasharray="8 6"/>' for (x,y),c in zip(tiles,tc))
  +'<path d="M660 240 L760 240 L730 300 L730 350 L690 350 L690 300Z" fill="#0E1C24" stroke="#3FC8D6" stroke-width="3"/>'+glow('pr',760,300,120,'#3FC8D6',.5,'data-pulse=""')
  +'<ellipse cx="830" cy="380" rx="50" ry="14" fill="#0E1C24" stroke="#9FE7F0" stroke-width="2"/><path d="M780 380 V460 A50 14 0 0 0 880 460 V380" fill="#0E1C24" stroke="#9FE7F0" stroke-width="2"/><path d="M710 350 Q710 380 780 400" stroke="#3FC8D6" stroke-width="4" fill="none"/>'+lines(796,410,64,3,14,'#9FE7F0',5,.6)),('#0E2030','#03060A'),'Nine services, one pipe')
# Pillar 3: XKEYSCORE-style search screen — a query bar, result rows, a map strip (no words)
C('ci_pillar_xks',slide('<rect x="70" y="110" width="820" height="56" rx="10" fill="#0E1C24" stroke="#3FC8D6" stroke-width="2"/><rect x="90" y="128" width="300" height="20" rx="4" fill="#E8FCFF" opacity=".8"/><rect x="392" y="124" width="3" height="28" fill="#E8FCFF" data-blink=""/><rect x="800" y="120" width="76" height="36" rx="8" fill="#F2A541"/>'
  +''.join(f'<g><rect x="70" y="{186+k*40}" width="520" height="32" rx="6" fill="{"#11242E" if k%2 else "#0E1C24"}"/><rect x="84" y="{196+k*40}" width="70" height="12" rx="3" fill="#F2A541" opacity=".75"/><rect x="164" y="{196+k*40}" width="{Rr.randint(120,300)}" height="12" rx="3" fill="#9FE7F0" opacity=".7"/><rect x="520" y="{196+k*40}" width="50" height="12" rx="3" fill="#E8FCFF" opacity=".45"/></g>' for k in range(7))
  +'<rect x="70" y="186" width="520" height="32" rx="6" fill="none" stroke="#E0393E" stroke-width="2"/>'
  +'<rect x="610" y="186" width="280" height="272" rx="8" fill="#0E1C24" stroke="#3FC8D6" stroke-width="1.5"/>'
  +''.join(f'<circle cx="{Rr.randint(630,870)}" cy="{Rr.randint(210,440)}" r="{Rr.randint(3,7)}" fill="#E0393E" opacity="{Rr.uniform(.4,.9):.2f}"/>' for _ in range(24))
  +''.join(f'<path d="M{620} {y} H{880}" stroke="#3FC8D6" stroke-width="1" opacity=".25"/>' for y in range(210,450,30))),('#0E2030','#03060A'),'A search box for everyone')

for kind,ti,st in (('univ',{'ja':'大学の駐車場','en':'University parking lot'},'OAHU 2013-02'),('hotel',{'ja':'ホテルのロビー前','en':'Outside a hotel lobby'},'OAHU 2013-03'),
                   ('harbor',{'ja':'港の駐車場','en':'Harbour parking lot'},'OAHU 2013-03'),('airport',{'ja':'空港そばの駐車場','en':'Parking near the airport'},'OAHU 2013-04'),
                   ('roof',{'ja':'屋上駐車場','en':'Rooftop parking'},'OAHU 2013-04'),('town',{'ja':'別の町の通り','en':'A street in another town'},'OAHU 2013-05')):
    b,m,f=spot('s'+kind[:3],kind)
    add('hi_spot_'+kind,ti,st,'HST',[.45,.45],[b,m,f],dict(motes=20,moteColor='rgba(180,240,255,',moteAlpha=.35),'linear-gradient(180deg,rgba(60,120,160,.1),rgba(0,6,14,.45))','multiply')
b,m,f=spot('skun','kunia')
add('hi_kunia_car',{'ja':'クニアの駐車場（車内）','en':'Kunia parking lot, in the car'},'HI 2013-03-12','HST',[.5,.45],[b,m,f],dict(motes=15,moteColor='rgba(255,220,180,',moteAlpha=.3),'linear-gradient(180deg,rgba(255,170,120,.12),rgba(10,6,20,.5))','multiply')

# ---- fail-arc mood backgrounds (shared by type, any region) ----
p='fl'  # lights: arrest / extradition — red and blue light sweeping a dark wall through blinds
back=S(f'<rect width="1600" height="900" fill="#08090E"/><g data-blink="">{glow(p+"r",420,380,560,"#E0393E",.55)}</g><g data-pulse="">{glow(p+"b",1180,380,560,"#3B6AE0",.55)}</g>')
mid=S(''.join(f'<rect x="200" y="{120+k*36}" width="1200" height="18" fill="#05060A"/>' for k in range(16))+'<rect x="180" y="100" width="1240" height="600" fill="none" stroke="#14161C" stroke-width="30"/>')
front=S('<rect y="760" width="1600" height="140" fill="#05060A"/>'+person(1300,900,.9,'#030406'))
add('fa_lights',{'ja':'閉じていく','en':'Closing in'},'','',[.5,.45],[back,mid,front],dict(motes=0),'linear-gradient(180deg,rgba(0,0,0,.1),rgba(0,0,0,.5))','multiply')
p='fs'  # screens: traced / buried — a wall of monitors, one red tracking box
back=S('<rect width="1600" height="900" fill="#05080C"/>'+''.join(screen(120+(i%5)*280,120+(i//5)*190,230,140,'#163038',3) for i in range(15)))
mid=S(f'<g data-blink=""><rect x="672" y="302" width="256" height="166" fill="none" stroke="#E0393E" stroke-width="6"/></g>{glow(p,800,385,300,"#E0393E",.3)}')
front=S('<rect y="740" width="1600" height="160" fill="#030508"/>')
add('fa_screens',{'ja':'足跡','en':'The trail'},'','',[.5,.45],[back,mid,front],dict(motes=40,moteColor='rgba(120,220,240,',moteAlpha=.3),'linear-gradient(180deg,rgba(40,120,140,.1),rgba(0,0,0,.5))','multiply')
p='fd'  # door: endangered hosts — a hallway light under a closed door, a knock
back=S(f'<rect width="1600" height="900" fill="#0C0A08"/><rect x="560" y="140" width="480" height="640" fill="#1A1612"/><rect x="560" y="770" width="480" height="14" fill="#FFD9A0" opacity=".85"/>{glow(p,800,790,320,"#FFD9A0",.45)}')
mid=S('<rect x="980" y="460" width="20" height="40" rx="6" fill="#4A3E30"/>'+''.join(f'<rect x="{x}" y="774" width="40" height="10" fill="#0C0A08"/>' for x in (720,820)))
front=S('<rect y="784" width="1600" height="116" fill="#06050A"/>')
add('fa_door',{'ja':'扉の向こう','en':'Behind the door'},'','',[.5,.5],[back,mid,front],dict(motes=20,moteColor='rgba(255,220,170,',moteAlpha=.3),'linear-gradient(180deg,rgba(0,0,0,.1),rgba(0,0,0,.55))','multiply')
p='fo'  # offer: villain — empty chair, a lamp, a folder accepted
back=S(f'<rect width="1600" height="900" fill="#0E0A08"/>{glow(p,800,420,520,"#FFC47A",.45)}<path d="M720 80 L880 80 L940 180 L660 180Z" fill="#FFD9A0" opacity=".85"/><rect y="600" width="1600" height="300" fill="#140E0A"/>')
mid=S('<path d="M520 560 L1080 560 L1140 640 L460 640Z" fill="#3A2416"/><rect x="460" y="640" width="680" height="24" fill="#24160C"/>'
      '<g transform="rotate(-3 800 580)"><rect x="730" y="560" width="140" height="44" rx="3" fill="#C8B48A"/><rect x="740" y="566" width="120" height="6" fill="#E8DCB8"/></g>'
      '<path d="M1180 640 L1200 420 Q1260 390 1320 420 L1340 640Z" fill="#2A1A12"/>')
front=S('<rect y="820" width="1600" height="80" fill="#060403"/>')
add('fa_offer',{'ja':'取引','en':'The deal'},'','',[.5,.5],[back,mid,front],dict(motes=40,moteColor='rgba(255,215,160,',moteAlpha=.4),'linear-gradient(180deg,rgba(255,190,120,.06),rgba(10,4,0,.6))','multiply')

for sc in SC:
    d=ART+'scenes/'+sc['id']; os.makedirs(d,exist_ok=True); meta={k:v for k,v in sc.items() if k!='layers'}; meta['layers']=[]
    for L,n in zip(sc['layers'],['back','mid','front']):
        open(f'{d}/{n}.svg','w').write(L['svg']); meta['layers'].append({'file':n+'.svg','depth':L['depth']})
    meta.update(version='0.6.0',viewBox=[1600,900])
    json.dump(meta,open(f'{d}/scene.json','w'),indent=2,ensure_ascii=False)
for k,v in CI.items(): open(ART+'cutins/'+k+'.svg','w').write(v)
json.dump(SC,open('/home/user/fx/r2scenes.json','w'),ensure_ascii=False)
print([(s['id'],s['states']) for s in SC]); print(list(CI))
