const select=document.getElementById('result-choice');
const tableRoot=document.getElementById('result-table');
const allowed=new Set([...select.options].map(o=>o.value));
const initial=new URLSearchParams(location.search).get('study');
if(allowed.has(initial))select.value=initial;
let sequence=0;
async function render(){
 const key=select.value,version=++sequence;
 if(!allowed.has(key))return;
 const file='computational-experiment-'+key+'-results.csv';
 document.getElementById('result-download').href=file;
 document.getElementById('result-lesson').href='computational-experiment-'+key+'.html';
 tableRoot.textContent='完整数据可通过上方CSV链接获取。';
 try{
  const r=await fetch(file);
  if(!r.ok)throw Error('HTTP '+r.status);
  const lines=(await r.text()).trim().split(/\r?\n/);
  if(lines.shift()!=='method,case,inputs,outputs')throw Error('invalid header');
  const table=document.createElement('table'),h=table.createTHead().insertRow();
  for(const title of ['案例','输入向量','输出向量']){const c=document.createElement('th');c.textContent=title;h.append(c);}
  const body=table.createTBody();
  for(const line of lines){
   const v=line.split(',');
   if(v.length!==4||!Number.isInteger(Number(v[1])))throw Error('invalid record');
   const values=v[3].replace(/^"|"$/g,'').split(' ').map(Number);
   if(!values.every(Number.isFinite))throw Error('nonfinite');
   const row=body.insertRow();
   for(const field of [v[1],v[2].replace(/^"|"$/g,''),values.map(x=>Number(x.toPrecision(9)).toString()).join(' ')]){
    const cell=row.insertCell();cell.textContent=field;
   }
  }
  const p=document.createElement('p');p.textContent='显示九位有效数字，下载文件保留十七位有效数字。';
  if(version===sequence)tableRoot.replaceChildren(p,table);
 }catch{if(version===sequence)tableRoot.textContent='结果文件可通过上方链接读取。';}
}
select.addEventListener('change',render);
render();
