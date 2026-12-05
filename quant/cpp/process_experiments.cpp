#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using V=std::vector<double>;
V process_compute(const std::string&,const V&);
V P(const std::string& n,const V& a){return process_compute(n,a);}
V run(const std::string& name,const V& a){
if(name=="clock-to-forecast"){V b=a;b.erase(b.begin()+5);auto p=P("hawkes-rescaled-gaps",b);auto q=P("hawkes-conditional-forecast",{a[0],a[1],a[2],p[2],a[5]});double no=a[0]*a[5]-p[2]*std::expm1(-a[2]*a[5])/a[2];return {p[0],p[1],p[2],q[0],q[2],no,q[2]-no};}
if(name=="likelihood-information-ledger"){auto p=P("hawkes-amplitude-information",a);V b{a[0],a[1],a[2],0};b.insert(b.end(),a.begin()+3,a.end());auto q=P("hawkes-rescaled-gaps",b);return {p[0],q[1],p[1],p[2],p[3],p[4],p[5],p[3]*p[5]-p[4]*p[4],p[0]-q[1]};}
if(name=="cluster-count-dispersion"){int k=int(a[2]);auto p=P("borel-cluster-progeny",{a[1],a[2]});double m=p[k+1],v=p[k+2],r=a[0]*m,s=a[0]*(v+m*m);auto q=P("hawkes-conditional-forecast",{a[0],a[1],1,a[0]*a[1]/(1-a[1]),a[3]});return {m,v,p[k],r,s,s/r,q[2],q[2]-r*a[3]};}
if(name=="capacity-one-equivalence"){auto p=P("finite-mm1k",a),q=P("erlang-b-loss",a);return {p[2],q[0],p[3],q[1],p[5],p[2]-q[0],p[3]-q[1]};}
if(name=="service-variance-benchmark"){auto p=P("mg1-service-moments",a),q=P("mm1-wait-quantile",{a[0],1/p[0],1,.5});double c=p[1]/(p[0]*p[0])-1,r=p[3]/q[3],v=(1+c)/2;return {p[0],c,p[3],q[3],r,v,r-v};}
if(name=="pooling-wait-loss"){auto p=P("erlang-c-wait",a),b=P("erlang-b-loss",a),q=P("mm1-wait-quantile",{a[0]/a[2],a[1],1,.5});return {p[0],p[1],p[2],q[3],q[3]-p[2],b[0],b[4]};}
if(name=="metric-order-chain"){auto p=P("weighted-wasserstein1",a),q=P("weighted-wasserstein2",a),e=P("energy-distance",a),d=P("cdf-discrepancies",a);return {p[3],p[0],q[0],d[0],e[0],2*d[2],2*d[0]*p[0],e[0]-2*d[2]};}
if(name=="barycenter-mixture-variance"){int n=int(a[0]);double w=a[1],m=0,s=0;V b{double(n),double(n)};for(int j=0;j<2;j++){double v=j?1-w:w;for(int i=0;i<n;i++){double x=a[2+j*n+i];b.push_back(x);m+=v*x/n;s+=v*x*x/n;}b.insert(b.end(),n,1.0/n);}auto p=P("quantile-barycenter",a),q=P("weighted-wasserstein2",b);double mv=s-m*m,bv=p[n+2],r=w*(1-w)*q[1];return {m,p[n+1],mv,bv,mv-bv,r,mv-bv-r};}
if(name=="robust-mean-attainment"){int n=int(a[0]);auto p=P("wasserstein-robust-mean",a);V out{p[0],p[1],p[2]},dist;for(int j=0;j<2;j++){double edge=a[1+j],gap=std::abs(edge-p[0]),t=gap>0?std::min(1.0,a[3]/gap):0;V b{double(n),double(n+1)};b.insert(b.end(),a.begin()+4,a.end());b.insert(b.end(),a.begin()+4,a.begin()+4+n);b.push_back(edge);for(int i=0;i<n;i++)b.push_back((1-t)*a[4+n+i]);b.push_back(t);auto q=P("weighted-wasserstein1",b);out.push_back(q[2]);dist.push_back(q[0]);}out.insert(out.end(),dist.begin(),dist.end());out.push_back(std::max(std::abs(out[3]-p[1]),std::abs(out[4]-p[2])));return out;}
if(name=="compound-alias-budget"){int n=int(a[1]),k=int(a[2]);auto q=P("cf-compound-poisson-mod",a);V p(k);p[0]=std::exp(-a[0]);for(int i=1;i<k;i++)for(int j=0;j<n;j++){int s=int(a[3+j]);if(s<=i)p[i]+=a[0]*s*a[3+n+j]*p[i-s]/i;}double m=0,d=0,z=0;for(int i=0;i<k;i++){m+=p[i];d+=q[i]-p[i];z=std::max(z,p[i]-q[i]);}return {q[k],m,1-m,d,z,d-(1-m)};}
if(name=="independent-sum-ledger"){int n=int(a[0]),m=int(a[1]),k=int(a[2]);auto p=P("cf-independent-sum",a);V b{double(n*m),double(k)},w;for(int i=0;i<n;i++)for(int j=0;j<m;j++){b.push_back(a[3+i]+a[3+2*n+j]);w.push_back(a[3+n+i]*a[3+2*n+m+j]);}b.insert(b.end(),w.begin(),w.end());auto q=P("lattice-inverse-cf",b);double d=0,s=0;for(int i=0;i<k;i++){double r=p[i]-q[i];d=std::max(d,std::abs(r));s+=r*r/k;}return {p[k],q[k],d,s,p[k+1]};}
if(name=="translation-invariance"){V b(a.begin()+1,a.end()),c=b;int n=int(b[0]),m=int(b[1]);for(int i=0;i<n;i++)c[3+i]+=a[0];for(int j=0;j<m;j++)c[3+2*n+j]+=a[0];auto p=P("cf-frequency-discrepancy",b),q=P("cf-frequency-discrepancy",c);V u{b[0],b[1]},v=u;u.insert(u.end(),b.begin()+3,b.begin()+3+2*n+2*m);v.insert(v.end(),c.begin()+3,c.begin()+3+2*n+2*m);auto x=P("weighted-wasserstein1",u),y=P("weighted-wasserstein1",v),r=P("weighted-wasserstein2",u),s=P("weighted-wasserstein2",v);return {p[0],q[0],x[0],y[0],r[0],s[0],std::max({std::abs(p[0]-q[0]),std::abs(x[0]-y[0]),std::abs(r[0]-s[0])})};}
throw std::invalid_argument("unknown experiment");
}
int main(int argc,char** argv){try{if(argc<3)throw std::invalid_argument("missing input");V a;for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);if(p!=std::string(argv[i]).size()||!std::isfinite(x)||std::abs(x)>1e9)throw std::invalid_argument("invalid input");a.push_back(x);}V o=run(argv[1],a);std::cout<<std::setprecision(17);for(size_t i=0;i<o.size();i++){if(!std::isfinite(o[i]))throw std::runtime_error("nonfinite");if(i)std::cout<<',';std::cout<<o[i];}std::cout<<'\n';}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
