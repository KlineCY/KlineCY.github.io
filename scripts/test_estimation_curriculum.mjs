import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import katex from 'katex';
const dir=path.resolve('quant/research'),D=JSON.parse(fs.readFileSync(path.join(dir,'estimation-cases.json'),'utf8')),groups=[...new Set(D.map(m=>m.g))];
const E=JSON.parse(fs.readFileSync(path.join(dir,'estimation-experiment-cases.json'),'utf8'));
const pages=['estimation-experiment-results.html','estimation-theory.html',...groups.map(g=>'estimation-theory-'+g+'.html'),'estimation-experiments.html',...E.map(m=>'estimation-experiment-'+m.id+'.html'),'estimation-results.html','estimation-research.html',...groups.map(g=>'estimation-'+g+'.html'),...D.map(m=>'estimation-'+m.id+'.html')];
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
assert.equal(formulas,D.length+E.length+4*groups.length);
console.log(pages.length+' pages; '+formulas+' formula groups; '+links+' local links');

const rs=fs.readFileSync(path.join(dir,'estimation-results.html'),'utf8');for(const m of D){const p='estimation-'+m.id+'-results.csv';assert.ok(fs.existsSync(path.join(dir,p)));assert.ok(rs.includes('value="'+m.id+'"')&&rs.includes('href="'+p+'"'),m.id);}

const es=fs.readFileSync(path.join(dir,'estimation-experiment-results.html'),'utf8');for(const m of E){const p='estimation-experiment-'+m.id+'-results.csv';assert.ok(fs.existsSync(path.join(dir,p)));assert.ok(es.includes('value="'+m.id+'"')&&es.includes('href="'+p+'"'),m.id);}
