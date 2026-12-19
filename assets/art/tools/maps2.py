# v0.5 maps: Natural Earth (public domain, world-atlas 2.0.2). "Night ops chart" style:
# raised land plates with soft shadow, glowing coast shelf, thin borders, great-circle routes, no text.
import json, math, sys
sys.path.insert(0,'/home/user/fx')
from maps import ne1, View, _dp
OUT='/mnt/project-files/snowden-game/assets/art/cutins/'
G={r:json.load(open(f'/home/user/geo/countries-{r}.geojson')) for r in ('50m','10m')}
CY='#3FC8D6'; AM='#F2A541'; RD='#E0393E'; GR='#6BC07A'; WH='#EDE9DD'
def polys(f):
    g=f['geometry']; return g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
def ring(v,r,eps=.7,minarea=10,W=960,H=540):
    if any(c[0]>150 for c in r) and any(c[0]<-150 for c in r): r=[(c[0]+360 if c[0]<0 else c[0],c[1]) for c in r]
    pts=[v.p(*c) for c in r]; xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    if max(xs)<-30 or min(xs)>W+30 or max(ys)<-30 or min(ys)>H+30: return ''
    if (max(xs)-min(xs))*(max(ys)-min(ys))<minarea: return ''
    h=len(pts)//2; out=_dp(pts[:h+1],eps)[:-1]+_dp(pts[h:],eps)
    out=[(round(x,1),round(y,1)) for x,y in out]
    if len(out)<3: return ''
    d=f'M{out[0][0]:g} {out[0][1]:g}'
    for (a,b),(c,e) in zip(out,out[1:]): d+=f'l{c-a:.1f} {e-b:.1f}'.replace('.0 ',' ').replace('.0','') if False else f'l{round(c-a,1):g} {round(e-b,1):g}'
    return d+'z'
def cpath(v,f,**k): return ''.join(ring(v,p[0],**k) for p in polys(f))
def gc(a,b,n=48):
    (l1,p1),(l2,p2)=[(math.radians(x),math.radians(y)) for x,y in (a,b)]
    A=[math.cos(p1)*math.cos(l1),math.cos(p1)*math.sin(l1),math.sin(p1)]; B=[math.cos(p2)*math.cos(l2),math.cos(p2)*math.sin(l2),math.sin(p2)]
    w=math.acos(max(-1,min(1,sum(x*y for x,y in zip(A,B))))); out=[]
    for i in range(n+1):
        t=i/n; s1=math.sin((1-t)*w)/math.sin(w); s2=math.sin(t*w)/math.sin(w); P=[s1*x+s2*y for x,y in zip(A,B)]
        out.append((math.degrees(math.atan2(P[1],P[0])),math.degrees(math.asin(P[2]))))
    return out
def route(v,pts,c,w=3.5,dash='10 7',lift=0,attr=''):
    seq=[]
    for a,b in zip(pts,pts[1:]): seq+=gc(a,b)[(1 if seq else 0):]
    xy=[v.p(lo,la) for lo,la in seq]
    if lift:  # bow the line a little so short hops read as flights
        n=len(xy); xy=[(x,y-lift*math.sin(math.pi*i/(n-1))) for i,(x,y) in enumerate(xy)]
    d='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in xy)
    return (f'<path d="{d}" stroke="{c}" stroke-width="{w*3}" fill="none" opacity=".12" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-dasharray="{dash}" {attr}/>')
def pin(v,ll,c,r=6,pulse=False):
    x,y=v.p(*ll)
    return (f'<g {"data-pulse=\"\"" if pulse else ""}><circle cx="{x:.1f}" cy="{y:.1f}" r="{r*3}" fill="{c}" opacity=".18"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r+2}" fill="#06101A"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/></g>')
def grat(v,step,lat,lon):
    o=''
    for lo in range(lon[0],lon[1]+1,step):
        pts=[v.p(lo,la) for la in range(lat[0],lat[1]+1,2)]; o+='M'+' L'.join(f'{x:.0f} {y:.0f}' for x,y in pts)
    for la in range(lat[0]-lat[0]%step,lat[1]+1,step):
        pts=[v.p(lo,la) for lo in range(lon[0],lon[1]+1,2)]; o+='M'+' L'.join(f'{x:.0f} {y:.0f}' for x,y in pts)
    return f'<path d="{o}" stroke="#2C5470" stroke-width=".7" fill="none" opacity=".45"/>'
def chart(id,v,res,hi={},bb=None,base='#27394A',eps=1.0,extra_under='',W=960,H=540):
    feats=[f for f in G[res]['features'] if f['properties']['name']!='Antarctica']
    if bb: feats=[f for f in feats if any(bb[0]<=c[0]<=bb[1] and bb[2]<=c[1]<=bb[3] for p in polys(f) for c in p[0])]
    ds=[(f['properties']['name'],cpath(v,f,eps=eps)) for f in feats]; ds=[(n,d) for n,d in ds if d]
    land=''.join(f'<path d="{d}"/>' for n,d in ds)
    o=(f'<defs><radialGradient id="o{id}" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#12324A"/><stop offset="1" stop-color="#050D16"/></radialGradient>'
       f'<filter id="sh{id}" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="4" stdDeviation="3" flood-color="#000" flood-opacity=".6"/></filter>'
       f'<linearGradient id="l{id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".07"/><stop offset="1" stop-color="#000" stop-opacity=".12"/></linearGradient>'
       f'<g id="L{id}">{land}</g></defs>'
       f'<rect width="{W}" height="{H}" fill="url(#o{id})"/>{extra_under}'
       f'<use href="#L{id}" fill="none" stroke="{CY}" stroke-width="9" stroke-opacity=".07" stroke-linejoin="round"/>'
       f'<use href="#L{id}" fill="none" stroke="{CY}" stroke-width="3" stroke-opacity=".12" stroke-linejoin="round"/>'
       f'<use href="#L{id}" fill="{base}" stroke="#0D1A25" stroke-width=".8" stroke-linejoin="round" filter="url(#sh{id})"/>')
    o+=''.join(f'<path d="{d}" fill="{hi[n]}" stroke="#0D1A25" stroke-width=".8"/>' for n,d in ds if n in hi)
    o+=f'<use href="#L{id}" fill="url(#l{id})"/>'
    return o
def svg(title,body,W=960,H=540):
    vig=f'<defs><radialGradient id="vg" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#vg)"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><title>{title}</title>{body}{vig}</svg>'
if __name__=='__main__':
    # Five Eyes
    v=View(-130,180,-50,72)
    FIVE={'United States of America':(-77.0,38.9),'Canada':(-75.7,45.4),'United Kingdom':(-1.8,51.9),'Australia':(149.1,-35.3),'New Zealand':(174.8,-41.3)}
    body=chart('pt',v,'50m',{k:'#2A8C99' for k in FIVE})+grat(v,30,(-60,80),(-180,180))
    US,CA,UK,AU,NZ=FIVE.values()
    for a,b,l in ((UK,US,30),(UK,CA,24),(US,CA,14),(UK,AU,0),(AU,NZ,10)): body+=route(v,[a,b],CY,2.5,'1 0',l)
    body+=''.join(pin(v,ll,'#BFF3F8',5,True) for ll in FIVE.values())
    open(OUT+'ci_partners.svg','w').write(svg('Five partner agencies (Natural Earth)',body))
    # Routes from Hong Kong
    v=View(-92,122,-8,68)
    HK=(114.2,22.3); MOW=(37.6,55.8); HAV=(-82.4,23.1); UIO=(-78.5,-0.2); FRA=(8.7,50.1); REY=(-21.9,64.1); DXB=(55.3,25.3); MAD=(-3.7,40.4)
    body=chart('rt',v,'50m',{'China':'#34506A','Russia':'#34506A','Ecuador':'#2E6A50','Iceland':'#2E6A64','Cuba':'#3A5A40'})+grat(v,20,(-20,80),(-100,140))
    body+=route(v,[HK,FRA,REY],CY)+route(v,[HK,DXB,MAD,UIO],AM)+route(v,[HK,MOW,HAV,UIO],GR)
    body+=pin(v,HK,WH,7,True)+''.join(pin(v,ll,c,4) for ll,c in ((FRA,CY),(REY,CY),(DXB,AM),(MAD,AM),(MOW,GR),(HAV,GR)))+pin(v,UIO,WH,6)
    open(OUT+'ci_route_map.svg','w').write(svg('Route sketch from Hong Kong (Natural Earth)',body))
    # Morales airspace
    v=View(-12,46,33,60,pad='cover'); VIE=(16.37,48.11); MOW=(37.6,55.8)
    red={'France':'#7A2A32','Spain':'#7A2A32','Italy':'#7A2A32','Portugal':'#7A2A32'}
    body=chart('as',v,'50m',{**red,'Austria':'#2E6A64'},bb=(-30,60,25,75),eps=.8)+grat(v,10,(30,70),(-20,60))
    for n in red:
        f=[f for f in G['50m']['features'] if f['properties']['name']==n][0]
        body+=f'<path d="{cpath(v,f,eps=.8)}" fill="none" stroke="{RD}" stroke-width="2.5" stroke-dasharray="7 5" data-blink=""/>'
    body+=route(v,[MOW,VIE],WH,3.5,'12 8',40)+route(v,[VIE,(-3,44)],RD,3,'3 9',30,'opacity=".8"')
    x,y=v.p(*VIE); body+=pin(v,MOW,WH,5)+pin(v,VIE,AM,7,True)+f'<path d="M{x-12:.0f} {y-20:.0f} l12 -12 l12 12 l-6 0 l0 8 l-12 0 l0 -8Z" fill="{AM}"/>'
    open(OUT+'ci_airspace.svg','w').write(svg('Airspace closed over Western Europe (Natural Earth)',body))
    print('maps2 ok')
