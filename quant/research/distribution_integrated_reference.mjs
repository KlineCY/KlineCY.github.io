export function reference(name,a){
 const sum=x=>x.reduce((s,v)=>s+v,0),prod=x=>x.reduce((s,v)=>s*v,1),mean=x=>sum(x)/x.length;
 const expint=(k,l,r)=>k===0?r-l:Math.exp(k*l)*Math.expm1(k*(r-l))/k;
 const sf=(x,b,z)=>Math.exp(x===0?-z/b:-Math.log1p(x*z/b)/x);
 const pot=(u,p,x,b,q)=>{const L=Math.log(p/(1-q)),z=x===0?b*L:b*Math.expm1(x*L)/x;return [u+z,u+z+(b+x*z)/(1-x)]};
 const sorted=x=>[...x].sort((u,v)=>u-v);
 if(name==="clayton-tail-path"){
  const [t,u,p]=a,v=Math.exp(-Math.log1p(Math.pow(u,-t)*Math.expm1(-t*Math.log(p)/(1+t)))/t);
  return [Math.pow(2-Math.pow(u,t),-1/t),Math.pow(2,-1/t),v,p,u];
 }
 if(name==="rank-transform"){
  const [n,t]=a,x=a.slice(2,2+n),y=a.slice(2+n);
  const rank=z=>z.map(v=>1+z.filter(w=>w<v).length+.5*(z.filter(w=>w===v).length-1));
  const r=rank(x),s=rank(y),m=(n+1)/2;
  const rho=sum(r.map((v,i)=>(v-m)*(s[i]-m)))/Math.sqrt(sum(r.map(v=>(v-m)**2))*sum(s.map(v=>(v-m)**2)));
  let p=0,b=0,d=0;
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){const u=Math.sign(x[i]-x[j]),v=Math.sign(y[i]-y[j]);p+=u*v;b+=u*u;d+=v*v}
  const tau=p/Math.sqrt(b*d),cop=sum(r.map((v,i)=>+(v/(n+1)<=t&&s[i]/(n+1)<=t)))/n;
  return [rho,rho,tau,tau,cop,cop];
 }
 if(name==="pot-threshold-invariance"){
  const [u,p,x,b,h,q]=a,v=pot(u,p,x,b,q);
  return [...v,...v,p*sf(x,b,h),b+x*h];
 }
 if(name==="pareto-grid"){
  const [x,n,k]=a,v=Array.from({length:n},(_,j)=>Math.pow((j+.5)/n,-x)),u=v[k];
  return [mean(v.slice(0,k).map(z=>Math.log(z/u))),u,mean(v.slice(0,k).map(z=>z-u)),x*u/(1-x),k/n];
 }
 if(name==="expectile-omega"){
  const [n,t]=a,x=sorted(a.slice(2));
  let e=0;
  for(let k=0;k<=n;k++){
   e=((1-t)*sum(x.slice(0,k))+t*sum(x.slice(k)))/((1-t)*k+t*(n-k));
   if((k===0||e>=x[k-1]-1e-12)&&(k===n||e<=x[k]+1e-12))break;
  }
  return [e,mean(x.map(v=>Math.max(v-e,0))),mean(x.map(v=>Math.max(e-v,0))),(1-t)/t,(1-t)/t,0];
 }
 if(name==="layer-telescope"){
  const [n,l,h]=a,x=a.slice(3),p=mean(x.map(v=>Math.min(v,l))),q=mean(x.map(v=>Math.max(Math.min(v,h)-l,0))),r=mean(x.map(v=>Math.max(v-h,0)));
  return [p,q,r,mean(x),mean(x),q+r];
 }
 if(name==="quadrature-convergence"){
  const [k,l,r,n]=a,e=expint(k,l,r);
  const midpoint=m=>{const h=(r-l)/m;return h*sum(Array.from({length:m},(_,i)=>Math.exp(k*(l+(i+.5)*h))))};
  const trap=m=>{const h=(r-l)/m;return h*(.5*(Math.exp(k*l)+Math.exp(k*r))+sum(Array.from({length:m-1},(_,i)=>Math.exp(k*(l+(i+1)*h)))))};
  const simp=m=>(4*trap(m)-trap(m/2))/3,s=simp(n),t=simp(2*n);
  return [Math.abs(midpoint(n)-e),Math.abs(midpoint(2*n)-e),Math.abs(s-e),Math.abs(t-e),Math.abs((16*t-s)/15-e),e];
 }
 if(name==="coupon-piecewise"){
  const [r,n,h,c]=a,t=n*h,e=c*expint(-r,0,t),d=Math.exp(-r*t);
  return [e,e,d,d,e+d,e+d];
 }
 if(name==="cip-mtm-chain"){
  const [s,d,f,t,e,w,k]=a,F=s*(1+d*t)/(1+f*t),l=s*(1-e)*(1+(d-w)*t)/(1+(f+w)*t),h=s*(1+e)*(1+(d+w)*t)/(1+(f-w)*t);
  return [F,l,h,(F-k)/(1+d*t),F,0];
 }
 if(name==="hedge-path"){
  const [n,w]=a,r=a.slice(2,2+n),s=a.slice(2+n,2+2*n),f=a.slice(2+2*n,2+3*n),h=a.slice(2+3*n),g=r.map((v,i)=>(1+v-h[i])*s[i]+h[i]*f[i]);
  const p=w*prod(g);
  return [p,p,w*prod(r.map((v,i)=>(1+v)*s[i])),w*Math.min(1,...g.map((_,i)=>prod(g.slice(0,i+1)))),g[n-1]-1];
 }
 if(name==="arm-loan-path"){
  const [B,n,r0,c1,c2,cl,fl,m]=a,ix=a.slice(8);
  let r=r0,b=B,p=0,i=0,A=0,peak=0,first=0;
  for(let j=0;j<ix.length;j++){
   const cap=j===0?c1:c2;
   r=Math.max(Math.max(fl,r0-cl,r-cap),Math.min(Math.min(r0+cl,r+cap),ix[j]+m));
   if(j===0)first=r;
   const q=r/12,left=n-j,P=q===0?b/left:b*q/(-Math.expm1(-left*Math.log1p(q))),interest=b*q,principal=P-interest;
   b-=principal;p+=principal;i+=interest;A+=P;peak=Math.max(peak,P);
  }
  return [b,p,i,A,first,r,peak];
 }
 if(name==="credit-reserve-chain"){
  const [B,R,K,T,n]=a,ds=a.slice(5,5+n),ps=a.slice(5+n,5+2*n),gs=a.slice(5+2*n,5+3*n),es=a.slice(5+3*n);
  let b=B,r=R,d=0,p=0,l=0,rec=0,un=0,dist=0,abs=0;
  for(let j=0;j<n;j++){
   const h=ds[j]+ps[j],ex=-b*Math.expm1(-h*T),D=h===0?0:ex*ds[j]/h,P=ex-D,L=D*gs[j];
   b-=ex;d+=D;p+=P;l+=L;rec+=D-L;
   const x=Math.min(es[j],L),y=Math.min(r,L-x),z=L-x-y,v=Math.min(es[j]-x,K-r+y);
   r=r-y+v;un+=z;dist+=es[j]-x-v;abs+=x;
  }
  return [b,d,p,l,rec,r,un,dist,abs];
 }
 throw Error("unknown experiment");
}
