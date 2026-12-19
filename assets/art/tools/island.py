# hi_island_map v0.5: Oahu from Natural Earth 10m (public domain). 1600x900, three layers, no text.
import json, sys, os
sys.path.insert(0,'/home/user/fx')
from maps2 import View, ring, polys, G, CY, AM, RD, WH, grat
from lib import S
OUT='/mnt/project-files/snowden-game/assets/art/scenes/hi_island_map/'
W,H=1600,900
import math
class EQ:
    def __init__(s,lon0,lon1,lat0,lat1,W,H):
        s.c=math.cos(math.radians((lat0+lat1)/2)); s.k=max(W/((lon1-lon0)*s.c),H/(lat1-lat0))
        s.cx=(lon0+lon1)/2; s.cy=(lat0+lat1)/2; s.W=W; s.H=H
    def p(s,lon,lat): return s.ox+(lon-s.cx)*s.c*s.k, s.oy-(lat-s.cy)*s.k
v=EQ(-158.29,-157.64,21.25,21.72,W,H); v.k=500/0.47; v.ox=0.40*W; v.oy=0.40*H
us=[f for f in G['10m']['features'] if f['properties']['name']=='United States of America'][0]
isl=''.join(ring(v,p[0],eps=.6,minarea=40,W=W,H=H) for p in polys(us) if all(-158.5<c[0]<-157.4 and 21.1<c[1]<21.8 for c in p[0][:5]))
P=lambda ll: v.p(*ll)
def line(pts,c,w,attr=''):
    xy=[P(p) for p in pts]; return f'<path d="M'+' L'.join(f'{x:.0f} {y:.0f}' for x,y in xy)+f'" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" {attr}/>'
# ridges (approx.), freeways H-1 / H-2 / H-3 (approx.)
WAIANAE=[(-158.24,21.57),(-158.20,21.53),(-158.15,21.48),(-158.11,21.43),(-158.09,21.39)]
KOOLAU=[(-158.05,21.64),(-157.98,21.55),(-157.90,21.46),(-157.83,21.39),(-157.75,21.33),(-157.70,21.30)]
H1=[(-158.11,21.34),(-158.05,21.37),(-158.01,21.39),(-157.96,21.39),(-157.92,21.37),(-157.87,21.33),(-157.82,21.30),(-157.75,21.28)]
H2=[(-158.02,21.39),(-158.02,21.44),(-158.03,21.49),(-158.04,21.50)]
H3=[(-157.93,21.38),(-157.86,21.41),(-157.80,21.40)]
back=S(f'''<defs><radialGradient id="mps" cx=".5" cy=".45" r=".8"><stop offset="0" stop-color="#14405C"/><stop offset="1" stop-color="#050D16"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#mps)"/>
{''.join(f'<path d="{isl}" fill="none" stroke="#2E7A96" stroke-width="{w}" stroke-opacity="{o}" stroke-linejoin="round"/>' for w,o in ((90,.05),(50,.07),(22,.1)))}
{grat(v,0,(21,22),(-159,-157)) if False else ''}''')
mid=S(f'''<defs><filter id="mpsh" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="8" stdDeviation="6" flood-color="#000" flood-opacity=".6"/></filter>
<linearGradient id="mpl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2F5A46"/><stop offset="1" stop-color="#1C3A30"/></linearGradient></defs>
<path d="{isl}" fill="url(#mpl)" stroke="#6FD3DE" stroke-width="2.5" stroke-opacity=".7" filter="url(#mpsh)"/>
{line(WAIANAE,'#3E6E56',46,'opacity=".75"')}{line(KOOLAU,'#3E6E56',52,'opacity=".75"')}{line(WAIANAE,'#5A8E6E',10,'opacity=".6"')}{line(KOOLAU,'#5A8E6E',10,'opacity=".6"')}
{line(H1,'#0E1A22',9)}{line(H2,'#0E1A22',9)}{line(H3,'#0E1A22',9)}{line(H1,'#D8C38A',3.5,'opacity=".8"')}{line(H2,'#D8C38A',3.5,'opacity=".8"')}{line(H3,'#D8C38A',3.5,'opacity=".8"')}''')
SPOTS=[('used_home',(-158.01,21.386),RD),('used_library',(-158.015,21.452),AM),('used_mall',(-157.94,21.384),AM),('used_hotel',(-157.83,21.278),AM)]
fr=''
xh,yh=P(SPOTS[0][1])
for st,ll,c in SPOTS[1:]:
    x,y=P(ll); fr+=f'<path d="M{xh:.0f} {yh:.0f} L{x:.0f} {y:.0f}" stroke="{WH}" stroke-width="2" stroke-dasharray="6 8" opacity=".35"/>'
for st,ll,c in SPOTS:
    x,y=P(ll)
    fr+=f'<g data-state="{st}" data-blink=""><circle cx="{x:.0f}" cy="{y:.0f}" r="14" fill="{c}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="36" fill="none" stroke="{c}" stroke-width="3" opacity=".6"/><circle cx="{x:.0f}" cy="{y:.0f}" r="64" fill="none" stroke="{c}" stroke-width="2" opacity=".3"/></g>'
    fr+=f'<g data-state-not="{st}"><circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="{WH}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="22" fill="none" stroke="{WH}" stroke-width="2"/></g>'
x,y=P((-158.06,21.47)); fr+=f'<g opacity=".7"><rect x="{x-10:.0f}" y="{y-10:.0f}" width="20" height="20" fill="#3FC8D6" transform="rotate(45 {x:.0f} {y:.0f})"/></g>'
front=S(f'<g>{fr}</g>')
for n,s in (('back',back),('mid',mid),('front',front)): open(OUT+n+'.svg','w').write(s)
j=json.load(open(OUT+'scene.json')); j['version']='0.5.0'; j['focus']=[0.4,0.42]; j['source']='Natural Earth 10m (public domain) via world-atlas 2.0.2; ridges and freeways approximate'
json.dump(j,open(OUT+'scene.json','w'),indent=2,ensure_ascii=False)
print(len(isl))
