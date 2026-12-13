import {readFile, writeFile} from 'node:fs/promises';
import { resolve } from 'node:path';
import {build} from 'esbuild';
const [source,model,out]=process.argv.slice(2).map(p=>resolve(p));
const js=await build({entryPoints:[source+'/game-r2.js'],bundle:true,format:'iife',target:'es2022',write:false,minify:true,legalComments:'inline'});
const [body,glb]=await Promise.all([readFile(source+'/game-template-r2.html','utf8'),readFile(model)]);
await writeFile(out,body.replace('__GLB_BASE64__',()=>glb.toString('base64')).replace('__GAME_BUNDLE__',()=>js.outputFiles[0].text.replaceAll('</script','<\\/script')));
console.log('Bundled game scripts and',glb.length,'bytes of scene geometry.');
