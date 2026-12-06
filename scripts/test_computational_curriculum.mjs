import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import katex from 'katex';
const dir=path.resolve('quant/research'),D=JSON.parse(fs.readFileSync(path.join(dir,'computational-cases.json'),'utf8')),groups=[...new Set(D.map(m=>m.g))];
const E=JSON.parse(fs.readFileSync(path.join(dir,'computational-experiment-cases.json'),'utf8'));
const pages=['computational-experiment-results.html','computational-theory.html',...groups.map(g=>'computational-theory-'+g+'.html'),'computational-experiments.html',...E.map(m=>'computational-experiment-'+m.id+'.html'),'computational-research.html','computational-results.html',...groups.map(g=>'computational-'+g+'.html'),...D.map(m=>'computational-'+m.id+'.html')];
let formulas=0,links=0;
for(const page of pages){
 const s=fs.readFileSync(path.join(dir,page),'utf8');
 for(const m of s.matchAll(/<div class="equation">\$\$([\s\S]*?)\$\$<\/div>/g)){
  katex.renderToString(m[1].replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&'),{displayMode:true,throwOnError:true,strict:'error'});formulas++;
 }
 for(const m of s.matchAll(/href="([^"]+)"/g)){
  if(/^(https?:|#)/.test(m[1]))continue;const target=path.resolve(dir,m[1].split('?')[0].split('#')[0]);assert.ok(fs.existsSync(target),page+' -> '+m[1]);links++;
 }
}
assert.equal(formulas,D.length+E.length+3*groups.length);
console.log(pages.length+' pages; '+formulas+' formula groups; '+links+' local links');

for(const m of D){const file='computational-'+m.id+'-results.csv';assert.ok(fs.existsSync(path.join(dir,file)));const s=fs.readFileSync(path.join(dir,'computational-results.html'),'utf8');assert.ok(s.includes('value="'+m.id+'"')&&s.includes('href="'+file+'"'),m.id);}

const results=fs.readFileSync(path.join(dir,'computational-experiment-results.html'),'utf8');
for(const m of E){const file='computational-experiment-'+m.id+'-results.csv';assert.ok(fs.existsSync(path.join(dir,file)));assert.ok(results.includes('value="'+m.id+'"')&&results.includes('href="'+file+'"'),m.id);}
