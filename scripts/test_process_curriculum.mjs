import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import katex from 'katex';
const dir=path.resolve('quant/research');
const D=JSON.parse(fs.readFileSync(path.join(dir,'process-research-cases.json'),'utf8'));
const groups=[...new Set(D.map(x=>x.g))];
assert.equal(D.length,51);assert.equal(groups.length,8);
const E=JSON.parse(fs.readFileSync(path.join(dir,'process-experiment-cases.json'),'utf8'));assert.equal(E.length,24);
const pages=['process-experiment-results.html','process-theory.html',...groups.map(g=>'process-theory-'+g+'.html'),'process-experiments.html',...E.map(e=>'process-experiment-'+e.id+'.html'),'process-research.html','process-results.html',...groups.map(g=>'process-'+g+'.html'),...D.map(m=>'process-'+m.id+'.html')];
let formulas=0,links=0;
for(const file of pages){
 const s=fs.readFileSync(path.join(dir,file),'utf8');
 for(const m of s.matchAll(/<div class="equation">\$\$([\s\S]*?)\$\$<\/div>/g)){
  katex.renderToString(m[1].replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&'),{displayMode:true,throwOnError:true,strict:'error'});formulas++;
 }
 for(const m of s.matchAll(/href="([^"]+)"/g)){
  if(/^(https?:|#)/.test(m[1]))continue;
  const [link,fragment]=m[1].split('#'),target=path.resolve(dir,link.split('?')[0]);assert.ok(fs.existsSync(target),file+' -> '+link);
  if(fragment)assert.ok(fs.readFileSync(target,'utf8').includes('id="'+fragment+'"'),file+' -> '+m[1]);links++;
 }
}
assert.equal(formulas,150);
for(const f of ['quant/research/index.html','quant/sidebar-v2.js','quant/cpp/index.html','quant/math/index.html','quant/ml/index.html','quant/assets/index.html','quant/audit/index.html','quant/feeds/index.html'])assert.ok(fs.readFileSync(f,'utf8').includes('process-'));
console.log(pages.length+' pages; '+formulas+' strict formula groups; '+links+' local links');

for(const m of D){assert.ok(fs.existsSync(path.join(dir,'process-'+m.id+'-results.csv')));assert.ok(fs.readFileSync(path.join(dir,'process-results.html'),'utf8').includes('process-'+m.id+'-results.csv'))}

for(const m of E){assert.ok(fs.existsSync(path.join(dir,'process-experiment-'+m.id+'-results.csv')));assert.ok(fs.readFileSync(path.join(dir,'process-experiment-results.html'),'utf8').includes('process-experiment-'+m.id+'-results.csv'))}
