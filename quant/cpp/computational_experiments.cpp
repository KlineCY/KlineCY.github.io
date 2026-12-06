#define COMPUTATIONAL_LIBRARY
#include "computational_research.cpp"
using namespace comp;
V B(const std::string& name,const V& a){return computational_compute(name,a);}
V experiment(const std::string& name,const V& a){
ck(!a.empty());
if(name=="precision-minimum-risk"){
int n=integer(a[0],2,60);double t=a[1],h=a[2];ck(t>=0&&h>=0);V d{double(n)};for(int i=0;i<n;i++)d.push_back(2*t+1+h*(i%3));d.insert(d.end(),n-1,-t);d.insert(d.end(),n,1);auto x=B("tridiagonal-ldlt",d),y=B("tridiagonal-pcg",d);x.resize(n);y.resize(n);double v=1/sum(x),u=1/sum(y);for(double& z:x)z*=v;for(double& z:y)z*=u;auto m=mv(tri(d),x);double e=0,f=0;for(int i=0;i<n;i++){e=std::max(e,std::abs(m[i]-v));f=std::max(f,std::abs(x[i]-y[i]));}return pack(x,{dot(x,m),v,e,f});
}
if(name=="continuous-integer-budget"){
int n=integer(a[0],1,8);ck(a.size()==2+3u*n);V p{a[0],a[1]};p.insert(p.end(),a.begin()+2+n,a.end());p.insert(p.end(),n,0);p.insert(p.end(),a.begin()+2,a.begin()+2+n);auto x=B("weighted-box-budget",p),y=B("separable-integer-lots",a);double c=2*x[n],d=y[n];x.resize(n);y.resize(n);return pack(pack(x,y),{c,d,d-c,sum(y)-a[1]});
}
if(name=="equal-cost-quadrature"){
ck(a.size()==4);int n=integer(a[1],1,1000);V p=a;p[1]=2*n;auto x=B("simpson-error-ledger",p),y=B("gauss-legendre-panel",a);return {x[3],x[0],y[0],std::abs(x[4]),std::abs(y[3]),std::abs(x[6])};
}
if(name=="equal-sample-design-variance"){
int N=integer(a[0],2,15),n=integer(a[1],1,N);ck(a.size()==2u+N);V y(a.begin()+2,a.end()),p=a,q{double(N)};p.insert(p.end(),N,1./N);q.insert(q.end(),y.begin(),y.end());q.insert(q.end(),N,double(n)/N);q.insert(q.end(),N,n==N?1.:0.);auto x=B("srs-exact-total",a),z=B("hansen-hurwitz-exact",p),w=B("bernoulli-ht-total",q);return {x[0],x[3],z[2],w[2],z[2]-x[3],w[2]-x[3]};
}
if(name=="default-tail-importance-tilt"){
ck(a.size()>=3);int n=integer(a[0],2,12),k=integer(a[1],1,n);double t=a[2];ck(t>=0&&t<=3&&a.size()==3u+n);V p{double(n)};for(int i=0;i<n;i++){ck(a[3+i]>.001&&a[3+i]<.999);p.push_back(a[3+i]);}auto f=B("heterogeneous-default-count",p);f.resize(n+1);V q(n+1),v{double(n+1)};for(int i=0;i<=n;i++)q[i]=f[i]*std::exp(t*i);double z=sum(q);for(double& u:q)u/=z;v=pack(pack(v,f),q);for(int i=0;i<=n;i++)v.push_back(i>=k);auto x=B("finite-importance-proposal",v);return {x[0],x[1],x[2],x[3],x[5],x[1]-x[2]};
}
if(name=="regime-tail-posterior-attribution"){
ck(a.size()>=3);int n=integer(a[0],2,12),k=integer(a[1],1,n);double w=a[2];ck(w>=0&&w<=1&&a.size()==3+2u*n);auto m=B("two-regime-default-count",a);V p{a[0],a[1]},q=p;p.insert(p.end(),a.begin()+3,a.begin()+3+n);q.insert(q.end(),a.begin()+3+n,a.end());auto x=B("default-tail-attribution",p),y=B("default-tail-attribution",q);double T=m[2*n+2],U=m[2*n+3],r=w*x[0]/T;V v{T,U,r};for(int i=0;i<n;i++)v.push_back(r*x[1+i]+(1-r)*y[1+i]);double z=0;for(int i=k;i<=n;i++)z+=i*m[i]/T;v.push_back(z);return v;
}
if(name=="hazard-rmst-approximation"){
ck(a.size()>=2);double T=a[0];V p(a.begin()+1,a.end());auto x=B("kaplan-meier-greenwood",p),y=B("nelson-aalen-hazard",p),z=B("restricted-mean-survival",a);int k=int(x[0]);double v=0,h=0;for(int i=0;i<k;i++)if(x[1+i]<=T){v=x[1+4*k+i];h=y[1+k+i];}return {z[0],z[1],z[1]-z[0],z[2],z[3],v,h};
}
if(name=="bridge-midpoint-tower"){
ck(a.size()==4);double x=a[0],y=a[1],s=a[2],T=a[3];ck(x>0&&x<=1&&y>0&&y<=1&&s>=.1&&s<=.8&&T>=.1&&T<=2);double m=(x+y)/2,v=s*std::sqrt(T)/2,l=std::max(-10.,-m/v),u=10.;auto f=[&](double z){double q=m+v*z;double h=-std::expm1(-4*x*std::max(0.,q)/(s*s*T)),k=-std::expm1(-4*y*std::max(0.,q)/(s*s*T));return std::exp(-z*z/2)/std::sqrt(2*std::acos(-1.))*h*k;};int n=4096;double h=(u-l)/n,z=f(l)+f(u);for(int i=1;i<n;i++)z+=(i%2?4:2)*f(l+i*h);z*=h/3;double S=B("bridge-crossing-probability",a)[1];return {S,z,z-S,Phi(-10.)};
}
throw std::invalid_argument("unknown experiment");
}
int main(int argc,char** argv){try{ck(argc>=2);V a;for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);ck(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}V v=experiment(argv[1],a);std::cout<<std::setprecision(17);for(size_t i=0;i<v.size();i++){ck(std::isfinite(v[i]));if(i)std::cout<<',';std::cout<<v[i];}std::cout<<'\n';}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
