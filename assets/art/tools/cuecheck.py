import json,os
os.chdir('/mnt/project-files/snowden-game')
d=json.load(open('narrative/build/scenario.json')); cu=json.load(open('assets/art/cues.json'))
A='assets/art/'
ST=lambda a: set(json.load(open(A+'scenes/'+a+'/scene.json')).get('states',[]))
keys={f"{k}/{c['verb']}:{t['id']}" for k,s in d['scenes'].items() for c in s['commands'] for t in c.get('targets',[])}
miss=[k for k in d['scenes'] if k not in cu['scenes']]; stale=[k for k in cu['scenes'] if k not in d['scenes']]
cstale=[k for k in cu['commands'] if k not in keys]+[k for k in cu['choices'] if k.split('#')[0] not in keys]
badart=[(k,v['art']) for k,v in cu['scenes'].items() if not os.path.exists(A+'scenes/'+v['art']+'/scene.json')]
badci=[(k,v.get('cutin')) for k,v in {**cu['commands'],**cu['choices']}.items() if v.get('cutin') and not os.path.exists(A+'cutins/'+v['cutin']+'.svg')]
badca=[(k,v['art']) for k,v in cu['commands'].items() if v.get('art') and not os.path.exists(A+'scenes/'+v['art']+'/scene.json')]
sts={}
for k,v in cu['scenes'].items():
    for x in v['states']+[s for w in v.get('when',[]) for s in w['states']]:
        if x not in ST(v['art']): sts.setdefault(k,[]).append(x)
for k,v in {**cu['commands'],**cu['choices']}.items():
    sc=k.split('/')[0]; art=v.get('art') or cu['scenes'][sc]['art']
    for x in v.get('add',[])+v.get('remove',[]):
        if x not in ST(art): sts.setdefault(k,[]).append(x)
fallback=[k for k,s in d['scenes'].items() if not (cu['scenes'].get(k) or {}).get('art') and not s.get('art')]
print('missing',miss,'stale',stale,'cmdstale',cstale,'badart',badart,badci,badca,'badstates',sts,'fallback',fallback)
print(len(cu['scenes']),'scenes',len(cu['commands']),'commands',len(cu['choices']),'choices')
