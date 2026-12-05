import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import katex from 'katex';
const dir=path.resolve('quant/research');
const read=name=>JSON.parse(fs.readFileSync(path.join(dir,name),'utf8'));
const methods=[...read('conditional-probability-cases.json'),...read('conditional-markets-cases.json')];
const ex=read('conditional-experiment-cases.json'),groups=[...new Set(methods.map(m=>m.g))];
const pages=['conditional-research.html','conditional-theory.html','conditional-experiments.html','conditional-results.html',
 ...groups.flatMap(g=>['conditional-'+g+'.html','conditional-theory-'+g+'.html']),
 ...methods.map(m=>'conditional-'+m.id+'.html'),...ex.map(m=>'conditional-experiment-'+m.id+'.html')];
assert.equal(pages.length,92);
assert.equal(new Set(pages).size,pages.length);
let formula=0,links=0,units=0;
const unescape=s=>s.replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&').replaceAll('&quot;','"');
for(const file of pages){
 const text=fs.readFileSync(path.join(dir,file),'utf8');
 for(const m of text.matchAll(/<div class="equation">\$\$([\s\S]*?)\$\$<\/div>/g)){
  katex.renderToString(unescape(m[1]),{displayMode:true,throwOnError:true,strict:'error'});formula++;
 }
 if(file.startsWith('conditional-theory-'))units+=[...text.matchAll(/<section id="unit-[1-6]">/g)].length;
 for(const m of text.matchAll(/href="([^"]+)"/g)){
  if(/^(https?:|#)/.test(m[1]))continue;
  const [href,fragment]=m[1].split('#'),target=path.resolve(dir,href.split('?')[0]);
  assert.ok(fs.existsSync(target),file+' -> '+href);
  if(fragment)assert.ok(fs.readFileSync(target,'utf8').includes('id="'+fragment+'"'),file+' -> '+m[1]);
  links++;
 }
}
assert.equal(formula,216);assert.equal(units,48);
for(const g of groups){assert.equal(methods.filter(m=>m.g===g).length,6);assert.equal(ex.filter(m=>m.g===g).length,3)}
for(const f of ['quant/research/index.html','quant/sidebar-v2.js','quant/cpp/index.html','quant/math/index.html','quant/ml/index.html','quant/assets/index.html','quant/audit/index.html','quant/feeds/index.html'])assert.ok(fs.readFileSync(f,'utf8').includes('conditional-'));
console.log(pages.length+' pages; '+formula+' strict KaTeX groups; '+units+' theory units; '+links+' local links');

for(const m of [...methods,...ex]){const stem='conditional-'+(ex.includes(m)?'experiment-':'')+m.id;assert.ok(fs.existsSync(path.join(dir,stem+'-results.csv')));assert.ok(fs.readFileSync(path.join(dir,'conditional-results.html'),'utf8').includes(stem+'-results.csv'))}
