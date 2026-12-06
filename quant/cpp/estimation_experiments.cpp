#define ESTIMATION_LIBRARY
#include "estimation_research.cpp"
using namespace estimation;
V B(const std::string& name,const V& a){return estimation::compute(name,a);}
V experiment(const std::string& name,const V& a){
ck(!a.empty());
if(name=="merge-weighted-uniform"){
ck(a.size()>=2);int n=integer(a[0],3,200);ck(a.size()==2+2u*n);auto m=B("merge-centered-covariance",a);V w{a[0]};w.insert(w.end(),a.begin()+2,a.end());w.insert(w.end(),n,1);auto z=B("reliability-weighted-covariance",w);return {m[0],m[1],m[2],m[3],m[4],z[7],m[4]-z[7],z[8]};
}
if(name=="qr-affine-invariance"){
ck(a.size()>=5);int n=integer(a[0],4,100);double sx=a[1],sz=a[2],ax=a[3],az=a[4];ck(sx>0&&sz>0&&a.size()==5+4u*n);V p{a[0]};p.insert(p.end(),a.begin()+5,a.end());V q=p;for(int i=0;i<n;i++){q[1+i]=sx*p[1+i]+ax;q[1+n+i]=sz*p[1+n+i]+az;}auto x=B("householder-weighted-regression",p),y=B("householder-weighted-regression",q);V z{y[0]+ax*y[1]+az*y[2],sx*y[1],sz*y[2]};double e=0;for(int i=0;i<n;i++)e=std::max(e,std::abs(x[0]+x[1]*p[1+i]+x[2]*p[1+n+i]-z[0]-z[1]*p[1+i]-z[2]*p[1+n+i]));return {x[0],x[1],x[2],z[0],z[1],z[2],x[3],y[3],e};
}
if(name=="huber-response-contamination"){
ck(a.size()>=4);int n=integer(a[0],4,60);ck(a.size()==4+2u*n);V p{a[0],a[1],a[2]};p.insert(p.end(),a.begin()+4,a.end());V q=p;q.back()+=a[3];auto x=B("huber-ridge-irls",p),y=B("huber-ridge-irls",q);return {x[0],x[1],y[0],y[1],x[4],x[5],y[4],y[5],std::hypot(y[0]-x[0],y[1]-x[1]),std::hypot(y[4]-x[4],y[5]-x[5]),y[1]-x[1],y[5]-x[5]};
}
if(name=="deming-reciprocal-symmetry"){
ck(a.size()>=2);int n=integer(a[0],3,100);ck(a[1]>0&&a.size()==2+2u*n);V z{a[0],1/a[1]};z.insert(z.end(),a.begin()+2+n,a.end());z.insert(z.end(),a.begin()+2,a.begin()+2+n);auto x=B("deming-errors-in-variables",a),y=B("deming-errors-in-variables",z);return {x[0],x[1],y[0],y[1],x[1]*y[1]-1,y[0]+x[0]/x[1],y[3]-a[1]*x[3]};
}
if(name=="ratio-empirical-likelihood"){
ck(a.size()>=2);int n=integer(a[0],3,100);ck(a.size()==2+2u*n);V p{a[0]};p.insert(p.end(),a.begin()+2,a.end());auto x=B("jackknife-ratio-influence",p);ck(x[4]>1e-12);V z{a[0],0};for(int i=0;i<n;i++)z.push_back(a[2+i]-a[1]*a[2+n+i]);auto w=B("empirical-likelihood-mean",z);double u=0,v=0,s=0;for(int i=0;i<n;i++){u+=w[i]*a[2+i];v+=w[i]*a[2+n+i];s+=w[i];}return {x[0],x[1],w[n],sq(x[0]-a[1])/x[4],u/v,s,u/v-a[1]};
}
if(name=="bootstrap-jackknife-mean-scale"){
int n=integer(a[0],3,6);ck(a.size()==1u+n);auto x=B("exact-bootstrap-mean-law",a),z=B("jackknife-variance-pseudovalues",a);double v=z[0]/n;return {x[2],v,x[2]-v*(n-1)/n,z[z.size()-2],z[0]};
}
if(name=="em-path-global-gap"){
ck(a.size()>=3);int n=integer(a[0],1,100),T=integer(a[2],1,20);ck(a.size()==3+2u*n);V v{a[0],a[1]};v.insert(v.end(),a.begin()+3,a.end());auto m=mix(v);auto z=B("mixture-weight-mle-kkt",v);double p=m.p;V P{p},L{ll(m,p)};for(int t=0;t<T;t++){double q=0;for(int i=0;i<n;i++)q+=p*m.f[i]/(p*m.f[i]+(1-p)*m.g[i]);p=q/n;ck(p>0&&p<1);P.push_back(p);L.push_back(ll(m,p));}double s=0;for(int i=0;i<n;i++)s+=(m.f[i]-m.g[i])/(p*m.f[i]+(1-p)*m.g[i]);return pack(pack(P,L),{z[0],z[1],z[1]-L.back(),s});
}
if(name=="louis-em-contraction"){
ck(a.size()==2);int n=integer(a[0],2,100);double d=a[1];ck(n%2==0&&d>=.001&&d<=.49);V x{a[0],.5};for(int i=0;i<n;i++)x.push_back(.5+(i%2?-d:d));for(int i=0;i<n;i++)x.push_back(.5+(i%2?d:-d));auto z=B("louis-missing-information",x);double h=1e-5;x[1]=.5+h;double u=B("mixture-weight-em-step",x)[n];x[1]=.5-h;double v=B("mixture-weight-em-step",x)[n];return {z[2],z[3],z[4],z[4]/z[3],(u-v)/(2*h),1-4*d*d};
}
throw std::invalid_argument("unknown experiment");
}
int main(int argc,char** argv){try{ck(argc>=2);V a;for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);ck(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}V v=experiment(argv[1],a);std::cout<<std::setprecision(17);for(size_t i=0;i<v.size();i++){ck(std::isfinite(v[i]));if(i)std::cout<<',';std::cout<<v[i];}std::cout<<'\n';}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
