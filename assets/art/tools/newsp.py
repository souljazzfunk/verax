# Distinct newspaper / article cut-ins with halftone photos and fine type texture (no readable text).
import random, math, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0,'/home/user/fx'); from lib import rg, glow, seated, person
OUT='/mnt/project-files/snowden-game/assets/art/cutins/'
R=random.Random(612)
def words(x,y,w,h,lh=7.5,th=3.2,c='#2A2A2A',op=.85,para=6,vertical=False):
    o=[]; yy=y; n=0
    while yy+th<=y+h:
        xx=x; last=(n%para==para-1)
        lim=x+(w*R.uniform(.3,.7) if last else w)
        while xx<lim:
            ww=R.choice((6,8,10,12,14,16,20,24,30))
            if xx+ww>lim: ww=lim-xx
            if ww>2: o.append(f'<rect x="{xx:.1f}" y="{yy:.1f}" width="{ww:.1f}" height="{th}" fill="{c}"/>')
            xx+=ww+3
        yy+=lh*(1.6 if last else 1); n+=1
    return f'<g opacity="{op}">'+''.join(o)+'</g>'
def vwords(x,y,w,h,cw=7,c='#2A2A2A',op=.85):
    """vertical CJK-style columns of small square glyph blocks"""
    o=[]; xx=x+w-cw
    while xx>=x:
        yy=y; L=R.uniform(.6,1)*h
        while yy<y+L: o.append(f'<rect x="{xx:.1f}" y="{yy:.1f}" width="{cw-2}" height="{cw-2}" fill="{c}"/>'); yy+=cw
        xx-=cw+3
    return f'<g opacity="{op}">'+''.join(o)+'</g>'
def head(x,y,w,hgt,c='#111',n=2):
    o=[]
    for k in range(n):
        xx=x; lim=x+w*(1 if k<n-1 else R.uniform(.5,.8))
        while xx<lim:
            ww=R.choice((40,55,70,90,110))*hgt/30
            if xx+ww>lim: ww=lim-xx
            if ww>8: o.append(f'<rect x="{xx:.1f}" y="{y+k*hgt*1.25:.1f}" width="{ww:.1f}" height="{hgt}" rx="2" fill="{c}"/>')
            xx+=ww+hgt*.35
    return ''.join(o)
def halftone(x,y,w,h,img,cell=5,ink='#1A1A1A',paper=None,angle=0):
    """img: PIL L image (dark=ink). dots on a grid, radius ~ darkness"""
    im=img.resize((int(w/cell),int(h/cell))); px=im.load(); o=[]
    if paper: o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{paper}"/>')
    for j in range(im.size[1]):
        for i in range(im.size[0]):
            d=1-px[i,j]/255
            if d>.06:
                r=cell*.62*math.sqrt(d); o.append(f'<circle cx="{x+(i+.5+(j%2)*.5)*cell:.1f}" cy="{y+(j+.5)*cell:.1f}" r="{r:.2f}"/>')
    return f'<g fill="{ink}">'+''.join(o)+'</g>'
def photo(kind,W=300,H=220):
    im=Image.new('L',(W,H),200); d=ImageDraw.Draw(im)
    if kind=='hotel_man':  # faceless figure by a window, glasses glint
        d.rectangle((0,0,W,H),fill=150); d.rectangle((int(W*.5),int(H*.08),int(W*.95),int(H*.75)),fill=225)
        for k in range(8): d.line((int(W*.5),int(H*(.12+k*.08)),int(W*.95),int(H*(.12+k*.08))),fill=200,width=2)
        d.ellipse((int(W*.18),int(H*.18),int(W*.46),int(H*.58)),fill=95); d.ellipse((int(W*.30),int(H*.18),int(W*.46),int(H*.58)),fill=135)
        d.polygon([(int(W*.05),H),(int(W*.12),int(H*.62)),(int(W*.32),int(H*.55)),(int(W*.52),int(H*.62)),(int(W*.6),H)],fill=55)
        d.chord((int(W*.17),int(H*.12),int(W*.47),int(H*.42)),180,360,fill=45)
    elif kind=='old_man':  # interview still, dark background, lit side
        d.rectangle((0,0,W,H),fill=30); d.ellipse((int(W*.38),int(H*.15),int(W*.62),int(H*.55)),fill=170); d.ellipse((int(W*.38),int(H*.15),int(W*.5),int(H*.55)),fill=90)
        d.polygon([(int(W*.2),H),(int(W*.28),int(H*.62)),(int(W*.5),int(H*.56)),(int(W*.72),int(H*.62)),(int(W*.8),H)],fill=110)
        d.rectangle((int(W*.4),int(H*.12),int(W*.6),int(H*.2)),fill=210)
    elif kind=='skyline':
        d.rectangle((0,0,W,H),fill=215)
        for i in range(18):
            x=i*W/18; hh=R.uniform(.25,.8)*H; d.rectangle((x,H-hh,x+W/18-3,H),fill=R.randint(60,130))
        d.rectangle((0,int(H*.85),W,H),fill=90)
    elif kind=='stack':
        d.rectangle((0,0,W,H),fill=205)
        for k in range(14): y=int(H*.25+k*H*.05); d.rectangle((int(W*.12+R.randint(-6,6)),y,int(W*.88+R.randint(-6,6)),y+int(H*.035)),fill=R.randint(110,170))
        d.rectangle((int(W*.12),int(H*.2),int(W*.88),int(H*.26)),fill=60)
    elif kind=='newsroom':
        d.rectangle((0,0,W,H),fill=190)
        for i in range(5): d.rectangle((int(i*W/5+8),int(H*.55),int((i+1)*W/5-8),int(H*.7)),fill=90); d.rectangle((int(i*W/5+20),int(H*.35),int(i*W/5+60),int(H*.55)),fill=60)
        for i in range(3): d.ellipse((int(i*W/3+30),int(H*.2),int(i*W/3+60),int(H*.35)),fill=70); d.rectangle((int(i*W/3+24),int(H*.35),int(i*W/3+66),int(H*.6)),fill=70)
    return im.filter(ImageFilter.GaussianBlur(2))
def svg(id,title,bg,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" preserveAspectRatio="xMidYMid slice"><title>{title}</title><defs>{rg("b"+id,[(0,bg[0],1),(1,bg[1],1)],.45,.4,.8)}{rg("sh"+id,[(0,"#000",0),(1,"#000",.35)],.5,.5,.75)}</defs><rect width="960" height="540" fill="url(#b{id})"/>{body}</svg>'
PAPER='#EFEBDF'
# 1. Front page held up (HK broadsheet, mixed vertical columns) — c3_02 look:paper
b=f'<g transform="rotate(-4 480 280)"><rect x="170" y="10" width="620" height="560" fill="{PAPER}"/><rect x="170" y="10" width="620" height="560" fill="url(#shfp)"/>'
b+='<rect x="200" y="34" width="560" height="44" fill="#B8262C"/><rect x="214" y="46" width="160" height="20" fill="#F7F2E6"/><rect x="590" y="46" width="150" height="20" fill="#F7F2E6"/>'
b+='<rect x="200" y="86" width="560" height="2" fill="#333"/>'+head(200,98,560,30,'#141414',2)
b+=halftone(200,180,330,250,photo('hotel_man',330,250),5,'#1C1C1C','#DAD5C8')+'<rect x="200" y="436" width="330" height="5" fill="#777"/>'
b+=vwords(546,180,214,250,9,'#262626')+words(200,452,560,110,7,3.2)
b+='</g><path d="M120 540 Q150 380 230 360 L260 420 Q210 450 200 540Z" fill="#B88A68"/><path d="M840 540 Q810 380 730 360 L700 420 Q750 450 760 540Z" fill="#B88A68"/>'
open(OUT+'ci_paper_frontpage.svg','w').write(svg('fp','Hong Kong front page with your photo',('#3A2E26','#0C0806'),b))
# 2. Interview page (inside page, Q&A, pull quote) — c3_03 look:paper
b=f'<g transform="rotate(2 480 270)"><rect x="140" y="-10" width="680" height="560" fill="{PAPER}"/><rect x="140" y="-10" width="680" height="560" fill="url(#shiv)"/>'
b+='<rect x="170" y="20" width="620" height="3" fill="#1F3A78"/><rect x="170" y="30" width="120" height="12" fill="#1F3A78"/>'+head(170,56,620,26,'#151515',2)
b+=halftone(170,130,260,170,photo('skyline',260,170),5,'#1A1A1A','#D8D4C8')
b+='<path d="M170 320 q0 -26 22 -30 l3 8 q-12 4 -12 16 h12 v22 h-25z M208 320 q0 -26 22 -30 l3 8 q-12 4 -12 16 h12 v22 h-25z" fill="#B8262C"/>'+head(240,300,190,18,'#B8262C',3)
for col in range(3):
    x=450+col*115 if col<2 else 450+2*115
for col,(x,w) in enumerate(((450,160),(622,168))):
    yy=130
    for k in range(7):
        b+=f'<rect x="{x}" y="{yy}" width="16" height="9" fill="{"#1F3A78" if k%2==0 else "#B8262C"}"/>'+words(x+22,yy,w-22,32,7,3,'#2A2A2A',.85,9); yy+=52
b+=words(170,390,260,150,7,3)+'</g>'
open(OUT+'ci_paper_interview.svg','w').write(svg('iv','Interview page in the morning paper',('#2E3440','#0A0C10'),b))
# 3. Newsstand at the corner — c3_02 move:outside
b='<rect width="960" height="540" fill="#1A1E26"/><rect y="0" width="960" height="70" fill="#2E8C4A"/><rect y="62" width="960" height="10" fill="#1A5A2E"/>'
b+=glow('ns',480,120,420,'#FFE7B0',.35)+'<rect x="60" y="90" width="840" height="300" fill="#3A3028"/>'
for r_ in range(2):
    for i in range(6):
        x=80+i*138; y=104+r_*140
        b+=f'<rect x="{x}" y="{y}" width="124" height="128" fill="{PAPER}"/>'
        if r_==0 or i%2==0:
            b+=f'<rect x="{x+6}" y="{y+6}" width="112" height="14" fill="{R.choice(["#B8262C","#1F3A78","#141414"])}"/>'+halftone(x+8,y+26,70,62,photo('hotel_man',70,62),3.2,'#1C1C1C','#DAD5C8')+words(x+82,y+26,36,62,5,2.2,'#333',.8,20)+words(x+8,y+94,108,30,5,2.2,'#333',.8,20)
        else:
            b+=f'<rect x="{x}" y="{y}" width="124" height="128" fill="{R.choice(["#D9468F","#F2A541","#3FC8D6"])}"/><rect x="{x+10}" y="{y+10}" width="80" height="16" fill="#F7F7F2"/><ellipse cx="{x+62}" cy="{y+80}" rx="30" ry="36" fill="#F7F7F2" opacity=".5"/>'
b+='<rect x="40" y="390" width="880" height="30" fill="#5A4636"/><rect x="40" y="420" width="880" height="120" fill="#2A2420"/>'
b+='<rect x="120" y="436" width="300" height="80" fill="#E8E4D8"/>'+''.join(f'<rect x="{126+k*6}" y="{430+k*4}" width="290" height="6" fill="#D8D2C4"/>' for k in range(4))
b+=person(800,540,.55,'#0E0C10','cap')
open(OUT+'ci_newsstand.svg','w').write(svg('ns','Newsstand at the corner',('#20242C','#06070A'),b))
# 4. Poitras op-doc on a laptop (web article + video still) — c1_01 look:newspaper
b=glow('pd',480,260,460,'#E8F0F4',.25)+'<rect x="120" y="30" width="720" height="440" rx="14" fill="#0C0E14"/><rect x="134" y="44" width="692" height="412" fill="#FAFAF6"/>'
b+='<rect x="134" y="44" width="692" height="26" fill="#E2E2DC"/>'+''.join(f'<circle cx="{150+k*16}" cy="57" r="5" fill="{c}"/>' for k,c in enumerate(("#E0393E","#F2A541","#5FA36A")))+'<rect x="220" y="51" width="400" height="12" rx="6" fill="#F7F7F2"/>'
b+='<rect x="160" y="84" width="640" height="2" fill="#111"/><rect x="420" y="92" width="120" height="14" fill="#111"/><rect x="160" y="114" width="640" height="1" fill="#999"/>'
b+=head(160,126,640,20,'#111',2)+halftone(160,184,400,240,photo('old_man',400,240),5,'#0E0E0E','#2A2A2A')
b+='<circle cx="360" cy="304" r="34" fill="#F7F7F2" opacity=".85"/><path d="M350 288 L376 304 L350 320Z" fill="#111"/><rect x="160" y="416" width="400" height="8" fill="#444"/><rect x="160" y="416" width="130" height="8" fill="#B8262C"/>'
b+=words(580,184,220,230,7,3,'#333',.85)+'<path d="M40 540 L120 470 L840 470 L920 540Z" fill="#22262E"/>'
open(OUT+'ci_paper_poitras.svg','w').write(svg('pd','Online documentary op-ed with a video still',('#141820','#04060A'),b))
# 5. Press-ethics article, printed and highlighted — c1_06 look:ethics
b=f'<rect x="0" y="380" width="960" height="160" fill="#6A4A34"/><g transform="rotate(-7 470 260)"><rect x="200" y="20" width="520" height="500" fill="#F7F5EE"/><rect x="200" y="20" width="520" height="500" fill="url(#shet)"/>'
b+='<rect x="230" y="50" width="90" height="10" fill="#1F3A78"/>'+head(230,72,460,22,'#151515',2)+'<rect x="230" y="128" width="460" height="1.5" fill="#888"/>'
b+=halftone(230,140,200,130,photo('stack',200,130),4,'#222','#DDD8CC')
b+='<rect x="230" y="290" width="34" height="34" fill="#151515"/>'+words(270,290,160,34,7,3)+words(230,330,200,180,7,3)+words(450,140,240,370,7,3)
b+='<rect x="448" y="246" width="244" height="30" fill="#F2D23A" opacity=".55"/><rect x="448" y="276" width="160" height="15" fill="#F2D23A" opacity=".55"/></g>'
b+='<g transform="rotate(28 770 420)"><rect x="700" y="410" width="190" height="16" rx="8" fill="#1F2A44"/><path d="M890 410 l26 8 l-26 8z" fill="#D8C38A"/><rect x="700" y="410" width="30" height="16" rx="6" fill="#C9A227"/></g>'
open(OUT+'ci_paper_ethics.svg','w').write(svg('et','Printed article on press ethics, highlighted',('#4A3828','#120C08'),b))
print('ok')
