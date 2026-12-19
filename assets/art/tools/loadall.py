# writes allscenes.js: every scene in assets/art/scenes with svg inlined
import json,glob,os
OUT='/mnt/project-files/snowden-game/assets/art/scenes/'
allsc={}
for p in sorted(glob.glob(OUT+'*/scene.json')):
    m=json.load(open(p)); d=os.path.dirname(p)
    m['layers']=[dict(l,svg=open(d+'/'+l['file']).read()) for l in m['layers']]; allsc[m['id']]=m
cut={}
for p in sorted(glob.glob('/mnt/project-files/snowden-game/assets/art/cutins/*.svg')):
    cut[os.path.basename(p)[:-4]]={'id':os.path.basename(p)[:-4],'svg':open(p).read()}
open('/home/user/fx/allscenes.js','w').write('window.ALL='+json.dumps(allsc,ensure_ascii=False)+';window.CUT='+json.dumps(cut,ensure_ascii=False)+';')
print(len(allsc),'scenes',len(cut),'cutins')
