# Prologue / p02: self-made heatmap in the game's chart style (Natural Earth). Not a copy of any leaked slide; no text, no seal.
import sys; sys.path.insert(0,'/home/user/fx')
from maps2 import *
v=View(-170,180,-56,78)
ramp=['#2E5A4A','#4E7A3A','#9A8A2E','#C86A2A','#E0393E']
lvl={'Iran':4,'Pakistan':4,'Jordan':3,'Egypt':3,'India':3,'Iraq':2,'Afghanistan':2,'Saudi Arabia':2,'Germany':2,'United States of America':2,'China':2,'Brazil':1,'Russia':1,'France':1,'United Kingdom':1,
     'Kenya':1,'Turkey':1,'Syria':1,'Libya':1,'Algeria':1,'Mexico':1,'Colombia':1,'Indonesia':1,'Philippines':1,'Japan':0,'Canada':0,'Australia':0,'Argentina':0,'South Africa':0,'Nigeria':1,'Spain':0,'Italy':0,'Poland':0,'Ukraine':0,'Kazakhstan':0,'Mongolia':0,'Peru':0,'Chile':0}
hi={k:ramp[n] for k,n in lvl.items()}
body=chart('hm',v,'50m',hi,base='#1E2E3A')+grat(v,30,(-60,80),(-180,180))
body+='<g transform="translate(60 470)">'+''.join(f'<rect x="{i*44}" y="0" width="40" height="12" rx="3" fill="{c}"/>' for i,c in enumerate(ramp))+'</g>'
body+='<rect x="40" y="30" width="880" height="480" rx="16" fill="none" stroke="#3FC8D6" stroke-opacity=".35" stroke-width="2"/>'
body+='<g data-pulse="">'+''.join(pin(v,ll,'#FFD9A0',3) for ll in ((53.7,32.4),(69.3,30.4),(36.2,31.0)))+'</g>'
open(OUT+'ci_heatmap.svg','w').write(svg('Collection heatmap (self-made, Natural Earth)',body))
print('ok')
