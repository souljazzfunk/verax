import {build} from 'esbuild';
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {routes} from './routes.mjs';
import {fileURLToPath} from 'node:url';
const root = new URL('../../', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const bundle = await build({loader:{'.svg':'text'},stdin:{contents:"import {Sound} from './assets/sounds/sound-engine.js'; window.__SOUND__=Sound; import './src/js/main.js';", resolveDir:fileURLToPath(root)},bundle:true,format:'esm',minify:true,write:false,plugins:[{name:'local-preview',setup(b){
  b.onLoad({filter:/\/src\/js\/main\.js$/}, a=>({contents:readFileSync(a.path,'utf8')+'\n'+read('tools/preview/entry.txt'),loader:'js'}));
}}]});
const html = read('dist/index.html').replace(/<script type="module">[\s\S]*?<\/script>/, () => '<script>window.__PREVIEW_POINTS__='+JSON.stringify(routes).replaceAll('<','\\u003c')+'</script><script type="module">'+bundle.outputFiles[0].text.replaceAll('snow-escape:', 'verax-local-preview:').replace(/<\/script/gi,'<\\/script')+'</script>')
.replace('</head>','<style>#preview-picker{position:fixed;bottom:0;left:0;right:0;z-index:10000;display:flex;gap:6px;padding:4px;background:#182027;color:white}#preview-picker select{min-width:0;flex:1}#preview-picker input{width:min(25vw,220px)}body{padding-bottom:38px}</style></head>');
mkdirSync(new URL('local-preview/',root),{recursive:true});
writeFileSync(new URL('local-preview/index.html',root),html);
console.log('Local preview: '+routes.length+' entry points');
