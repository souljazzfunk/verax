# Real-map cut-ins from Natural Earth (public domain, via world-atlas). 960x540.
import json, math, sys
sys.path.insert(0,'/home/user/fx'); from lib import rg, glow
OUT='/mnt/project-files/snowden-game/assets/art/cutins/'
G={r:json.load(open(f'/home/user/geo/countries-{r}.geojson')) for r in ('110m','50m')}
def ne1(lon,lat):  # Natural Earth I projection, radians in, unit out
    l=math.radians(lon); p=math.radians(lat); p2=p*p
    x=l*(0.8707-0.131979*p2-0.013791*p2**2+0.003971*p2**5-0.001529*p2**6)
    y=p*(1.007226+0.015085*p2-0.044475*p2**3+0.028874*p2**4-0.005916*p2**5)
    return x,y
class View:
    def __init__(s,lon0,lon1,lat0,lat1,W=960,H=540,pad=0):
        xs=[ne1(lo,la)[0] for lo in (lon0,lon1) for la in (lat0,lat1,0)]; ys=[ne1(lo,la)[1] for lo in (lon0,lon1,(lon0+lon1)/2) for la in (lat0,lat1)]
        s.x0,s.x1,s.y0,s.y1=min(xs),max(xs),min(ys),max(ys); s.k=(max if pad=='cover' else min)(W/(s.x1-s.x0),H/(s.y1-s.y0)); s.W,s.H=W,H
        s.ox=(W-(s.x1-s.x0)*s.k)/2; s.oy=(H-(s.y1-s.y0)*s.k)/2
    def p(s,lon,lat):
        x,y=ne1(lon,lat); return s.ox+(x-s.x0)*s.k, s.oy+(s.y1-y)*s.k
def _dp(pts,eps):
    if len(pts)<3: return pts
    (x0,y0),(x1,y1)=pts[0],pts[-1]; dx,dy=x1-x0,y1-y0; L=(dx*dx+dy*dy)**.5 or 1e-9
    i,dm=0,0
    for k in range(1,len(pts)-1):
        d=abs(dy*pts[k][0]-dx*pts[k][1]+x1*y0-y1*x0)/L
        if d>dm: i,dm=k,d
    if dm<=eps: return [pts[0],pts[-1]]
    return _dp(pts[:i+1],eps)[:-1]+_dp(pts[i:],eps)
def ring_path(v,ring,minstep=1.2,eps=0.9):
    if any(c[0]>150 for c in ring) and any(c[0]<-150 for c in ring):
        ring=[(c[0]+360 if c[0]<0 else c[0],c[1]) for c in ring]
    pts=[v.p(*c) for c in ring]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    if max(xs)<-20 or min(xs)>980 or max(ys)<-20 or min(ys)>560: return ''
    if (max(xs)-min(xs))*(max(ys)-min(ys))<6: return ''
    h=len(pts)//2
    out=_dp(pts[:h+1],eps)[:-1]+_dp(pts[h:],eps)
    out=[(round(x),round(y)) for x,y in out]
    out=[p for i,p in enumerate(out) if i==0 or p!=out[i-1]]
    if len(out)<3: return ''
    d=f'M{out[0][0]} {out[0][1]}'
    for (a,b),(c,e) in zip(out,out[1:]): d+=f'l{c-a} {e-b}'
    return d+'z'
def country_path(v,f):
    g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    return ''.join(ring_path(v,r) for poly in polys for r in poly[:1] if True)
def inbox(f,bb):
    g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    return any(bb[0]<=c[0]<=bb[1] and bb[2]<=c[1]<=bb[3] for p in polys for c in p[0])
def land(v,res,hi={},base='#22394A',stroke='#0B1622',bb=None):
    o=''
    for f in G[res]['features']:
        if f['properties']['name']=='Antarctica': continue
        if bb and not inbox(f,bb): continue
        d=country_path(v,f)
        if not d: continue
        c=hi.get(f['properties']['name'],base)
        o+=f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width=".7"/>'
    return o
def grat(v,step=30,lat=(-60,80),lon=(-180,180)):
    o=''
    for lo in range(lon[0],lon[1]+1,step):
        pts=[v.p(lo,la) for la in range(lat[0],lat[1]+1,5)]; o+='<path d="M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'" stroke="#2A4A60" stroke-width=".8" fill="none" opacity=".5"/>'
    for la in range(-60,81,step):
        if not lat[0]<=la<=lat[1]: continue
        pts=[v.p(lo,la) for lo in range(lon[0],lon[1]+1,5)]; o+='<path d="M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'" stroke="#2A4A60" stroke-width=".8" fill="none" opacity=".5"/>'
    return o
def arc(v,a,b,c,w=3,dash='',bend=.25,attr=''):
    (x0,y0),(x1,y1)=v.p(*a),v.p(*b); mx,my=(x0+x1)/2,(y0+y1)/2; dx,dy=x1-x0,y1-y0
    cx,cy=mx-dy*bend,my+dx*bend*-1 if False else my-abs(dx)*bend
    return f'<path d="M{x0:.1f} {y0:.1f} Q{cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" {"stroke-dasharray=%r"%dash if dash else ""} {attr}/>'.replace("'",'"')
def dot(v,ll,c,r=6,ring=True,attr=''):
    x,y=v.p(*ll); return f'<g {attr}><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/>'+(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*2.6}" fill="none" stroke="{c}" stroke-width="2" opacity=".55"/>' if ring else '')+'</g>'
def svg(id,title,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" preserveAspectRatio="xMidYMid slice"><title>{title}</title><defs>{rg("sea"+id,[(0,"#10283C",1),(1,"#050C16",1)],.5,.45,.8)}</defs><rect width="960" height="540" fill="url(#sea{id})"/>{body}</svg>'
CY='#3FC8D6'; AM='#F2A541'; RD='#E0393E'; GR='#5FA36A'; WH='#E8E4D8'
if __name__=="__main__":
    # --- Five Eyes ---
    v=View(-168,192,-50,80)
    FIVE={'United States of America':(-77.0,38.9),'Canada':(-75.7,45.4),'United Kingdom':(-1.8,51.9),'Australia':(149.1,-35.3),'New Zealand':(174.8,-41.3)}
    body=grat(v,30,(-50,80),(-180,190))+land(v,'110m',{k:'#2A8C99' for k in FIVE})
    US,CA,UK,AU,NZ=FIVE.values()
    body+=arc(v,UK,US,CY,2.5,'',.18)+arc(v,UK,CA,CY,2.5,'',.22)+arc(v,US,CA,CY,2.5,'',.4)+arc(v,AU,NZ,CY,2.5,'',.3)+arc(v,UK,AU,CY,2.5,'',.1,'opacity=".8"')
    for a_,b_ in ((US,AU),(CA,NZ)):  # across the Pacific: leave the left edge, come back on the right
        xa,ya=v.p(*a_); xb,yb=v.p(*b_); body+=f'<path d="M{xa:.0f} {ya:.0f} Q{xa*0.5:.0f} {ya+40:.0f} -10 {(ya+yb)/2:.0f}" stroke="{CY}" stroke-width="2.5" fill="none" opacity=".8"/><path d="M970 {(ya+yb)/2:.0f} Q{(xb+960)/2:.0f} {yb-30:.0f} {xb:.0f} {yb:.0f}" stroke="{CY}" stroke-width="2.5" fill="none" opacity=".8"/>'
    body+=''.join(dot(v,ll,CY,6,True,'data-pulse=""') for ll in FIVE.values())
    open(OUT+'ci_partners.svg','w').write(svg('pt','Five partner agencies (Natural Earth)',body))
    # --- Route choices from Hong Kong ---
    v=View(-110,150,-35,72)
    HK=(114.2,22.3); MOW=(37.6,55.8); HAV=(-82.4,23.1); UIO=(-78.5,-0.2); FRA=(8.7,50.1); REY=(-21.9,64.1); DXB=(55.3,25.3); MAD=(-3.7,40.4)
    body=grat(v,30,(-35,72),(-110,150))+land(v,'110m',{'China':'#2E4656','Russia':'#2E4656','Ecuador':'#2E5A44','Iceland':'#2E5A54'})
    body+=arc(v,HK,FRA,CY,4,'12 8',.18)+arc(v,FRA,REY,CY,4,'12 8',.18)
    body+=arc(v,HK,DXB,AM,4,'12 8',.14)+arc(v,DXB,MAD,AM,4,'12 8',.14)+arc(v,MAD,UIO,AM,4,'12 8',.12)
    body+=arc(v,HK,MOW,GR,4,'12 8',.18)+arc(v,MOW,HAV,GR,4,'12 8',.2)+arc(v,HAV,UIO,GR,4,'12 8',.15)
    body+=dot(v,HK,WH,8,True,'data-pulse=""')+''.join(dot(v,ll,c,5,False) for ll,c in ((FRA,CY),(REY,CY),(DXB,AM),(MAD,AM),(MOW,GR),(HAV,GR),(UIO,WH)))
    open(OUT+'ci_route_map.svg','w').write(svg('rt','Route sketch from Hong Kong (Natural Earth)',body))
    # --- Morales: closed airspace over Europe ---
    v=View(-14,44,34,62)
    VIE=(16.37,48.11)
    body=grat(v,10,(30,70),(-20,50))+land(v,'50m',bb=(-25,55,28,72),hi={'France':'#6A2A30','Spain':'#6A2A30','Italy':'#6A2A30','Portugal':'#6A2A30','Austria':'#2E5A54','Russia':'#2E4656'})
    for n in ('France','Spain','Italy','Portugal'):
        f=[f for f in G['50m']['features'] if f['properties']['name']==n][0]
        body+=f'<path d="{country_path(v,f)}" fill="none" stroke="{RD}" stroke-width="2.5" stroke-dasharray="7 5" data-blink=""/>'
    x0,y0=v.p(*MOW) if False else v.p(44,56); x1,y1=v.p(*VIE)
    body+=f'<path d="M{x0:.0f} {y0:.0f} Q{(x0+x1)/2:.0f} {min(y0,y1)-60:.0f} {x1:.0f} {y1:.0f}" stroke="{WH}" stroke-width="4" stroke-dasharray="12 9" fill="none"/>'
    xa,ya=v.p(-3,44)
    body+=f'<path d="M{x1:.0f} {y1:.0f} Q{(x1+xa)/2:.0f} {y1-40:.0f} {xa:.0f} {ya:.0f}" stroke="{RD}" stroke-width="3" stroke-dasharray="4 10" fill="none" opacity=".7"/>'
    body+=dot(v,VIE,AM,8,True,'data-pulse=""')+f'<path d="M{x1-14:.0f} {y1-22:.0f} l14 -10 l14 10 l-6 0 l0 8 l-16 0 l0 -8Z" fill="{AM}"/>'
    open(OUT+'ci_airspace.svg','w').write(svg('as','Airspace closed over Western Europe (Natural Earth)',body))
    print('maps ok')
