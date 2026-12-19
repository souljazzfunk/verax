import os, json, random
OUT = "/mnt/project-files/snowden-game/assets/art"
for d in ["backgrounds","character_sheets","evidence_art","ui_overlays","generation_prompts"]:
    os.makedirs(f"{OUT}/{d}", exist_ok=True)

P = {  # master palette "SE-16"
 "ink":"#0B0E14","night":"#141B2B","navy":"#1F2A44","steel":"#3A4A63","fog":"#8A97A8",
 "paper":"#E8E4D8","white":"#F7F7F2","red":"#E0393E","amber":"#F2A541","magenta":"#D9468F",
 "cyan":"#3FC8D6","teal":"#1E6B66","palm":"#5FA36A","sand":"#D8C38A","fluoro":"#B9C8A6","concrete":"#6E6A64"}

def dither_defs():
    # 4x4 ordered dither patterns: 25 / 50 / 75 % coverage of a colour over transparent
    out=[]
    for name,col in P.items():
        for pct,cells in (("25",[(0,0),(2,2)]),("50",[(0,0),(2,0),(1,1),(3,1),(0,2),(2,2),(1,3),(3,3)]),("12",[(0,0)])):
            rects="".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{col}"/>' for x,y in cells)
            sz=4 if pct!="12" else 4
            out.append(f'<pattern id="d{pct}-{name}" width="{sz}" height="{sz}" patternUnits="userSpaceOnUse" patternTransform="scale(2)">{rects}</pattern>')
    return "<defs>"+"".join(out)+"</defs>"
DEFS = dither_defs()

def band(y0,y1,c_top,c_bot,x0=0,x1=960):
    """banded sky: solid top colour, dithered transition, solid bottom colour"""
    h=y1-y0; s=[]
    s.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{h}" fill="{P[c_bot]}"/>')
    s.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{h*0.45:.0f}" fill="{P[c_top]}"/>')
    s.append(f'<rect x="{x0}" y="{y0+h*0.45:.0f}" width="{x1-x0}" height="{h*0.12:.0f}" fill="url(#d50-{c_top})"/>')
    s.append(f'<rect x="{x0}" y="{y0+h*0.57:.0f}" width="{x1-x0}" height="{h*0.12:.0f}" fill="url(#d25-{c_top})"/>')
    return "".join(s)

def svg(body,w=960,h=540,title=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges"><title>{title}</title>{DEFS}{body}</svg>'

def save(path,s):
    open(f"{OUT}/{path}","w").write(s)

R=random.Random(1014)

# ---------- BG-01 Mira Hotel, room (Hong Kong, night) ----------
b=[]
b.append(f'<rect width="960" height="540" fill="{P["navy"]}"/>')
# window
b.append(f'<rect x="60" y="50" width="470" height="300" fill="{P["night"]}"/>')
for i in range(14):  # skyline
    x=60+i*34; hgt=R.randint(80,230)
    b.append(f'<rect x="{x}" y="{350-hgt}" width="30" height="{hgt}" fill="{P["ink"]}"/>')
    for wy in range(350-hgt+8,345,14):
        for wx in (x+5,x+17):
            if R.random()<0.35:
                c=R.choice(["amber","cyan","magenta","paper"])
                b.append(f'<rect x="{wx}" y="{wy}" width="6" height="5" fill="{P[c]}"/>')
b.append(f'<rect x="60" y="50" width="470" height="300" fill="url(#d12-cyan)" opacity=".5"/>')
b.append(f'<rect x="290" y="50" width="6" height="300" fill="{P["steel"]}"/>')
# curtains
b.append(f'<rect x="30" y="40" width="50" height="330" fill="{P["steel"]}"/><rect x="30" y="40" width="50" height="330" fill="url(#d25-ink)"/>')
b.append(f'<rect x="510" y="40" width="50" height="330" fill="{P["steel"]}"/><rect x="510" y="40" width="50" height="330" fill="url(#d25-ink)"/>')
# floor
b.append(f'<rect y="390" width="960" height="150" fill="{P["night"]}"/><rect y="390" width="960" height="40" fill="url(#d25-steel)"/>')
# door + pillows (privacy detail)
b.append(f'<rect x="700" y="90" width="170" height="300" fill="{P["steel"]}"/><rect x="712" y="102" width="146" height="288" fill="{P["navy"]}"/>')
b.append(f'<rect x="842" y="240" width="10" height="10" fill="{P["sand"]}"/>')
for i,(y,w) in enumerate(((330,150),(300,140),(272,130))):
    b.append(f'<rect x="{785-w//2}" y="{y}" width="{w}" height="34" rx="12" fill="{P["paper"]}"/><rect x="{785-w//2}" y="{y+18}" width="{w}" height="16" rx="8" fill="url(#d50-fog)"/>')
# lamp glow
b.append(f'<circle cx="610" cy="250" r="120" fill="url(#d12-amber)"/><circle cx="610" cy="250" r="70" fill="url(#d25-amber)"/>')
b.append(f'<rect x="595" y="225" width="30" height="40" fill="{P["amber"]}"/><rect x="606" y="265" width="8" height="60" fill="{P["ink"]}"/>')
# desk + laptop
b.append(f'<rect x="120" y="400" width="520" height="22" fill="{P["concrete"]}"/><rect x="140" y="422" width="16" height="118" fill="{P["ink"]}"/><rect x="600" y="422" width="16" height="118" fill="{P["ink"]}"/>')
b.append(f'<polygon points="300,300 470,300 480,398 290,398" fill="{P["ink"]}"/><polygon points="308,308 462,308 470,390 300,390" fill="{P["cyan"]}"/>')
b.append(f'<polygon points="308,308 462,308 470,390 300,390" fill="url(#d50-navy)"/>')
for k in range(6): b.append(f'<rect x="{318}" y="{318+k*11}" width="{R.randint(40,120)}" height="4" fill="{P["white"]}"/>')
b.append(f'<rect x="270" y="398" width="230" height="8" fill="{P["fog"]}"/>')
# red hood draped on chair (key visual motif)
b.append(f'<path d="M520 520 L540 380 Q575 350 610 380 L630 520 Z" fill="{P["red"]}"/><path d="M540 380 Q575 350 610 380 L600 400 Q575 380 550 400Z" fill="url(#d50-ink)"/>')
# glass of water
b.append(f'<rect x="200" y="376" width="22" height="24" fill="url(#d50-cyan)"/>')
save("backgrounds/bg_hk_mira_room_night.svg",svg("".join(b),title="BG-HK-01 Mira Hotel room, night"))

# ---------- BG-02 Kunia Tunnel entrance (Hawaii, dusk) ----------
b=[band(0,300,"navy","amber")]
b.append(f'<circle cx="720" cy="250" r="46" fill="{P["sand"]}"/>')
b.append(f'<path d="M0 300 Q160 130 380 170 Q600 90 960 220 L960 540 L0 540Z" fill="{P["teal"]}"/>')
b.append(f'<path d="M0 300 Q160 130 380 170 Q600 90 960 220 L960 260 Q600 150 380 220 Q160 190 0 340Z" fill="url(#d50-palm)"/>')
# concrete portal
b.append(f'<polygon points="330,250 640,250 700,430 270,430" fill="{P["concrete"]}"/>')
b.append(f'<polygon points="330,250 640,250 650,270 320,270" fill="url(#d50-paper)"/>')
b.append(f'<path d="M390 430 L390 320 Q485 260 580 320 L580 430Z" fill="{P["ink"]}"/>')
b.append(f'<rect x="470" y="300" width="30" height="8" fill="{P["amber"]}"/>')  # sodium lamp
b.append(f'<polygon points="470,308 500,308 540,430 430,430" fill="url(#d12-amber)"/>')
# road
b.append(f'<polygon points="390,430 580,430 760,540 200,540" fill="{P["steel"]}"/>')
for y in (450,480,515): b.append(f'<rect x="{483-(y-430)*0.1:.0f}" y="{y}" width="6" height="16" fill="{P["sand"]}"/>')
# fence
for x in range(0,960,24):
    if 190<x<770: continue
    b.append(f'<rect x="{x}" y="400" width="3" height="80" fill="{P["ink"]}"/>')
b.append(f'<rect x="0" y="405" width="190" height="2" fill="{P["ink"]}"/><rect x="770" y="405" width="190" height="2" fill="{P["ink"]}"/><rect x="0" y="440" width="190" height="80" fill="url(#d25-ink)"/><rect x="770" y="440" width="190" height="80" fill="url(#d25-ink)"/>')
# palms
for px,s in ((90,1),(860,1.2)):
    b.append(f'<rect x="{px}" y="{300-120*s:.0f}" width="8" height="{170*s:.0f}" fill="{P["ink"]}"/>')
    for ang in (-60,-25,10,40,75):
        b.append(f'<ellipse cx="{px+4}" cy="{300-120*s:.0f}" rx="{55*s:.0f}" ry="7" fill="{P["ink"]}" transform="rotate({ang} {px+4} {300-120*s:.0f}) translate({30*s:.0f} 0)"/>')
save("backgrounds/bg_hi_kunia_tunnel_dusk.svg",svg("".join(b),title="BG-HI-01 Kunia facility entrance, dusk"))

# ---------- BG-03 Hong Kong street, rain, night ----------
b=[f'<rect width="960" height="540" fill="{P["night"]}"/>']
xs=[0,130,250,400,560,700,840]
for i,x in enumerate(xs):
    w=(xs[i+1]-x if i+1<len(xs) else 120); top=R.randint(0,60)
    b.append(f'<rect x="{x}" y="{top}" width="{w-6}" height="{400-top}" fill="{P["ink"] if i%2 else P["navy"]}"/>')
    for wy in range(top+10,380,18):
        for wx in range(x+8,x+w-16,16):
            if R.random()<0.22: b.append(f'<rect x="{wx}" y="{wy}" width="7" height="6" fill="{P[R.choice(["amber","paper","fog"])]}"/>')
# protruding neon sign boxes (no legible text: glyph bars only)
for (x,y,w,h,c) in ((90,90,60,160,"magenta"),(300,60,80,120,"cyan"),(470,140,50,180,"red"),(640,70,90,110,"amber"),(800,120,60,150,"magenta")):
    b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{P["ink"]}" stroke="{P[c]}" stroke-width="4"/>')
    for k in range(3): b.append(f'<rect x="{x+w*0.25:.0f}" y="{y+12+k*h/3.3:.0f}" width="{w*0.5:.0f}" height="{h/5:.0f}" fill="{P[c]}"/>')
    b.append(f'<rect x="{x-20}" y="{y-20}" width="{w+40}" height="{h+40}" fill="url(#d12-{c})"/>')
# street + reflections
b.append(f'<rect y="400" width="960" height="140" fill="{P["ink"]}"/><rect y="400" width="960" height="140" fill="url(#d25-steel)"/>')
for (x,c) in ((110,"magenta"),(330,"cyan"),(485,"red"),(675,"amber"),(820,"magenta")):
    b.append(f'<rect x="{x}" y="410" width="20" height="120" fill="url(#d25-{c})"/>')
# double-deck tram silhouette
b.append(f'<rect x="560" y="300" width="250" height="150" rx="6" fill="{P["teal"]}"/><rect x="560" y="300" width="250" height="150" fill="url(#d25-ink)"/>')
for k in range(5):
    b.append(f'<rect x="{575+k*46}" y="318" width="36" height="34" fill="{P["amber"]}"/><rect x="{575+k*46}" y="372" width="36" height="34" fill="{P["paper"]}"/>')
# rain
for _ in range(220):
    x=R.randint(0,960); y=R.randint(0,520)
    b.append(f'<rect x="{x}" y="{y}" width="2" height="12" fill="{P["fog"]}" opacity=".55"/>')
# lone figure with umbrella (tail)
b.append(f'<rect x="250" y="380" width="22" height="70" fill="{P["ink"]}"/><path d="M226 384 Q261 340 296 384Z" fill="{P["ink"]}"/><rect x="256" y="364" width="10" height="20" fill="{P["ink"]}"/>')
save("backgrounds/bg_hk_street_rain_night.svg",svg("".join(b),title="BG-HK-02 Kowloon street, rain"))

# ---------- BG-04 Sheremetyevo transit zone ----------
b=[f'<rect width="960" height="540" fill="{P["fluoro"]}"/>']
b.append(f'<rect width="960" height="540" fill="url(#d25-concrete)"/>')
# ceiling perspective with light panels
b.append(f'<polygon points="0,0 960,0 620,170 340,170" fill="{P["fog"]}"/>')
for t in (0.15,0.4,0.62,0.8):
    y=170*t; xl=340*t; xr=960-340*t
    for k in range(4):
        x=xl+(xr-xl)*(0.15+0.22*k); b.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{(xr-xl)*0.12:.0f}" height="{8+14*(1-t):.0f}" fill="{P["white"]}"/>')
# far wall window w/ runway
b.append(f'<rect x="340" y="170" width="280" height="150" fill="{P["paper"]}"/><rect x="340" y="260" width="280" height="60" fill="{P["steel"]}"/>')
b.append(f'<path d="M420 250 L560 244 L580 236 L585 246 L600 248 L585 254 L440 258Z" fill="{P["white"]}"/><rect x="470" y="254" width="40" height="4" fill="{P["red"]}"/>')
b.append(f'<rect x="340" y="170" width="280" height="150" fill="url(#d12-fog)"/>')
# side walls
b.append(f'<polygon points="0,0 340,170 340,320 0,540" fill="{P["concrete"]}"/><polygon points="960,0 620,170 620,320 960,540" fill="{P["concrete"]}"/>')
b.append(f'<polygon points="0,0 340,170 340,320 0,540" fill="url(#d25-ink)"/>')
# departure board (rows abstract; real text drawn by UI layer)
b.append(f'<polygon points="690,150 880,80 880,230 690,260" fill="{P["ink"]}"/>')
for k in range(6):
    y0=165+k*16; y1=y0-12*0+ (k*-6)
    b.append(f'<polygon points="700,{170+k*16-k*1} 870,{102+k*21} 870,{110+k*21} 700,{176+k*16-k*1}" fill="{P["amber"] if k!=2 else P["red"]}"/>')
# floor
b.append(f'<polygon points="0,540 340,320 620,320 960,540" fill="{P["fog"]}"/><polygon points="0,540 340,320 620,320 960,540" fill="url(#d25-steel)"/>')
# seat rows
for k,(y,s) in enumerate(((470,1),(400,0.7),(355,0.5))):
    for side in (0,1):
        x0 = 60 if side==0 else 600
        x0 = x0 + (1-s)*240 if side==0 else x0 - (1-s)*0 + (1-s)*0
        for i in range(4):
            x=(70+(1-s)*260 if side==0 else 640-(1-s)*40)+i*48*s
            b.append(f'<rect x="{x:.0f}" y="{y-40*s:.0f}" width="{40*s:.0f}" height="{40*s:.0f}" fill="{P["navy"]}"/><rect x="{x:.0f}" y="{y:.0f}" width="{40*s:.0f}" height="{8*s+2:.0f}" fill="{P["steel"]}"/>')
# CCTV dome
b.append(f'<rect x="200" y="96" width="6" height="22" fill="{P["ink"]}"/><circle cx="203" cy="124" r="14" fill="{P["ink"]}"/><circle cx="207" cy="128" r="4" fill="{P["red"]}"/>')
save("backgrounds/bg_ru_svo_transit.svg",svg("".join(b),title="BG-RU-01 Sheremetyevo transit zone"))

# ---------- Surveillance heat overlay (UI layer art) ----------
o=[]
for y in range(0,540,4): o.append(f'<rect y="{y}" width="960" height="1" fill="{P["ink"]}" opacity=".25"/>')
for (x,y,dx,dy) in ((24,24,1,1),(936,24,-1,1),(24,516,1,-1),(936,516,-1,-1)):
    o.append(f'<path d="M{x} {y+dy*40} L{x} {y} L{x+dx*40} {y}" stroke="{P["red"]}" stroke-width="4" fill="none"/>')
o.append(f'<circle cx="60" cy="62" r="7" fill="{P["red"]}"/>')
o.append(f'<rect x="380" y="180" width="140" height="190" fill="none" stroke="{P["red"]}" stroke-width="3" stroke-dasharray="10 6"/>')
save("ui_overlays/overlay_surveillance_heat.svg",svg("".join(o),title="UI-OV-01 Surveillance heat overlay (heat>=2)"))

# ---------- Character lineup (non-likeness archetypes) ----------
HAIR={
 "short":lambda cx,t:f'<path d="M{cx-36} {t+44} Q{cx-40} {t} {cx} {t-4} Q{cx+40} {t} {cx+36} {t+44} L{cx+30} {t+22} Q{cx} {t+10} {cx-30} {t+22}Z" fill="{P["ink"]}"/>',
 "side":lambda cx,t:f'<path d="M{cx-38} {t+50} Q{cx-42} {t-4} {cx+6} {t-6} Q{cx+42} {t} {cx+38} {t+40} L{cx+10} {t+16} L{cx-30} {t+30}Z" fill="{P["ink"]}"/>',
 "long":lambda cx,t:f'<path d="M{cx-44} {t+110} L{cx-42} {t+30} Q{cx} {t-50} {cx+42} {t+30} L{cx+44} {t+110} L{cx+30} {t+110} L{cx+30} {t+28} Q{cx} {t+12} {cx-30} {t+28} L{cx-30} {t+110}Z" fill="{P["ink"]}"/>',
 "grey":lambda cx,t:f'<path d="M{cx-38} {t+46} Q{cx-40} {t-14} {cx} {t-14} Q{cx+40} {t-14} {cx+38} {t+46} L{cx+32} {t+18} Q{cx} {t+12} {cx-32} {t+18}Z" fill="{P["fog"]}"/>',
 "bun":lambda cx,t:f'<circle cx="{cx}" cy="{t-12}" r="16" fill="{P["ink"]}"/><path d="M{cx-36} {t+40} Q{cx-38} {t} {cx} {t-2} Q{cx+38} {t} {cx+36} {t+40} L{cx+30} {t+16} Q{cx} {t+8} {cx-30} {t+16}Z" fill="{P["ink"]}"/>',
}
def figure(cx,body,accent,prop,label,hair="short",h=0,sh=50,hood=False,specs=False):
    t=130+h  # top of head
    s=[f'<ellipse cx="{cx}" cy="470" rx="70" ry="10" fill="{P["ink"]}" opacity=".35"/>']
    if hood: s.append(f'<path d="M{cx-58} {t+130} Q{cx-62} {t-24} {cx} {t-28} Q{cx+62} {t-24} {cx+58} {t+130}Z" fill="{P["red"]}"/><path d="M{cx-58} {t+130} Q{cx-62} {t-24} {cx} {t-28} Q{cx+62} {t-24} {cx+58} {t+130}Z" fill="url(#d25-ink)"/>')
    s.append(f'<path d="M{cx-sh-8} 470 L{cx-sh} {t+120} Q{cx} {t+88} {cx+sh} {t+120} L{cx+sh+8} 470Z" fill="{P[body]}"/>')
    s.append(f'<path d="M{cx-sh-8} 470 L{cx-sh} {t+120} L{cx-sh+14} {t+120} L{cx-sh+4} 470Z" fill="url(#d50-ink)"/>')
    s.append(f'<rect x="{cx-12}" y="{t+70}" width="24" height="30" fill="{P["sand"]}"/><rect x="{cx-12}" y="{t+70}" width="24" height="30" fill="url(#d25-concrete)"/>')
    s.append(f'<ellipse cx="{cx}" cy="{t+40}" rx="34" ry="44" fill="{P["sand"]}"/>')
    s.append(f'<path d="M{cx+4} {t+40} Q{cx+34} {t+40} {cx+30} {t+66} Q{cx+16} {t+84} {cx} {t+84}Z" fill="url(#d25-concrete)"/>')
    s.append(HAIR[hair](cx,t))
    s.append(f'<rect x="{cx-20}" y="{t+44}" width="12" height="3" fill="{P["ink"]}"/><rect x="{cx+8}" y="{t+44}" width="12" height="3" fill="{P["ink"]}"/>')
    if specs: s.append(f'<rect x="{cx-26}" y="{t+36}" width="22" height="16" fill="none" stroke="{P["paper"]}" stroke-width="3"/><rect x="{cx+4}" y="{t+36}" width="22" height="16" fill="none" stroke="{P["paper"]}" stroke-width="3"/><rect x="{cx-4}" y="{t+42}" width="8" height="3" fill="{P["paper"]}"/>')
    s.append(prop)
    s.append(f'<rect x="{cx-sh-4}" y="{t+150}" width="{2*sh+8}" height="8" fill="{P[accent]}"/>')
    s.append(f'<text x="{cx}" y="510" text-anchor="middle" font-family="Inter, Noto Sans JP, sans-serif" font-size="15" fill="{P["paper"]}">{label}</text>')
    return "".join(s)
c=[f'<rect width="1200" height="540" fill="{P["navy"]}"/><rect y="440" width="1200" height="100" fill="url(#d25-ink)"/>']
props={
 "hero":lambda cx:f'<rect x="{cx+20}" y="360" width="62" height="40" fill="{P["ink"]}"/><rect x="{cx+24}" y="364" width="54" height="30" fill="{P["cyan"]}"/>',
 "journalist":lambda cx:f'<rect x="{cx+34}" y="330" width="60" height="40" fill="{P["fog"]}"/><rect x="{cx+34}" y="326" width="60" height="6" fill="{P["ink"]}"/>',
 "filmmaker":lambda cx:f'<rect x="{cx-86}" y="270" width="56" height="40" fill="{P["ink"]}"/><circle cx="{cx-58}" cy="290" r="13" fill="{P["cyan"]}"/><rect x="{cx-40}" y="262" width="14" height="10" fill="{P["ink"]}"/>',
 "veteran":lambda cx:f'<rect x="{cx+40}" y="320" width="30" height="42" fill="{P["paper"]}"/><rect x="{cx+44}" y="328" width="22" height="2" fill="{P["ink"]}"/><rect x="{cx+44}" y="336" width="22" height="2" fill="{P["ink"]}"/><rect x="{cx+44}" y="344" width="16" height="2" fill="{P["ink"]}"/>',
 "lawyer":lambda cx:f'<rect x="{cx+36}" y="380" width="62" height="46" fill="{P["concrete"]}"/><rect x="{cx+58}" y="372" width="18" height="10" fill="none" stroke="{P["ink"]}" stroke-width="3"/>',
 "fixer":lambda cx:f'<rect x="{cx-92}" y="270" width="34" height="110" rx="6" fill="{P["teal"]}"/><rect x="{cx+36}" y="330" width="44" height="22" fill="{P["white"]}"/><rect x="{cx+40}" y="336" width="30" height="3" fill="{P["ink"]}"/>',
}
cast=[("hero","steel","red","PC: The Analyst",dict(hair="short",h=6,sh=46,hood=True,specs=True)),
      ("journalist","ink","cyan","Columnist",dict(hair="side",h=0,sh=52)),
      ("filmmaker","night","magenta","Filmmaker",dict(hair="long",h=14,sh=42)),
      ("veteran","concrete","amber","Veteran reporter",dict(hair="grey",h=-6,sh=56,specs=True)),
      ("lawyer","steel","palm","Rights lawyer",dict(hair="side",h=-10,sh=54)),
      ("fixer","teal","sand","Travel companion",dict(hair="bun",h=18,sh=40))]
for i,(k,body,acc,lab,kw) in enumerate(cast):
    cx=100+i*200; c.append(figure(cx,body,acc,props[k](cx),lab,**kw))
save("character_sheets/cast_lineup_archetypes.svg",svg("".join(c),1200,540,"CH-00 Cast archetypes: silhouette, prop, accent colour"))

# ---------- Evidence / key items ----------
def item(name,body,title):
    save(f"evidence_art/{name}.svg",svg(f'<rect width="240" height="240" fill="{P["night"]}"/>'+body,240,240,title))
item("ev_sd_card",f'<polygon points="70,50 150,50 170,70 170,190 70,190" fill="{P["steel"]}"/><rect x="85" y="60" width="8" height="24" fill="{P["amber"]}"/><rect x="100" y="60" width="8" height="24" fill="{P["amber"]}"/><rect x="115" y="60" width="8" height="24" fill="{P["amber"]}"/><rect x="130" y="60" width="8" height="24" fill="{P["amber"]}"/><rect x="80" y="110" width="80" height="60" fill="{P["paper"]}"/><rect x="88" y="120" width="40" height="5" fill="{P["ink"]}"/>',"EV-01 microSD card")
cube="".join(f'<rect x="{60+(i%3)*42}" y="{60+(i//3)*42}" width="38" height="38" fill="{P[c]}"/>' for i,c in enumerate(["red","amber","white","palm","cyan","red","white","amber","palm"]))
item("ev_rubiks_cube",f'<rect x="56" y="56" width="130" height="130" fill="{P["ink"]}"/>'+cube,"EV-02 Puzzle cube (identification signal)")
item("ev_red_hood",f'<path d="M40 210 L70 70 Q120 20 170 70 L200 210Z" fill="{P["red"]}"/><path d="M70 70 Q120 20 170 70 L160 100 Q120 60 80 100Z" fill="url(#d50-ink)"/><rect x="95" y="160" width="50" height="10" fill="{P["cyan"]}"/>',"EV-03 Red hood (password-entry cover)")
item("ev_phones_minibar",f'<rect x="50" y="40" width="140" height="170" fill="{P["paper"]}"/><rect x="60" y="50" width="120" height="150" fill="{P["fog"]}"/><rect x="60" y="120" width="120" height="4" fill="{P["steel"]}"/><rect x="74" y="66" width="26" height="46" rx="3" fill="{P["ink"]}"/><rect x="108" y="66" width="26" height="46" rx="3" fill="{P["ink"]}"/><rect x="142" y="66" width="26" height="46" rx="3" fill="{P["ink"]}"/><rect x="74" y="140" width="30" height="50" fill="{P["cyan"]}" opacity=".7"/>',"EV-04 Phones in the minibar")
item("ev_travel_document",f'<rect x="60" y="40" width="120" height="164" fill="{P["teal"]}"/><rect x="70" y="50" width="100" height="144" fill="none" stroke="{P["sand"]}" stroke-width="2"/><circle cx="120" cy="104" r="26" fill="none" stroke="{P["sand"]}" stroke-width="4"/><rect x="88" y="150" width="64" height="6" fill="{P["sand"]}"/>',"EV-05 Emergency travel document (generic)")
item("ev_boarding_pass",f'<rect x="30" y="80" width="180" height="80" fill="{P["white"]}"/><rect x="150" y="80" width="2" height="80" fill="{P["fog"]}"/><rect x="40" y="92" width="70" height="8" fill="{P["ink"]}"/><rect x="40" y="110" width="40" height="22" fill="{P["navy"]}"/><rect x="90" y="110" width="40" height="22" fill="{P["navy"]}"/><rect x="40" y="142" width="100" height="6" fill="{P["fog"]}"/><rect x="162" y="96" width="36" height="48" fill="url(#d50-ink)"/>',"EV-06 Boarding pass (text drawn by UI)")
json.dump({"name":"SE-16","version":"0.1.0","colors":P},open(f"{OUT}/color_palette.json","w"),indent=2,ensure_ascii=False)
print("ok")
