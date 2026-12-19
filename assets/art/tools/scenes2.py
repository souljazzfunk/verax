# v0.3 new locations. Writes assets/art/scenes/<id>/{back,mid,front}.svg + scene.json
import json, os, sys
sys.path.insert(0,'/home/user/fx'); from lib import *
OUT='/mnt/project-files/snowden-game/assets/art/scenes/'
SC=[]
def add(id,title,stamp,tz,focus,layers,fx=None,grade='',blend='soft-light'):
    SC.append(dict(id=id,title=title,stamp=stamp,tzLabel=tz,focus=focus,fx=fx or {},grade=grade,gradeBlend=blend,
        layers=[dict(svg=l,depth=d) for l,d in zip(layers,(.12,.5,1.05))],states=sorted(set(__import__('re').findall(r'data-state(?:-not)?="([^"]+)"',''.join(layers))))))

# ---------- Kunia Tunnel: break room ----------
p='tb'
back=S(f'''<defs>{lg(p+'w',[(0,'#C9CDBE',1),(1,'#8E9488',1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>
<rect y="0" width="1600" height="90" fill="#7A8074"/>{fluor(300,60,300)}{fluor(1000,60,300)}
<rect x="80" y="210" width="330" height="240" fill="#9A9C90"/><rect x="90" y="220" width="310" height="220" fill="#A8AA9E"/>
{''.join(f'<rect x="{110+(i%4)*72}" y="{235+(i//4)*62}" width="{R.randint(40,60)}" height="{R.randint(36,50)}" fill="{R.choice(["#B4B6AA","#BABBB0","#AEB0A4"])}" transform="rotate({R.randint(-6,6)} {130+(i%4)*72} {255+(i//4)*62})"/>' for i in range(12))}
<rect y="560" width="1600" height="340" fill="#5C6158"/>''')
mid=S(f'''<rect x="1050" y="400" width="520" height="170" fill="#D8D6CC"/><rect x="1050" y="400" width="520" height="14" fill="#EFEDE4"/>
<rect x="1090" y="300" width="170" height="100" rx="6" fill="#33363A"/><rect x="1104" y="314" width="110" height="72" fill="#14161A"/><circle cx="1238" cy="330" r="7" fill="#7AE07A" data-blink=""/>
<rect x="1300" y="330" width="60" height="70" rx="10" fill="#7A5236"/><rect x="1400" y="250" width="120" height="150" rx="6" fill="#EDEBE2"/>
<rect x="560" y="120" width="440" height="20" fill="#2A2C30"/><rect x="770" y="140" width="20" height="40" fill="#2A2C30"/>
{glow(p,780,330,330,'#7FB0FF',.55,'data-state="tv_hearing tv_on" data-pulse=""')}
{tv_news(560,180,440,250,'data-state-not="tv_hearing"')}
<g data-state="tv_hearing"><defs><clipPath id="brhc"><rect x="560" y="180" width="440" height="250"/></clipPath></defs><rect x="550" y="170" width="460" height="270" rx="8" fill="#0A0A0E"/><g clip-path="url(#brhc)"><rect x="560" y="180" width="440" height="250" fill="#4A3A2A"/>
<rect x="560" y="180" width="440" height="120" fill="#6B5438"/><rect x="560" y="330" width="440" height="40" fill="#2A1E14"/>
{''.join(seated(612+i*84,340,.42,'#1E1610') for i in range(5))}<rect x="760" y="390" width="80" height="40" fill="#1E1610"/>{seated(800,430,.55,'#120C08')}
<rect x="560" y="398" width="440" height="32" fill="#E0393E"/><rect x="580" y="408" width="220" height="12" fill="#F7F7F2"/></g></g>
<rect x="0" y="640" width="900" height="30" fill="#8A6E50"/><rect x="40" y="670" width="20" height="230" fill="#3A2E24"/><rect x="830" y="670" width="20" height="230" fill="#3A2E24"/>
<rect x="240" y="580" width="70" height="60" rx="8" fill="#F7F7F2"/><rect x="300" y="596" width="20" height="26" rx="8" fill="none" stroke="#F7F7F2" stroke-width="6"/>
<g data-state="kay">{person(1180,900,1.05,'#2B2F3A','bun')}</g>''')
front=S(f'''<g fill="#2A2E36"><rect x="120" y="760" width="150" height="20" rx="6"/><rect x="130" y="780" width="12" height="120"/><rect x="250" y="780" width="12" height="120"/><rect x="120" y="640" width="20" height="130"/></g>
<g data-state="badge"><path d="M1460 0 L1480 520" stroke="#2B66C4" stroke-width="10"/><rect x="1420" y="520" width="130" height="180" rx="10" fill="#F2F2EE"/><rect x="1440" y="545" width="90" height="70" fill="#9AA3B0"/><rect x="1440" y="630" width="90" height="10" fill="#3A4A63"/><rect x="1440" y="650" width="60" height="8" fill="#8A97A8"/></g>''')
add('hi_tunnel_breakroom',{'ja':'トンネル・休憩室','en':'The Tunnel, break room'},'HI 2013-03-12','HST',[.5,.38],[back,mid,front],
    dict(motes=30,moteColor='rgba(240,250,255,',moteAlpha=.4),'linear-gradient(180deg,rgba(200,230,210,.18),rgba(40,50,60,.3))','multiply')

# ---------- Kunia Tunnel: operations floor ----------
p='to'
rows=''
for r,(y,s) in enumerate(((420,.45),(520,.65),(660,.95))):
    for i in range(-4,5):
        x=800+i*300*s
        rows+=f'<rect x="{x-120*s:.0f}" y="{y-110*s:.0f}" width="{240*s:.0f}" height="{120*s:.0f}" fill="#3A4048"/>'  # cubicle wall
        rows+=screen(x-60*s,y-160*s,110*s,70*s,R.choice(['#2FA7B6','#3B6AA0','#2E8C6A']),3,'#101216',attr='data-pulse=""' if R.random()<.3 else '')
back=S(f'''<defs>{lg(p+'w',[(0,'#3D4440',1),(1,'#1E2422',1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>
<path d="M0 0 H1600 L1100 300 H500Z" fill="#59605A"/>{''.join(fluor(500+k*150-(4-k)*0,  40+k*0, 120) for k in range(0))}
{''.join(f'<rect x="{800-(260-30*j)+i*(520-60*j)/3:.0f}" y="{60+j*70}" width="{90-12*j}" height="{10-j*2}" rx="4" fill="#F4FFF0" data-flicker=""/>' for j in range(4) for i in range(4))}
<rect x="500" y="300" width="600" height="200" fill="#262C2A"/><path d="M0 900 L500 500 H1100 L1600 900Z" fill="#2E3432"/>''')
mid=S(f'''{rows}
<g data-state="readboard">{glow(p,800,330,380,'#3FC8D6',.6,'data-pulse=""')}<rect x="560" y="170" width="480" height="270" rx="6" fill="#0C0E14"/><rect x="572" y="182" width="456" height="246" fill="#F2F2EE"/>
{''.join(f'<rect x="{596+(i%3)*145}" y="{206+(i//3)*70}" width="44" height="44" rx="8" fill="{c}"/><rect x="{648+(i%3)*145}" y="{214+(i//3)*70}" width="{R.randint(40,80)}" height="8" fill="#3A4A63"/><rect x="{648+(i%3)*145}" y="{230+(i//3)*70}" width="50" height="8" fill="#E0393E"/>' for i,c in enumerate(["#3B6AA0","#E0393E","#F2A541","#5FA36A","#6A5BD8","#3FC8D6","#D9468F","#8A97A8","#1E6B66"]))}</g>
<path d="M300 900 C380 760 520 740 560 640" stroke="#E8C43A" stroke-width="5" fill="none"/><path d="M1300 900 C1240 780 1120 760 1080 650" stroke="#0A0A0A" stroke-width="7" fill="none"/>''')
front=S(f'''<rect x="300" y="700" width="1000" height="40" fill="#4A4E54"/><rect x="300" y="740" width="1000" height="160" fill="#2A2E34"/>
{screen(420,520,300,170,'#2FA7B6',6,'#0C0E14','data-pulse=""')}{screen(880,520,300,170,'#3B6AA0',6,'#0C0E14')}
<rect x="560" y="690" width="20" height="16" fill="#0C0E14"/><rect x="1020" y="690" width="20" height="16" fill="#0C0E14"/>
<rect x="640" y="712" width="320" height="22" rx="4" fill="#1A1C20"/><rect x="1180" y="660" width="70" height="44" rx="6" fill="#D9C7A0" opacity=".9"/>
<g data-state="cube">{isocube(1128,678,10,3)}</g>''')
add('hi_tunnel_ops',{'ja':'トンネル・作業フロア','en':'The Tunnel, operations floor'},'HI 2013-03-13','HST',[.5,.45],[back,mid,front],
    dict(motes=40,moteColor='rgba(220,255,240,',moteAlpha=.35),'linear-gradient(180deg,rgba(150,200,170,.16),rgba(10,20,15,.4))','multiply')

# ---------- Waipahu home, night ----------
p='hm'
back=S(f'''<defs>{lg(p+'w',[(0,'#3E5A66',1),(1,'#22343C',1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>
<rect x="1000" y="120" width="420" height="330" fill="#0E1A26"/>{''.join(f'<rect x="1000" y="{120+k*22}" width="420" height="12" fill="#6E8A94" opacity=".22"/>' for k in range(15))}
<g data-state="day"><rect x="1000" y="120" width="420" height="330" fill="#FFE7B0" opacity=".55"/></g>
<rect x="0" y="600" width="1600" height="300" fill="#2A2420"/>''')
mid=S(f'''<rect x="90" y="140" width="330" height="460" fill="#4A3426"/>{''.join(f'<rect x="100" y="{150+k*110}" width="310" height="10" fill="#2E1E16"/>' for k in range(5))}
{''.join(f'<rect x="{110+i*26}" y="{170+(k*110)+R.randint(0,20)}" width="{R.randint(16,24)}" height="{R.randint(60,80)}" fill="{R.choice(["#B8473A","#3B6AA0","#D8C38A","#5FA36A","#E8E4D8","#2A2238"])}"/>' for k in range(4) for i in range(11) if R.random()<.8)}
<rect x="500" y="520" width="560" height="30" fill="#6A4A34"/><rect x="520" y="550" width="18" height="350" fill="#2A1C14"/><rect x="1020" y="550" width="18" height="350" fill="#2A1C14"/>
{glow(p,760,450,300,'#3FC8D6',.55,'data-pulse=""')}<path d="M640 380 L880 380 L892 518 L628 518Z" fill="#0C0E14"/><path d="M652 392 L868 392 L878 506 L642 506Z" fill="#2FA7B6"/>
{''.join(f'<rect x="666" y="{404+k*14}" width="{R.randint(60,170)}" height="5" fill="#E8FCFF" opacity=".85"/>' for k in range(6))}
<g data-state="cards">{''.join(f'<rect x="{560+i*62}" y="{500-(i%2)*6}" width="50" height="30" fill="#F2F0E6" transform="rotate({R.randint(-12,12)} {585+i*62} 515)"/>' for i in range(7))}</g>
<g data-state="note"><rect x="1160" y="560" width="300" height="24" fill="#8A6E50"/><rect x="1300" y="536" width="60" height="26" fill="#F7F7F2" transform="rotate(-6 1330 549)"/></g>
<g data-state="suitcase"><rect x="1150" y="660" width="150" height="200" rx="14" fill="#1F2A44"/><rect x="1205" y="640" width="40" height="24" rx="6" fill="none" stroke="#1F2A44" stroke-width="8"/></g>
<g data-state="lindsay">{person(1250,900,1.05,'#141A22','long')}</g>''')
front=S(f'''<path d="M0 900 L0 700 Q140 650 260 700 L300 900Z" fill="#1A1418"/><rect x="1500" y="0" width="100" height="900" fill="#141014"/>''')
add('hi_home_night',{'ja':'ワイパフの家・夜','en':'Home in Waipahu, night'},'HI 2013-05','HST',[.45,.5],[back,mid,front],
    dict(motes=20,moteColor='rgba(180,230,255,',moteAlpha=.4),'radial-gradient(ellipse at 45% 55%,rgba(63,200,214,.12),rgba(10,10,30,.4))')

# ---------- In the car, night (flashback / wardrive) ----------
p='cr'
back=S(f'''<defs>{lg(p+'s',[(0,'#0A0E1C',1),(1,'#24304A',1)])}</defs><rect width="1600" height="900" fill="url(#{p}s)"/>
<g data-state-not="hotel library"><rect y="0" width="1600" height="560" fill="#0B1020"/>{''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{560-y}" fill="#121828"/>' for x,y,w in ((100,250,220),(330,200,160),(1050,180,200),(1270,240,260)))}{''.join(f'<rect x="{R.choice((120,160,200,350,400,1080,1130,1200,1300,1380,1450))}" y="{R.randint(210,400)}" width="12" height="8" fill="#FFD08A" opacity=".5"/>' for _ in range(40))}
<path d="M200 560 L760 380 L840 380 L1400 560Z" fill="#1A1E28"/>{''.join(f'<path d="M{800-(k+1)**2*3} {400+(k+1)**2*4} L{800-(k+1.6)**2*3:.0f} {400+(k+1.6)**2*4:.0f}" stroke="#E8E4D8" stroke-width="{2+k*1.5:.1f}" opacity=".5"/>' for k in range(0,8,2))}
{''.join(f'<g><rect x="{x}" y="{y}" width="{s_}" height="{560-y}" fill="#0A0C14"/>{glow(p,x,y,int(60*s_/8),"#FFC870",.7)}<rect x="{x-3*s_}" y="{y-s_}" width="{7*s_}" height="{1.2*s_:.0f}" fill="#FFE3A8"/></g>' for x,y,s_ in ((1130,240,8),(980,320,5),(905,362,3)))}
<rect x="700" y="420" width="200" height="70" rx="12" fill="#1A1C24"/><rect x="720" y="400" width="160" height="34" rx="10" fill="#14161C"/>{glow(p,720,455,60,'#E0393E',.6)}{glow(p,880,455,60,'#E0393E',.6)}<rect x="705" y="448" width="34" height="14" rx="3" fill="#E0393E"/><rect x="861" y="448" width="34" height="14" rx="3" fill="#E0393E"/></g>
<g data-state="hotel"><rect y="0" width="1600" height="560" fill="#1A1430"/>{''.join(f'<rect x="{x}" y="{R.randint(60,200)}" width="140" height="500" fill="#221A3A"/>' for x in range(0,1600,170))}{''.join(f'<rect x="{R.randint(0,1580)}" y="{R.randint(80,500)}" width="10" height="7" fill="#FFD08A"/>' for _ in range(160))}{glow(p,800,420,300,"#FFB45C",.45)}</g>
<g data-state="library"><rect y="0" width="1600" height="560" fill="#0A1018"/><path d="M500 450 L800 300 L1100 450Z" fill="#141C26"/><rect x="560" y="450" width="480" height="110" fill="#141C26"/>{''.join(f'<rect x="{600+i*90}" y="470" width="40" height="60" fill="#0A0E14"/>' for i in range(5))}{''.join(f'<circle cx="{R.randint(0,1600)}" cy="{R.randint(0,280)}" r="1.5" fill="#F7F7F2"/>' for _ in range(90))}</g>''')
mid=S(f'''<path d="M0 0 H1600 V900 H0Z M230 96 Q800 58 1370 96 L1560 520 Q800 486 40 520Z" fill="#06070B" fill-rule="evenodd"/>
<path d="M230 96 L40 520 L120 522 L290 100Z" fill="#101219"/><path d="M1370 96 L1560 520 L1480 522 L1310 100Z" fill="#101219"/>
<path d="M230 96 Q800 58 1370 96" stroke="#1E2230" stroke-width="6" fill="none"/>
<path d="M230 96 Q800 58 1370 96 L1560 520 Q800 486 40 520Z" fill="#9FB4D0" opacity=".05"/>
<path d="M300 110 Q520 300 700 140" stroke="#CFE3FF" stroke-width="3" opacity=".08" fill="none"/>
<rect x="792" y="64" width="16" height="40" fill="#0C0E14"/><rect x="700" y="100" width="200" height="56" rx="12" fill="#0C0E14"/><rect x="712" y="110" width="176" height="36" rx="8" fill="#1A2236"/><rect x="720" y="116" width="60" height="6" fill="#FFC870" opacity=".35"/>
<path d="M-20 360 L70 330 L90 430 L-20 450Z" fill="#0C0E14"/><path d="M0 360 L62 342 L76 420 L0 436Z" fill="#1B2436"/><circle cx="40" cy="380" r="5" fill="#E0393E" opacity=".6"/>
<path d="M0 560 Q60 500 260 492 Q300 455 450 450 Q600 455 640 492 Q800 486 1600 520 L1600 900 L0 900Z" fill="#14161D"/>
<path d="M0 560 Q60 500 260 492 Q300 455 450 450 Q600 455 640 492 Q800 486 1600 520" stroke="#2C3140" stroke-width="5" fill="none"/>
<path d="M270 500 Q450 470 630 500 L620 640 L280 640Z" fill="#0A0B10"/>
{glow(p,370,575,90,'#3FC8D6',.35)}{glow(p,530,575,90,'#F2A541',.3)}
<circle cx="370" cy="575" r="56" fill="#0E1A24" stroke="#3FC8D6" stroke-width="4"/><circle cx="530" cy="575" r="56" fill="#1E160C" stroke="#F2A541" stroke-width="4"/>
{''.join(f'<path d="M{370+48*__import__("math").cos(a/10):.0f} {575+48*__import__("math").sin(a/10):.0f} L{370+40*__import__("math").cos(a/10):.0f} {575+40*__import__("math").sin(a/10):.0f}" stroke="#9FE7F0" stroke-width="2"/>' for a in range(25,63,4))}
{''.join(f'<path d="M{530+48*__import__("math").cos(a/10):.0f} {575+48*__import__("math").sin(a/10):.0f} L{530+40*__import__("math").cos(a/10):.0f} {575+40*__import__("math").sin(a/10):.0f}" stroke="#FFD9A0" stroke-width="2"/>' for a in range(25,63,4))}
<path d="M370 575 L335 548" stroke="#E0393E" stroke-width="4" stroke-linecap="round"/><path d="M530 575 L560 545" stroke="#E0393E" stroke-width="4" stroke-linecap="round"/>
<rect x="760" y="530" width="180" height="40" rx="6" fill="#0A0B10"/>{''.join(f'<rect x="{772+i*20}" y="538" width="12" height="24" rx="2" fill="#1C1F28"/>' for i in range(8))}
{glow(p,850,620,90,'#3FC8D6',.3)}<rect x="780" y="585" width="140" height="80" rx="8" fill="#0A0B10"/><rect x="790" y="595" width="120" height="60" rx="4" fill="#163A48"/><rect x="800" y="605" width="70" height="6" fill="#3FC8D6"/><rect x="800" y="620" width="50" height="6" fill="#3FC8D6" opacity=".6"/>
<rect x="1320" y="540" width="160" height="40" rx="6" fill="#0A0B10"/>{''.join(f'<rect x="{1332+i*20}" y="548" width="12" height="24" rx="2" fill="#1C1F28"/>' for i in range(7))}
<path d="M760 680 L940 680 L980 900 L720 900Z" fill="#0E1016"/><rect x="820" y="720" width="60" height="110" rx="20" fill="#1C1F28"/>
<path d="M1000 900 Q1010 700 1120 690 L1500 690 Q1600 700 1600 760 L1600 900Z" fill="#1A1C24"/><path d="M1120 690 L1500 690" stroke="#2C3140" stroke-width="4"/>''')
front=S(f'''<g><circle cx="450" cy="720" r="232" fill="none" stroke="#1C1F27" stroke-width="56"/><path d="M240 640 A232 232 0 0 1 660 640" stroke="#4A5062" stroke-width="10" fill="none" opacity=".9"/>
<path d="M450 720 L232 690 M450 720 L668 690 M450 720 L450 952" stroke="#1C1F27" stroke-width="44" stroke-linecap="round"/>
<circle cx="450" cy="730" r="78" fill="#111319"/><circle cx="450" cy="730" r="78" fill="none" stroke="#2C3140" stroke-width="4"/><circle cx="450" cy="730" r="14" fill="#2C3140"/></g>
<g transform="translate(-190 -10)">{glow(p,1250,640,260,'#3FC8D6',.5,'data-pulse=""')}<path d="M1060 560 L1380 520 L1420 700 L1100 745Z" fill="#0C0E14"/><path d="M1076 572 L1368 535 L1402 688 L1112 728Z" fill="#2FA7B6"/>
{''.join(f'<path d="M{1100+k*4} {600+k*24} L{1280+k*4} {578+k*24}" stroke="#E8FCFF" stroke-width="5" opacity=".8"/>' for k in range(5))}
<path d="M1100 745 L1420 700 L1460 760 L1120 810Z" fill="#1A1C22"/><path d="M1130 760 L1420 720" stroke="#2C3140" stroke-width="3"/></g>
<g data-state="shade"><path d="M1440 520 Q1520 480 1590 560 L1560 720 Q1500 660 1460 680Z" fill="#C89A7A"/></g>''')
add('hi_car_night',{'ja':'車の中・夜','en':'In the car, night'},'OAHU 2013','HST',[.6,.6],[back,mid,front],
    dict(motes=0),'radial-gradient(ellipse at 62% 75%,rgba(63,200,214,.12),rgba(0,0,10,.5))')

# ---------- Oahu map (wardriving) ----------
p='mp'
isl='M300 420 L380 260 L520 200 L640 240 L760 180 L900 220 L1060 200 L1200 290 L1300 380 L1270 520 L1180 640 L1020 700 L860 690 L700 720 L560 660 L420 600 L330 520Z'
back=S(f'''<defs>{rg(p+'sea',[(0,'#123048',1),(1,'#060C16',1)])}</defs><rect width="1600" height="900" fill="url(#{p}sea)"/>
{''.join(f'<path d="M0 {y} Q400 {y-20} 800 {y} T1600 {y}" stroke="#1E4A66" stroke-width="1.5" fill="none" opacity=".5"/>' for y in range(40,900,48))}''')
mid=S(f'''<path d="{isl}" fill="#1E3A2E" stroke="#3FC8D6" stroke-width="3" stroke-opacity=".6"/><path d="{isl}" fill="none" stroke="#3FC8D6" stroke-width="18" stroke-opacity=".08"/>
<path d="M520 240 L600 600" stroke="#2E5A44" stroke-width="40" stroke-linecap="round" opacity=".6"/><path d="M1000 230 L1150 560" stroke="#2E5A44" stroke-width="44" stroke-linecap="round" opacity=".6"/>
{''.join(f'<path d="M{a} L{b}" stroke="#E8E4D8" stroke-width="2" stroke-dasharray="6 8" opacity=".35"/>' for a,b in (("640 560","900 620"),("640 560","540 420"),("900 620","1120 520")))}
{''.join(f'<g data-state="{st}" data-blink=""><circle cx="{x}" cy="{y}" r="16" fill="{c}"/><circle cx="{x}" cy="{y}" r="40" fill="none" stroke="{c}" stroke-width="3" opacity=".6"/><circle cx="{x}" cy="{y}" r="70" fill="none" stroke="{c}" stroke-width="2" opacity=".3"/></g>' for st,x,y,c in (("used_mall",900,620,"#F2A541"),("used_hotel",1120,560,"#F2A541"),("used_library",540,420,"#F2A541"),("used_home",640,560,"#E0393E")))}
{''.join(f'<g data-state-not="{st}"><circle cx="{x}" cy="{y}" r="12" fill="#E8E4D8"/><circle cx="{x}" cy="{y}" r="26" fill="none" stroke="#E8E4D8" stroke-width="2"/></g>' for st,x,y in (("used_mall",900,620),("used_hotel",1120,560),("used_library",540,420),("used_home",640,560)))}''')
front=S('<rect width="1600" height="900" fill="none"/>')
add('hi_island_map',{'ja':'オアフ島の地図','en':'Map of Oahu'},'OAHU 2013-04','HST',[.5,.5],[back,mid,front],dict(motes=40,moteColor='rgba(120,220,240,',moteAlpha=.5),'')

# ---------- Honolulu airport ----------
p='hn'
back=S(f'''<defs>{lg(p+'s',[(0,'#5BA6D6',1),(1,'#D8ECF0',1)])}</defs><rect width="1600" height="900" fill="url(#{p}s)"/>
<path d="M0 520 L300 420 L520 470 L800 380 L1100 460 L1600 420 L1600 600 L0 600Z" fill="#3E7A58"/>
{''.join(f'<g fill="#1E3A2A"><rect x="{x}" y="380" width="10" height="220"/>{"".join(f"<ellipse cx=\"{x+5}\" cy=\"380\" rx=\"90\" ry=\"10\" transform=\"rotate({a} {x+5} 380) translate(70 0)\"/>" for a in (-160,-120,-70,-30,10,40))}</g>' for x in (160,460,1360))}''')
mid=S(f'''<path d="M0 0 H1600 V900 H0Z M60 160 H1540 V600 H60Z" fill="#E6E2D4" fill-rule="evenodd"/>{''.join(f'<rect x="{60+i*185}" y="160" width="10" height="440" fill="#B8B2A0"/>' for i in range(9))}
<rect y="600" width="1600" height="300" fill="#B9B3A2"/><rect x="0" y="0" width="1600" height="120" fill="#D6D0C0"/>
<rect x="520" y="190" width="560" height="260" rx="6" fill="#111318"/>{''.join(f'<rect x="540" y="{206+k*30}" width="{R.randint(160,260)}" height="16" fill="#F2A541" opacity=".9"/><rect x="900" y="{206+k*30}" width="140" height="16" fill="#F2A541" opacity=".9"/>' for k in range(8))}
<rect x="540" y="296" width="520" height="22" fill="#3FC8D6" opacity=".35" data-pulse=""/>''')
front=S(f'''{person(240,900,1.1,'#3A3A44')}{person(1320,900,.9,'#4A4038','long')}{person(1460,900,1.0,'#2E3640','cap')}
<rect x="900" y="760" width="160" height="120" rx="12" fill="#C9312F"/><rect x="950" y="740" width="60" height="24" rx="6" fill="none" stroke="#C9312F" stroke-width="8"/>''')
add('hi_hnl_airport',{'ja':'ホノルル国際空港','en':'Honolulu International Airport'},'HNL 2013-05-20','HST',[.5,.4],[back,mid,front],dict(motes=30),'linear-gradient(180deg,rgba(255,240,200,.15),rgba(60,90,110,.15))')

# ---------- Mira 3rd floor: the alligator ----------
p='al'
back=S(f'''<defs>{lg(p+'w',[(0,'#2A1E36',1),(1,'#140E1E',1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>
{''.join(f'<rect x="{x}" y="0" width="6" height="600" fill="#C0A6E0" opacity=".25"/>' for x in range(60,1600,120))}
<rect x="1080" y="140" width="460" height="300" fill="#3A1E2A"/>{glow(p,1310,290,260,'#FF8A4A',.6,'data-flicker=""')}<rect x="1100" y="160" width="420" height="260" fill="#FFB070" opacity=".35"/>
<rect y="560" width="1600" height="340" fill="#1A1424"/>{''.join(f'<rect x="{x}" y="560" width="160" height="340" fill="#221A2E" opacity="{.5+(x//160)%2*.5}"/>' for x in range(0,1600,160))}''')
gator='M260 560 Q300 470 420 470 L520 450 Q600 400 700 440 L780 430 Q860 380 940 450 L1020 470 Q1060 476 1060 500 L1020 520 L940 520 Q900 560 860 600 L820 640 L780 600 L700 600 L660 650 L620 610 L520 600 L460 640 L420 600 L330 600Z'
mid=S(f'''{glow(p,660,520,520,'#5CFF9D',.2)}<path d="{gator}" fill="#2E9C4A"/><path d="{gator}" fill="#1E6B32" transform="translate(0 18)" opacity=".6"/>
{''.join(f'<path d="M{x} {y} l18 -26 l18 26Z" fill="#3FC060"/>' for x,y in ((470,472),(560,452),(650,440),(740,436),(830,420),(900,440)))}
<circle cx="975" cy="465" r="9" fill="#F7F7F2"/><circle cx="977" cy="465" r="5" fill="#0B0E14"/><path d="M960 500 L1050 500" stroke="#0E3A1A" stroke-width="5"/>
<path d="M180 640 H1040 Q1080 640 1080 680 V760 H160 V680 Q160 640 180 640Z" fill="#C05878"/><rect x="160" y="700" width="920" height="70" fill="#9A3A5A"/><rect x="190" y="760" width="20" height="60" fill="#140E1E"/><rect x="1030" y="760" width="20" height="60" fill="#140E1E"/>
<g data-state="journalists">{person(1280,900,.95,'#0E0A14')}{person(1420,900,.85,'#0E0A14','long')}</g>
<g data-state="cleaner">{person(1180,880,.7,'#3A3A4A','cap')}<rect x="1225" y="720" width="30" height="160" fill="#3A3A4A"/></g>''')
front=S(f'''{seated(560,820,1.15,'#0A0810')}<rect x="420" y="820" width="290" height="80" fill="#0A0810"/>
<g data-state="cube">{isocube(687,735,12,5)}</g>''')
add('hk_mira_alligator',{'ja':'ミラホテル3階・ワニの前','en':'The Mira, 3rd floor: the alligator'},'HK 2013-06-03','HKT',[.42,.55],[back,mid,front],
    dict(motes=30,moteColor='rgba(200,255,220,',moteAlpha=.4),'linear-gradient(180deg,rgba(255,120,180,.08),rgba(20,0,40,.3))')

# ---------- Refugee flat (tong lau) ----------
p='tl'
back=S(f'''<rect width="1600" height="900" fill="#0E1418"/><rect x="980" y="120" width="400" height="360" fill="#1E2A30"/>
{''.join(f'<rect x="{1000+(i%3)*130}" y="{140+(i//3)*110}" width="110" height="90" fill="#2A3A40"/><rect x="{1010+(i%3)*130}" y="{150+(i//3)*110}" width="50" height="40" fill="#3A4C50"/>' for i in range(9))}
{''.join(f'<rect x="{R.randint(1000,1360)}" y="{R.randint(140,460)}" width="12" height="9" fill="#FFD08A" data-blink=""/>' for _ in range(10))}
<g data-state="day"><rect x="980" y="120" width="400" height="360" fill="#DCE8E0" opacity=".55"/></g>''')
mid=S(f'''<defs>{lg(p+'w',[(0,'#7C8A70',1),(1,'#4E5A48',1)])}</defs>
<path d="M0 0 H1600 V900 H0Z M980 120 H1380 V480 H980Z" fill="url(#{p}w)" fill-rule="evenodd"/><rect x="972" y="112" width="416" height="376" fill="none" stroke="#3A4436" stroke-width="16"/>
{''.join(f'<rect x="{990+i*40}" y="120" width="5" height="360" fill="#5A6650"/>' for i in range(10))}
<rect y="660" width="1600" height="240" fill="#5A5048"/>{''.join(f'<rect x="{x}" y="660" width="2" height="240" fill="#4A4038"/>' for x in range(0,1600,90))}
{fluor(560,60,380)}
<g fill="#2E3A44"><rect x="80" y="180" width="18" height="560"/><rect x="420" y="180" width="18" height="560"/><rect x="80" y="380" width="358" height="22"/><rect x="80" y="640" width="358" height="22"/></g>
<rect x="98" y="340" width="322" height="40" fill="#C9B07A"/><rect x="98" y="600" width="322" height="40" fill="#8AA0B8"/>
<path d="M500 120 L940 140" stroke="#2A2A2A" stroke-width="3"/>{''.join(f'<rect x="{520+i*70}" y="{128+i*1}" width="50" height="{R.randint(70,110)}" fill="{R.choice(["#D86A6A","#6AA0D8","#E8E4D8","#E0C060","#8AC08A"])}"/>' for i in range(6))}
<rect x="560" y="560" width="360" height="24" fill="#7A5A40"/><rect x="580" y="584" width="16" height="140" fill="#3A2A20"/><rect x="884" y="584" width="16" height="140" fill="#3A2A20"/>
<g data-state="tv_on">{glow(p,1280,600,240,'#7FB0FF',.5,'data-pulse=""')}{tv_news(1170,520,220,140)}</g><rect x="1150" y="670" width="260" height="60" fill="#3A3028"/>
<g data-state="papers"><rect x="600" y="534" width="90" height="26" fill="#F2F0E6" transform="rotate(-8 645 547)"/><rect x="700" y="536" width="70" height="22" fill="#E6E2D4"/></g>
<g data-state="map"><rect x="780" y="528" width="120" height="30" fill="#D8E4E0"/><path d="M790 545 Q830 530 890 540" stroke="#E0393E" stroke-width="3" fill="none"/></g>
<g data-state="family">{seated(300,700,.95,'#2A2430','long')}{seated(160,700,.9,'#1E1A22')}</g>
<g data-state="child">{seated(760,720,.55,'#2A2430','bun')}</g>
<g data-state="harrison">{person(1080,900,1.0,'#1A1C22','long')}</g>
<g><rect x="1440" y="420" width="60" height="140" rx="30" fill="#3A4436"/><circle cx="1470" cy="400" r="54" fill="none" stroke="#2E3630" stroke-width="10"/><g data-pulse=""><path d="M1470 400 L1470 352 M1470 400 L1512 424 M1470 400 L1428 424" stroke="#5A6650" stroke-width="12"/></g></g>''')
front=S(f'''<path d="M0 900 L0 760 Q300 720 600 780 L640 900Z" fill="#20262A"/><g data-state="cube">{isocube(502,822,11,9)}</g>''')
add('hk_tonglau_flat',{'ja':'唐楼の一室','en':'A small tenement flat'},'HK 2013-06','HKT',[.5,.5],[back,mid,front],
    dict(motes=35,moteColor='rgba(240,255,220,',moteAlpha=.4),'linear-gradient(180deg,rgba(190,220,170,.18),rgba(20,30,20,.4))','multiply')

# ---------- Hong Kong International Airport ----------
p='hg'
back=S(f'''<defs>{lg(p+'s',[(0,'#5A6A78',1),(1,'#AAB8C0',1)])}</defs><rect width="1600" height="900" fill="url(#{p}s)"/>
<path d="M0 480 L400 420 L700 460 L1100 400 L1600 450 L1600 600 L0 600Z" fill="#4A5A60"/>
<path d="M200 520 L700 500 L740 480 L760 500 L800 504 L760 516 L240 530Z" fill="#E8ECEE"/><rect x="420" y="508" width="80" height="6" fill="#1F3A78"/>''')
mid=S(f'''<path d="M0 0 H1600 V900 H0Z M40 200 H1560 V620 H40Z" fill="#DDE2E4" fill-rule="evenodd"/>
{''.join(f'<path d="M{-100+i*200} 200 Q{i*200} 40 {100+i*200} 200" stroke="#C2C8CC" stroke-width="14" fill="none"/>' for i in range(10))}
{''.join(f'<rect x="{40+i*190}" y="200" width="8" height="420" fill="#9AA4AA"/>' for i in range(9))}
<rect y="620" width="1600" height="280" fill="#C8CCC8"/>
<rect x="420" y="560" width="760" height="80" fill="#3A3E44"/><rect x="420" y="560" width="760" height="10" fill="#E0393E"/>
{''.join(screen(450+i*190,580,80,40,'#2FA7B6',2) for i in range(4))}
<g data-state="lawyer_far">{person(1460,760,.55,'#2A2E36')}</g>''')
front=S(f'''{person(220,900,1.15,'#1A1C22','cap')}{person(820,900,1.0,'#3A3E48')}<rect x="720" y="780" width="120" height="100" rx="10" fill="#22303A"/>''')
add('hk_hkg_airport',{'ja':'香港国際空港','en':'Hong Kong International Airport'},'HKG 2013-06-23','HKT',[.5,.45],[back,mid,front],
    dict(rain=120,wind=.05,motes=0),'linear-gradient(180deg,rgba(200,220,230,.2),rgba(60,70,80,.25))','multiply')

# ---------- Sheremetyevo: room behind passport control ----------
p='br'
back=S(f'''<defs>{lg(p+'w',[(0,'#5A4A3A',1),(1,'#2A2018',1)])}</defs><rect width="1600" height="900" fill="url(#{p}w)"/>
{''.join(f'<rect x="{x}" y="80" width="140" height="440" fill="#4A3A2C"/>' for x in range(120,1600,300))}
{glow(p,300,200,200,'#FFD49A',.5)}{glow(p,1300,200,200,'#FFD49A',.5)}<rect y="600" width="1600" height="300" fill="#3A2A20"/>''')
mid=S(f'''<path d="M300 620 Q300 540 380 540 H1220 Q1300 540 1300 620 V720 H300Z" fill="#4A2418"/><rect x="300" y="640" width="1000" height="90" fill="#5A2E1E"/>
{seated(560,660,1.0,'#14161C')}{seated(800,650,1.1,'#101218')}{seated(1040,660,1.0,'#14161C')}
<rect x="500" y="740" width="600" height="20" fill="#2A1E16"/><rect x="560" y="712" width="40" height="30" fill="#CFE8F0" opacity=".6"/><rect x="980" y="712" width="40" height="30" fill="#CFE8F0" opacity=".6"/>''')
front=S(f'''{seated(160,900,1.3,'#0A0A0E')}<rect x="1380" y="0" width="220" height="900" fill="#1A120C"/>''')
add('ru_svo_backroom',{'ja':'旅券審査の奥の部屋','en':'Room behind passport control'},'SVO 2013-06-23','MSK',[.5,.5],[back,mid,front],
    dict(motes=40,moteColor='rgba(255,230,190,',moteAlpha=.4),'linear-gradient(180deg,rgba(255,200,140,.1),rgba(30,15,5,.45))','multiply')

# ---------- Leaving the airport (Aug 1) ----------
p='ex'
back=S(f'''<defs>{lg(p+'s',[(0,'#C8D8E4',1),(1,'#F4F6F2',1)])}</defs><rect width="1600" height="900" fill="url(#{p}s)"/>
{glow(p,1000,260,420,'#FFFFFF',.9)}<path d="M0 560 L1600 540 L1600 900 L0 900Z" fill="#C9CCC4"/>
{''.join(f'<g><rect x="{x}" y="300" width="10" height="260" fill="#E8E8E0"/><rect x="{x}" y="{330+k*30}" width="10" height="6" fill="#2A2A2A"/></g>' for x in range(120,520,70) for k in range(1))}
<rect x="1100" y="470" width="260" height="90" rx="20" fill="#E8E4D8"/><rect x="1130" y="480" width="200" height="34" rx="10" fill="#6A7A88"/>''')
mid=S(f'''<path d="M0 0 H1600 V900 H0Z M520 120 H1480 V700 H520Z" fill="#3A3E3C" fill-rule="evenodd"/><rect x="996" y="120" width="10" height="580" fill="#2A2E2C"/>
<rect y="700" width="1600" height="200" fill="#4A4E4A"/><path d="M520 700 L1480 700 L1600 900 L400 900Z" fill="#F7F7F2" opacity=".35"/>''')
front=S(f'''{person(760,880,1.05,'#1A1C20')}{person(900,890,.98,'#24282E','long')}''')
add('ru_svo_exit',{'ja':'空港の外へ','en':'Out of the airport'},'MSK 2013-08-01','MSK',[.55,.5],[back,mid,front],
    dict(motes=50,moteColor='rgba(255,255,255,',moteAlpha=.6),'linear-gradient(180deg,rgba(255,255,255,.15),rgba(220,230,240,.1))','screen')

for sc in SC:
    d=OUT+sc['id']; os.makedirs(d,exist_ok=True); meta={k:v for k,v in sc.items() if k!='layers'}; meta['layers']=[]
    for L,n in zip(sc['layers'],['back','mid','front']):
        open(f'{d}/{n}.svg','w').write(L['svg']); meta['layers'].append({'file':n+'.svg','depth':L['depth']})
    meta.update(version='0.3.0',viewBox=[1600,900])
    json.dump(meta,open(f'{d}/scene.json','w'),indent=2,ensure_ascii=False)
json.dump(SC,open('/home/user/fx/scenes2.json','w'),ensure_ascii=False)
print([ (s['id'],s['states']) for s in SC])
