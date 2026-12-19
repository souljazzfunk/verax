import random
R=random.Random(2013)
def S(inner,w=1600,h=900): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice">{inner}</svg>'
def lg(id,stops,x2=0,y2=1): return f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+'</linearGradient>'
def rg(id,stops,cx=.5,cy=.5,r=.5): return f'<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+'</radialGradient>'
def BLUR(id,s): return f'<filter id="{id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{s}"/></filter>'
def glow(p,x,y,r,c,a=.8,attr=''):
    gid=f'{p}g{R.randint(0,10**9)}'
    return f'<defs>{rg(gid,[(0,c,a),(.45,c,a*.35),(1,c,0)])}</defs><circle cx="{x}" cy="{y}" r="{r}" fill="url(#{gid})" {attr}/>'
def person(x,y,s=1,c='#0B0E14',hair=None,extra=''):
    """silhouette: (x,y)=feet centre. s=scale (1 = 420px tall)."""
    h=420*s; hw=70*s
    o=f'<g fill="{c}">'
    o+=f'<path d="M{x-hw} {y} L{x-hw*0.95} {y-h*0.62} Q{x} {y-h*0.74} {x+hw*0.95} {y-h*0.62} L{x+hw} {y}Z"/>'
    o+=f'<rect x="{x-12*s}" y="{y-h*0.8}" width="{24*s}" height="{h*0.12}"/>'
    o+=f'<ellipse cx="{x}" cy="{y-h*0.86}" rx="{34*s}" ry="{42*s}"/>'
    if hair=='long': o+=f'<path d="M{x-40*s} {y-h*0.7} L{x-38*s} {y-h*0.9} Q{x} {y-h*1.02} {x+38*s} {y-h*0.9} L{x+40*s} {y-h*0.7}Z"/>'
    if hair=='bun': o+=f'<circle cx="{x}" cy="{y-h*0.97}" r="{16*s}"/>'
    if hair=='cap': o+=f'<path d="M{x-36*s} {y-h*0.88} Q{x} {y-h*1.02} {x+36*s} {y-h*0.88} L{x+62*s} {y-h*0.86} L{x-36*s} {y-h*0.86}Z"/>'
    return o+extra+'</g>'
def seated(x,y,s=1,c='#0B0E14',hair=None):
    """seated silhouette, (x,y)=seat level centre"""
    o=f'<g fill="{c}"><path d="M{x-62*s} {y} L{x-58*s} {y-150*s} Q{x} {y-176*s} {x+58*s} {y-150*s} L{x+62*s} {y}Z"/>'
    o+=f'<rect x="{x-11*s}" y="{y-196*s}" width="{22*s}" height="{40*s}"/><ellipse cx="{x}" cy="{y-222*s}" rx="{32*s}" ry="{40*s}"/>'
    if hair=='long': o+=f'<path d="M{x-38*s} {y-150*s} L{x-36*s} {y-236*s} Q{x} {y-276*s} {x+36*s} {y-236*s} L{x+38*s} {y-150*s}Z"/>'
    if hair=='bun': o+=f'<circle cx="{x}" cy="{y-268*s}" r="{14*s}"/>'
    return o+'</g>'
def screen(x,y,w,h,col='#2FA7B6',lines=6,frame='#0C0E14',attr=''):
    o=f'<g {attr}><rect x="{x-8}" y="{y-8}" width="{w+16}" height="{h+16}" rx="6" fill="{frame}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>'
    for k in range(lines):
        o+=f'<rect x="{x+w*0.07:.0f}" y="{y+h*0.12+k*h*0.13:.0f}" width="{w*R.uniform(.25,.7):.0f}" height="{max(3,h*0.04):.0f}" fill="#E8FCFF" opacity=".8"/>'
    return o+'</g>'
def tv_news(x,y,w,h,attr='',banner='#E0393E'):
    """generic broadcast: anchor silhouette + lower-third bar (no text)"""
    cid=f'tvc{x}_{y}_{w}'
    o=f'<g {attr}><defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><rect x="{x-10}" y="{y-10}" width="{w+20}" height="{h+20}" rx="8" fill="#0A0A0E"/><g clip-path="url(#{cid})">'
    o+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#2A4D7A"/><rect x="{x}" y="{y}" width="{w}" height="{h*0.55}" fill="#3B6AA0"/>'
    o+=f'<rect x="{x+w*0.6:.0f}" y="{y+h*0.12:.0f}" width="{w*0.3:.0f}" height="{h*0.4:.0f}" fill="#1E3350"/><rect x="{x+w*0.62:.0f}" y="{y+h*0.15:.0f}" width="{w*0.26:.0f}" height="{h*0.3:.0f}" fill="#7FA8D0"/>'
    o+=seated(x+w*0.32,y+h*0.95,h/420,'#152238')
    o+=f'<rect x="{x}" y="{y+h*0.72:.0f}" width="{w}" height="{h*0.14:.0f}" fill="{banner}"/><rect x="{x+w*0.04:.0f}" y="{y+h*0.76:.0f}" width="{w*0.5:.0f}" height="{h*0.05:.0f}" fill="#F7F7F2"/>'
    o+=f'<rect x="{x}" y="{y+h*0.86:.0f}" width="{w}" height="{h*0.14:.0f}" fill="#0E1526"/><rect x="{x+w*0.04:.0f}" y="{y+h*0.9:.0f}" width="{w*0.7:.0f}" height="{h*0.04:.0f}" fill="#8A97A8"/>'
    return o+'</g></g>'
def fluor(x,y,w,attr='data-flicker=""'):
    return f'<g {attr}><rect x="{x}" y="{y}" width="{w}" height="10" rx="5" fill="#F4FFF0"/><rect x="{x-20}" y="{y-14}" width="{w+40}" height="38" rx="19" fill="#F4FFF0" opacity=".18"/></g>'
def isocube(cx,cy,L,seed=7,stroke='#0B0E14'):
    """isometric scrambled 3x3 cube: three visible faces, standard six colours, never solved."""
    import random; Rr=random.Random(seed)
    cols=['#F7F7F2','#F5D531','#E0393E','#F28C28','#2B66C4','#3FA35A']
    ex=(0.866*L,0.5*L); ey=(-0.866*L,0.5*L); ez=(0,-L)
    V=lambda i,j,k:(cx+i*ex[0]+j*ey[0]+k*ez[0]-1.5*(ex[0]+ey[0]+ez[0]), cy+i*ex[1]+j*ey[1]+k*ez[1]-1.5*(ex[1]+ey[1]+ez[1]))
    o=f'<g stroke-linejoin="round">'
    hull=[V(3,0,3),V(3,0,0),V(3,3,0),V(0,3,0),V(0,3,3),V(0,0,3)]
    o+='<path d="M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in hull)+f'Z" fill="{stroke}" stroke="{stroke}" stroke-width="{L*.25:.1f}"/>'
    shade={'top':1.0,'x':.82,'y':.66}
    def sh(c,f):
        r,g,b=int(c[1:3],16),int(c[3:5],16),int(c[5:7],16); return '#%02X%02X%02X'%(int(r*f),int(g*f),int(b*f))
    def quad(pts,c,f):
        # inset sticker
        mx=sum(p[0] for p in pts)/4; my=sum(p[1] for p in pts)/4
        q=[(mx+(x-mx)*.84,my+(y-my)*.84) for x,y in pts]
        return '<path d="M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in q)+f'Z" fill="{sh(c,f)}"/>'
    faces=[]
    for a in range(3):
        for b in range(3):
            faces.append(('top',[V(a,b,3),V(a+1,b,3),V(a+1,b+1,3),V(a,b+1,3)]))
            faces.append(('x',[V(3,a,b),V(3,a+1,b),V(3,a+1,b+1),V(3,a,b+1)]))
            faces.append(('y',[V(a,3,b),V(a+1,3,b),V(a+1,3,b+1),V(a,3,b+1)]))
    for f,pts in faces: o+=quad(pts,Rr.choice(cols),shade[f])
    return o+'</g>'
