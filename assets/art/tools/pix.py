# Pixel-art portraits (v0.5). Licensed photos (see asset_manifest) or our own vector art -> 80x100 pixel grid,
# noir grade (teal shadows, warm light), vignette, 28-colour palette, embedded as PNG in an SVG card. No text.
import sys, io, base64, json
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageChops
GW,GH,SC=80,100,5
def grade(im):
    im=im.convert('RGB')
    im=ImageEnhance.Contrast(im).enhance(1.25)
    g=ImageOps.grayscale(im)
    duo=ImageOps.colorize(g,black='#08121C',mid='#4E6A78',white='#F6E2C4')
    im=Image.blend(im,duo,.55)
    im=ImageEnhance.Color(im).enhance(.9)
    # vignette + darken the background toward the edges
    w,h=im.size; m=Image.new('L',(w,h),0)
    from PIL import ImageDraw; d=ImageDraw.Draw(m); d.ellipse((-w*.15,-h*.05,w*1.15,h*1.25),fill=255); m=m.filter(ImageFilter.GaussianBlur(w*.12))
    dark=Image.new('RGB',(w,h),'#060B12'); im=Image.composite(im,Image.blend(im,dark,.7),m)
    return im
def rim(im):
    # cyan rim light on the right edge of bright areas
    w,h=im.size; e=ImageOps.grayscale(im).filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>40 else 0)
    sh=ImageChops.offset(e,1,0); mask=ImageChops.multiply(sh,Image.linear_gradient('L').rotate(90).resize((w,h)).point(lambda v: 255 if v>150 else 0))
    cy=Image.new('RGB',(w,h),'#3FC8D6'); return Image.composite(Image.blend(im,cy,.45),im,mask)
def pixelate(src,box,out_png=None,do_grade=True):
    im=Image.open(src).convert('RGB'); W,H=im.size
    l,t,r,b=box; im=im.crop((int(l*W),int(t*H),int(r*W),int(b*H)))
    im=ImageOps.fit(im,(GW*4,GH*4),Image.LANCZOS)
    im=(grade(im) if do_grade else im).resize((GW,GH),Image.LANCZOS)
    im=ImageEnhance.Sharpness(im).enhance(1.6)
    pass
    q=im.quantize(colors=32,method=Image.MEDIANCUT,dither=Image.NONE).convert('RGB')
    big=q.resize((GW*SC,GH*SC),Image.NEAREST)
    if out_png: big.save(out_png)
    buf=io.BytesIO(); q.save(buf,'PNG',optimize=True); return base64.b64encode(buf.getvalue()).decode()
def card(b64):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 500" role="img">'
      f'<image width="400" height="500" href="data:image/png;base64,{b64}" style="image-rendering:pixelated" preserveAspectRatio="none"/>'
      '<rect width="400" height="500" fill="none" stroke="#0B0E14" stroke-width="10"/>'
      '<rect x="5" y="5" width="390" height="490" fill="none" stroke="#3FC8D6" stroke-opacity=".25" stroke-width="2"/></svg>')
if __name__=='__main__':
    cfg=json.loads(sys.argv[1])  # {id:[src,[l,t,r,b]]}
    OUT='/mnt/project-files/snowden-game/assets/art/portraits/'
    for k,v in cfg.items():
        src,box=v[0],v[1]; b=pixelate(src,box,f'/home/user/fx/px_{k}.png',v[2] if len(v)>2 else True); open(OUT+k+'.svg','w').write(card(b)); print(k,len(b))
