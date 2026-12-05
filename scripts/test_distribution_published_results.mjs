import assert from 'node:assert/strict';
import fs from 'node:fs';
import {reference} from '../quant/research/distribution_integrated_reference.mjs';
const root='quant/research/';
const c=JSON.parse(fs.readFileSync(root+'distribution-integrated-catalog.json','utf8'));
let rows=0,coordinates=0;
for(const m of c){
 const csv=fs.readFileSync(root+'distribution-integrated-'+m.id+'-results.csv','utf8').trim().split('\n');
 assert.equal(csv.shift(),'experiment,case,inputs,outputs');
 assert.equal(csv.length,m.cases.length);
 for(let i=0;i<csv.length;i++){
  const [id,index,inputs,outputs]=csv[i].split(',');
  assert.equal(id,m.id);assert.equal(+index,i+1);
  const a=inputs.split(' ').map(Number),b=outputs.split(' ').map(Number),r=reference(id,a);
  assert.deepEqual(a,m.cases[i]);assert.equal(r.length,b.length);
  for(let j=0;j<b.length;j++){assert.ok(Math.abs(b[j]-r[j])<=2e-8*Math.max(1,Math.abs(r[j])));coordinates++}
  rows++;
 }
}
console.log(rows+' published result rows; '+coordinates+' JavaScript reference coordinates');
