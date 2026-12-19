import sys
d='/home/user/fx/'; t=open(d+'demo.tpl.html').read()
t=t.replace('/*CSS*/',open(d+'scene-fx.css').read()).replace('/*JS*/',open(d+'scene-fx.js').read()).replace('/*SCENES*/',open(d+'scenes.js').read())
open(sys.argv[1],'w').write(t)
