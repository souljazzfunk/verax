# Stylized Neo-Noir portraits of the real cast. 400x500, no text. Trait-based, not photo-realistic.
import os
OUT='/mnt/project-files/snowden-game/assets/art/portraits/'
def svg(pid,P):
    sk,sks=P['skin'],P['skin_sh']; hc=P['hair']; cl=P['cloth']; bg=P['bg']
    cx=200; hw=P.get('hw',74); hh=P.get('hh',92); hy=P.get('hy',205)
    g=[]
    g.append(f'''<defs><radialGradient id="{pid}b" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></radialGradient>
<linearGradient id="{pid}k" x1="0" x2="1"><stop offset="0" stop-color="{sk}"/><stop offset=".62" stop-color="{sk}"/><stop offset="1" stop-color="{sks}"/></linearGradient>
<linearGradient id="{pid}c" x1="0" x2="1"><stop offset="0" stop-color="{cl[0]}"/><stop offset="1" stop-color="{cl[1]}"/></linearGradient>
<pattern id="{pid}h" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.3" fill="#000" opacity=".35"/></pattern>
<filter id="{pid}g"><feGaussianBlur stdDeviation="6"/></filter></defs>
<rect width="400" height="500" fill="url(#{pid}b)"/>''')
    # bg motif: city lights bokeh
    import random; R=random.Random(pid)
    for _ in range(14):
        g.append(f'<circle cx="{R.randint(0,400)}" cy="{R.randint(20,300)}" r="{R.randint(6,22)}" fill="{R.choice(P["bokeh"])}" opacity="{R.uniform(.08,.25):.2f}" filter="url(#{pid}g)"/>')
    # hair back (long hair)
    if P.get('long'):
        L=P['long']
        g.append(f'<path d="M{cx-hw-8} {hy-40} Q{cx-hw-30} {hy+80} {cx-hw-30+L[0]} {hy+L[1]} L{cx+hw+30-L[0]} {hy+L[1]} Q{cx+hw+30} {hy+80} {cx+hw+8} {hy-40} Z" fill="{hc}"/>')
    # body
    sw=P.get('sw',150)
    g.append(f'<path d="M{cx-sw} 500 Q{cx-sw+6} {hy+150} {cx-40} {hy+118} L{cx+40} {hy+118} Q{cx+sw-6} {hy+150} {cx+sw} 500Z" fill="url(#{pid}c)"/>')
    # neck
    g.append(f'<path d="M{cx-28} {hy+60} L{cx-30} {hy+125} Q{cx} {hy+140} {cx+30} {hy+125} L{cx+28} {hy+60}Z" fill="{sks}"/>')
    col=P.get('collar')
    if col=='shirt_tie':
        g.append(f'<path d="M{cx-40} {hy+118} L{cx} {hy+170} L{cx+40} {hy+118} L{cx+20} {hy+112} L{cx} {hy+135} L{cx-20} {hy+112}Z" fill="{P.get("shirt","#E8E6E0")}"/><path d="M{cx-9} {hy+138} L{cx+9} {hy+138} L{cx+13} {hy+250} L{cx} {hy+268} L{cx-13} {hy+250}Z" fill="{P.get("tie","#3A3F6A")}"/>')
        g.append(f'<path d="M{cx-40} {hy+118} L{cx-12} {hy+240} L{cx-70} {hy+150}Z M{cx+40} {hy+118} L{cx+12} {hy+240} L{cx+70} {hy+150}Z" fill="{cl[1]}" opacity=".9"/>')
    elif col=='open':
        g.append(f'<path d="M{cx-34} {hy+116} L{cx} {hy+175} L{cx+34} {hy+116} L{cx+44} {hy+132} L{cx} {hy+200} L{cx-44} {hy+132}Z" fill="{cl[1]}"/><path d="M{cx-22} {hy+120} L{cx} {hy+170} L{cx+22} {hy+120}Z" fill="{sks}"/>')
    elif col=='crew':
        g.append(f'<path d="M{cx-40} {hy+118} Q{cx} {hy+150} {cx+40} {hy+118}" stroke="{cl[1]}" stroke-width="8" fill="none"/>')
    elif col=='jacket':
        g.append(f'<path d="M{cx-36} {hy+118} L{cx-6} {hy+230} L{cx-74} {hy+160}Z M{cx+36} {hy+118} L{cx+6} {hy+230} L{cx+74} {hy+160}Z" fill="{cl[1]}"/><path d="M{cx-30} {hy+120} Q{cx} {hy+150} {cx+30} {hy+120} L{cx+6} {hy+230} L{cx-6} {hy+230}Z" fill="{P.get("shirt","#2A2D36")}"/>')
    # ears
    g.append(f'<ellipse cx="{cx-hw+2}" cy="{hy+8}" rx="12" ry="20" fill="{sk}"/><ellipse cx="{cx+hw-2}" cy="{hy+8}" rx="12" ry="20" fill="{sks}"/>')
    # head (jaw param)
    jw=P.get('jaw',.62)
    g.append(f'<path d="M{cx-hw} {hy-20} Q{cx-hw} {hy-hh} {cx} {hy-hh} Q{cx+hw} {hy-hh} {cx+hw} {hy-20} Q{cx+hw} {hy+50} {cx+hw*jw} {hy+80} Q{cx} {hy+hh+8} {cx-hw*jw} {hy+80} Q{cx-hw} {hy+50} {cx-hw} {hy-20}Z" fill="url(#{pid}k)"/>')
    # cheek/jaw shadow halftone
    g.append(f'<path d="M{cx+hw*.25} {hy-60} Q{cx+hw} {hy-50} {cx+hw} {hy-20} Q{cx+hw} {hy+50} {cx+hw*jw} {hy+80} Q{cx+20} {hy+95} {cx+10} {hy+92} Q{cx+40} {hy+20} {cx+hw*.25} {hy-60}Z" fill="url(#{pid}h)"/>')
    if P.get('stubble'):
        g.append(f'<path d="M{cx-hw*.85} {hy+30} Q{cx-hw*jw} {hy+80} {cx} {hy+hh+6} Q{cx+hw*jw} {hy+80} {cx+hw*.85} {hy+30} Q{cx} {hy+70} {cx-hw*.85} {hy+30}Z" fill="{P["stubble"]}" opacity=".2"/>')
    if P.get('beard'):
        g.append(f'<path d="M{cx-hw*.9} {hy+10} Q{cx-hw*jw-4} {hy+90} {cx} {hy+hh+14} Q{cx+hw*jw+4} {hy+90} {cx+hw*.9} {hy+10} Q{cx+40} {hy+60} {cx} {hy+58} Q{cx-40} {hy+60} {cx-hw*.9} {hy+10}Z" fill="{P["beard"]}"/>')
    # features
    ey=hy-8; ex=P.get('ex',28); br=P.get('brow',hc)
    g.append(f'<path d="M{cx-ex-18} {ey-18} Q{cx-ex} {ey-24-P.get("arch",0)} {cx-ex+16} {ey-17}" stroke="{br}" stroke-width="{P.get("bw",5)}" fill="none" stroke-linecap="round"/><path d="M{cx+ex-16} {ey-17} Q{cx+ex} {ey-24-P.get("arch",0)} {cx+ex+18} {ey-18}" stroke="{br}" stroke-width="{P.get("bw",5)}" fill="none" stroke-linecap="round"/>')
    g.append(f'<ellipse cx="{cx-ex}" cy="{ey}" rx="9" ry="{P.get("eh",4.5)}" fill="#1A1416"/><ellipse cx="{cx+ex}" cy="{ey}" rx="9" ry="{P.get("eh",4.5)}" fill="#1A1416"/><circle cx="{cx-ex+3}" cy="{ey-1}" r="1.6" fill="#BFF3F8"/><circle cx="{cx+ex+3}" cy="{ey-1}" r="1.6" fill="#BFF3F8"/>')
    g.append(f'<path d="M{cx-ex-12} {ey+8} Q{cx-ex} {ey+12} {cx-ex+12} {ey+8} M{cx+ex-12} {ey+8} Q{cx+ex} {ey+12} {cx+ex+12} {ey+8}" stroke="{sks}" stroke-width="2" fill="none" opacity=".7"/>')
    g.append(f'<path d="M{cx+2} {ey+6} L{cx+10} {ey+40} Q{cx+2} {ey+46} {cx-8} {ey+42}" stroke="{sks}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    mw=P.get('mw',20); my=ey+62
    g.append(f'<path d="M{cx-mw} {my} Q{cx} {my+P.get("smile",3)} {cx+mw} {my}" stroke="#6A3A36" stroke-width="4" fill="none" stroke-linecap="round"/>')
    if P.get('lines'): g.append(f'<path d="M{cx-34} {ey+40} Q{cx-38} {ey+58} {cx-30} {ey+72} M{cx+34} {ey+40} Q{cx+38} {ey+58} {cx+30} {ey+72}" stroke="{sks}" stroke-width="2.5" fill="none" opacity=".8"/>')
    # glasses
    if P.get('glasses'):
        gc=P['glasses']; gr=P.get('gr',(22,15))
        g.append(f'<g fill="#BFE8F0" fill-opacity=".08" stroke="{gc}" stroke-width="3.5"><rect x="{cx-ex-gr[0]}" y="{ey-gr[1]}" width="{2*gr[0]}" height="{2*gr[1]}" rx="{P.get("grx",7)}"/><rect x="{cx+ex-gr[0]}" y="{ey-gr[1]}" width="{2*gr[0]}" height="{2*gr[1]}" rx="{P.get("grx",7)}"/></g><path d="M{cx-ex+gr[0]} {ey-3} Q{cx} {ey-9} {cx+ex-gr[0]} {ey-3} M{cx-ex-gr[0]} {ey-6} L{cx-hw+4} {ey-10} M{cx+ex+gr[0]} {ey-6} L{cx+hw-4} {ey-10}" stroke="{gc}" stroke-width="3" fill="none"/><path d="M{cx+ex-8} {ey-11} l10 0" stroke="#FFFFFF" stroke-width="2" opacity=".6"/>')
    # hair front
    g.append(P['hairfn'](cx,hy,hw,hh,hc))
    # rim light + key
    g.append(f'<path d="M{cx+hw} {hy-30} Q{cx+hw+2} {hy+40} {cx+hw*jw} {hy+82}" stroke="{P.get("rim","#3FC8D6")}" stroke-width="4" fill="none" opacity=".85"/><path d="M{cx+sw-8} 500 Q{cx+sw-12} {hy+160} {cx+44} {hy+122}" stroke="{P.get("rim","#3FC8D6")}" stroke-width="4" fill="none" opacity=".6"/>')
    g.append(f'<rect width="400" height="500" fill="none" stroke="#0B0E14" stroke-width="10"/><rect width="400" height="500" fill="url(#{pid}h)" opacity=".12"/>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 500" role="img">'+''.join(g)+'</svg>'

# hair styles
def short(recede=0,top=14,side=10):
    return lambda cx,hy,hw,hh,c: f'<path d="M{cx-hw-4} {hy-6} Q{cx-hw-8} {hy-hh-6} {cx} {hy-hh-top} Q{cx+hw+8} {hy-hh-6} {cx+hw+4} {hy-6} L{cx+hw-side} {hy-30} Q{cx+hw-12} {hy-hh+20+recede} {cx+30} {hy-hh+14+recede} Q{cx} {hy-hh+24+recede*1.3} {cx-30} {hy-hh+14+recede} Q{cx-hw+12} {hy-hh+20+recede} {cx-hw+side} {hy-30}Z" fill="{c}"/>'
def thin(c2):
    return lambda cx,hy,hw,hh,c: f'<path d="M{cx-hw-4} {hy-4} Q{cx-hw-6} {hy-60} {cx-hw+18} {hy-hh+8} L{cx-hw+14} {hy-36}Z M{cx+hw+4} {hy-4} Q{cx+hw+6} {hy-60} {cx+hw-18} {hy-hh+8} L{cx+hw-14} {hy-36}Z" fill="{c}"/><path d="M{cx-50} {hy-hh+6} Q{cx} {hy-hh-6} {cx+50} {hy-hh+6}" stroke="{c2}" stroke-width="6" fill="none" opacity=".7"/>'
def bald(c):
    return lambda cx,hy,hw,hh,cc: f'<path d="M{cx-hw-4} {hy-2} Q{cx-hw-6} {hy-50} {cx-hw+10} {hy-64} L{cx-hw+12} {hy-30}Z M{cx+hw+4} {hy-2} Q{cx+hw+6} {hy-50} {cx+hw-10} {hy-64} L{cx+hw-12} {hy-30}Z" fill="{cc}"/><ellipse cx="{cx-20}" cy="{hy-hh+22}" rx="26" ry="10" fill="#FFFFFF" opacity=".18"/>'
def pulled(c):
    return lambda cx,hy,hw,hh,cc: f'<path d="M{cx-hw-6} {hy+10} Q{cx-hw-10} {hy-hh-4} {cx} {hy-hh-12} Q{cx+hw+10} {hy-hh-4} {cx+hw+6} {hy+10} Q{cx+hw-2} {hy-40} {cx+hw-20} {hy-hh+30} Q{cx+10} {hy-hh+10} {cx-10} {hy-hh+20} Q{cx-hw+14} {hy-hh+26} {cx-hw+6} {hy-20}Z" fill="{cc}"/>'
def centerpart(c):
    return lambda cx,hy,hw,hh,cc: (f'<path d="M{cx-hw-12} {hy+70} Q{cx-hw-18} {hy-hh+10} {cx-6} {hy-hh-10} Q{cx-hw+10} {hy-hh+36} {cx-hw+6} {hy-10} Q{cx-hw+2} {hy+40} {cx-hw+10} {hy+90}Z" fill="{cc}"/>'
      f'<path d="M{cx+hw+12} {hy+70} Q{cx+hw+18} {hy-hh+10} {cx-2} {hy-hh-10} Q{cx+hw-6} {hy-hh+30} {cx+hw-6} {hy-10} Q{cx+hw-2} {hy+40} {cx+hw-10} {hy+90}Z" fill="{cc}"/>'
      f'<path d="M{cx-6} {hy-hh-10} Q{cx-40} {hy-hh+6} {cx-hw+8} {hy-30}" stroke="#F2DDB0" stroke-width="3" opacity=".35" fill="none"/><path d="M{cx+2} {hy-hh-10} Q{cx+40} {hy-hh+4} {cx+hw-8} {hy-30}" stroke="#F2DDB0" stroke-width="3" opacity=".25" fill="none"/>')
def longfront(c):
    return lambda cx,hy,hw,hh,cc: f'<path d="M{cx-hw-10} {hy+60} Q{cx-hw-14} {hy-hh-8} {cx+6} {hy-hh-12} Q{cx+hw+14} {hy-hh-6} {cx+hw+10} {hy+60} Q{cx+hw-2} {hy-30} {cx+hw-22} {hy-hh+34} Q{cx+12} {hy-hh+12} {cx-24} {hy-hh+26} Q{cx-hw+6} {hy-40} {cx-hw-2} {hy+60}Z" fill="{cc}"/><path d="M{cx-30} {hy-hh+4} Q{cx+20} {hy-hh-6} {cx+60} {hy-hh+24}" stroke="#FFFFFF" stroke-width="4" opacity=".25" fill="none"/>'

SK=('#E7B89A','#B9826A'); SK2=('#DDB08C','#A8785C'); SK3=('#D9AE84','#A57A56')
HK=('#0E2A33','#05090D'); MO=('#2A1418','#0A0709'); HI=('#203A3A','#090F12'); NY=('#1C2236','#07080E')
C=dict(
 greenwald=dict(skin=SK[0],skin_sh=SK[1],hair='#3A2A22',cloth=('#2C3A55','#1A2236'),collar='open',bg=HK,bokeh=['#3FC8D6','#F2A541'],hairfn=short(recede=10,top=8),hw=72,hh=90,jaw=.6,stubble='#5A4A44',arch=3,mw=22,smile=4,lines=1),
 poitras=dict(skin='#E3B79C',skin_sh='#AE8068',hair='#2A1E1A',cloth=('#1E1E24','#101014'),collar='crew',bg=HK,bokeh=['#3FC8D6','#8E7BD0'],hairfn=pulled(0),long=(60,105),hw=66,hh=88,jaw=.55,ex=26,mw=16,smile=0,eh=4,arch=1,bw=4),
 macaskill=dict(skin='#EAB9A0',skin_sh='#B88068',hair='#D8D6D2',brow='#B8B4AE',cloth=('#4A4A50','#2A2A30'),collar='shirt_tie',shirt='#D8E0E8',tie='#6A2A30',bg=HK,bokeh=['#F2A541','#3FC8D6'],hairfn=thin('#D8D6D2'),glasses='#2A2622',hw=76,hh=90,jaw=.66,lines=1,smile=5,mw=22),
 gellman=dict(skin=SK[0],skin_sh=SK[1],hair='#A8A49E',cloth=('#3A4256','#222838'),collar='open',bg=NY,bokeh=['#F2A541','#E8E8F0'],hairfn=short(recede=16,top=4,side=14),glasses='#1A1A1E',gr=(21,13),hw=72,hh=90,jaw=.62,smile=2,lines=1),
 harrison=dict(skin='#EFC6AE',skin_sh='#BE9078',hair='#E0C88A',cloth=('#2A2E3A','#161922'),collar='jacket',shirt='#3A3F4C',bg=MO,bokeh=['#F2A541','#E0393E'],hairfn=longfront(0),long=(48,150),hw=64,hh=88,jaw=.52,ex=25,mw=15,smile=2,eh=4.5,bw=3.5,arch=2),
 kucherena=dict(skin='#E2AE94',skin_sh='#AC7A62',hair='#6A625C',cloth=('#2A2A30','#16161A'),collar='shirt_tie',shirt='#E8E8EC',tie='#3A2A5A',bg=MO,bokeh=['#F2A541','#E0393E'],hairfn=bald('#6A625C'),hw=82,hh=92,jaw=.72,sw=170,lines=1,smile=1,mw=24,bw=6),
 tibbo=dict(skin=SK[0],skin_sh=SK[1],hair='#C8C6C2',cloth=('#33373F','#1C1E24'),collar='shirt_tie',shirt='#DDE6F0',tie='#2A4A6A',bg=HK,bokeh=['#3FC8D6','#F2A541'],hairfn=short(recede=8,top=6,side=12),hw=68,hh=92,jaw=.56,smile=2,mw=19),
 ho=dict(skin=SK3[0],skin_sh=SK3[1],hair='#4A4644',cloth=('#2E3440','#191D24'),collar='shirt_tie',shirt='#E6E8EA',tie='#7A2A2A',bg=HK,bokeh=['#3FC8D6','#E0393E'],hairfn=short(recede=12,top=6),glasses='#3A3632',grx=4,hw=74,hh=88,jaw=.64,smile=4,lines=1),
 lindsay=dict(skin='#F0CDB4',skin_sh='#C99A80',hair='#A77E52',brow='#7A5A3A',cloth=('#2F5A66','#1C3840'),collar='crew',bg=HI,bokeh=['#F2A541','#FFD08A'],hairfn=centerpart(0),long=(34,170),hw=60,hh=84,jaw=.5,ex=24,mw=15,smile=7,eh=5,bw=3,arch=4,rim='#F2A541'),
)
PIXEL={'greenwald','poitras','gellman','harrison','kucherena','ho','macaskill','lindsay'}  # v0.5: made by pix.py
for k,P in C.items():
    if k not in PIXEL: open(OUT+k+'.svg','w').write(svg(k,P))
print(len(C))

# Non-face silhouette cards for fictional / pseudonymous speakers (no likeness).
def sil(pid,bg,bokeh,hair='short',build=1.0,rim='#3FC8D6',cloth='#0E1118'):
    import random; R=random.Random(pid); cx=200; hy=200
    g=[f'<defs><radialGradient id="{pid}b" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></radialGradient><filter id="{pid}g"><feGaussianBlur stdDeviation="6"/></filter><pattern id="{pid}h" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.3" fill="#000" opacity=".35"/></pattern></defs><rect width="400" height="500" fill="url(#{pid}b)"/>']
    for _ in range(14): g.append(f'<circle cx="{R.randint(0,400)}" cy="{R.randint(20,300)}" r="{R.randint(6,22)}" fill="{R.choice(bokeh)}" opacity="{R.uniform(.08,.25):.2f}" filter="url(#{pid}g)"/>')
    sw=150*build; c='#07080C'
    if hair=='long': g.append(f'<path d="M{cx-62} {hy-56} Q{cx-104} {hy+60} {cx-74} {hy+150} L{cx+74} {hy+150} Q{cx+104} {hy+60} {cx+62} {hy-56}Z" fill="{c}"/>')
    g.append(f'<path d="M{cx-sw} 500 Q{cx-sw+6} {hy+150} {cx-40} {hy+118} L{cx+40} {hy+118} Q{cx+sw-6} {hy+150} {cx+sw} 500Z" fill="{cloth}"/><rect x="{cx-26}" y="{hy+50}" width="52" height="80" fill="{c}"/>')
    g.append(f'<ellipse cx="{cx}" cy="{hy}" rx="{70*min(build,1.1):.0f}" ry="90" fill="{c}"/>')
    if hair=='bun': g.append(f'<circle cx="{cx+10}" cy="{hy-96}" r="26" fill="{c}"/>')
    if hair=='cap': g.append(f'<path d="M{cx-74} {hy-40} Q{cx} {hy-130} {cx+74} {hy-40} L{cx+120} {hy-34} L{cx+74} {hy-24}Z" fill="{c}"/>')
    g.append(f'<path d="M{cx+64} {hy-50} Q{cx+76} {hy+10} {cx+50} {hy+70}" stroke="{rim}" stroke-width="4" fill="none" opacity=".85"/><path d="M{cx+sw-8} 500 Q{cx+sw-12} {hy+160} {cx+44} {hy+122}" stroke="{rim}" stroke-width="4" fill="none" opacity=".6"/>')
    g.append(f'<rect width="400" height="500" fill="none" stroke="#0B0E14" stroke-width="10"/><rect width="400" height="500" fill="url(#{pid}h)" opacity=".12"/>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 500" role="img">'+''.join(g)+'</svg>'
HIW=('#5E6B62','#20262A')
SIL=dict(kay=(HIW,['#F4FFF0','#7FB0FF'],'bun',1.0,'#9FE7F0','#2B2F3A'),
 supervisor=(HIW,['#F4FFF0','#7FB0FF'],'short',1.15,'#9FE7F0','#22262E'),
 neighbor=(HI,['#F2A541','#3FC8D6'],'cap',1.05,'#F2A541','#2A3A3A'),
 front_desk=(('#3A2A40','#0E0A12'),['#F2A541','#FFD08A'],'bun',0.95,'#F2A541','#3A1E28'),
 suits=(MO,['#E0393E','#F2A541'],'short',1.2,'#E0393E','#141418'),
 wong=(HK,['#3FC8D6','#F2A541'],'short',1.0,'#3FC8D6','#1E2430'),
 maricel=(('#2E3A2A','#0C100A'),['#F2A541','#5FA36A'],'long',0.95,'#F2A541','#3A2A30'),
 ravin=(('#2E3A2A','#0C100A'),['#F2A541','#5FA36A'],'short',1.05,'#F2A541','#2A3440'),
 dilini=(('#2E3A2A','#0C100A'),['#F2A541','#5FA36A'],'long',0.95,'#F2A541','#3A3448'),
 saman=(('#2E3A2A','#0C100A'),['#F2A541','#5FA36A'],'short',1.0,'#F2A541','#34302A'))
for k,a in SIL.items(): open(OUT+k+'.svg','w').write(sil(k,*a))
print('sil',len(SIL))

# v0.5: Lindsay / Tibbo have no rights-safe photo on Wikimedia Commons -> back-lit pixel silhouettes (no face), not a guessed likeness.
open('/home/user/fx/vec/lindsay_sil.svg','w').write(sil('lindsay',('#6A5A3A','#1A140C'),['#FFD08A','#F2A541','#FFF0C8'],'long',0.95,'#FFD08A','#2F5A66'))
open('/home/user/fx/vec/tibbo_sil.svg','w').write(sil('tibbo',HK,['#3FC8D6','#F2A541'],'short',1.05,'#9FE7F0','#262A33'))
