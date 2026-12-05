import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import katex from 'katex';
const dir=path.resolve('quant/research');
const items=JSON.parse(fs.readFileSync(path.join(dir,'distribution-funding-cases.json'),'utf8'));
const ex=JSON.parse(fs.readFileSync(path.join(dir,'distribution-integrated-catalog.json'),'utf8'));
const groups=[...new Set(items.map(x=>x.group))];
const pages=['distribution-funding.html','distribution-integrated.html',...items.map(m=>'distribution-'+m.id+'.html'),...ex.map(m=>'distribution-integrated-'+m.id+'.html'),'distribution-theory.html',...groups.flatMap(g=>['distribution-funding-'+g+'.html','distribution-project-'+g+'.html','distribution-theory-'+g+'.html'])];
let formulas=0,links=0;
const unescape=x=>x.replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&').replaceAll('&quot;','"');
for(const file of pages){
 const html=fs.readFileSync(path.join(dir,file),'utf8');
 for(const m of html.matchAll(/<div class="equation">\$\$([\s\S]*?)\$\$<\/div>/g)){
  katex.renderToString(unescape(m[1]),{displayMode:true,throwOnError:true,strict:'error'});formulas++;
 }
 for(const m of html.matchAll(/href="([^"]+)"/g)){
  const href=m[1];if(/^(https?:|#)/.test(href))continue;
  assert.ok(fs.existsSync(path.resolve(dir,href.split('#')[0])),file+': '+href);links++;
 }
}
assert.equal(formulas,120);
assert.equal(pages.length,69);
for(const g of groups){
 assert.equal(items.filter(m=>m.group===g).length,6);
 assert.equal(ex.filter(m=>m.group===g).length,2);
}
for(const f of ['quant/research/index.html','quant/sidebar-v2.js','quant/cpp/index.html','quant/math/index.html','quant/assets/index.html','quant/ml/index.html','quant/audit/index.html','quant/feeds/index.html'])assert.ok(fs.readFileSync(f,'utf8').includes('distribution-'));
console.log(pages.length+' pages; '+formulas+' strict formula groups; '+links+' local links');
