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
if(name=="cardinality-relaxation-gap"){
ck(a.size()>=3);int n=integer(a[0],1,7);ck(a.size()==3+2u*n);V p{a[0],a[1]};p.insert(p.end(),a.begin()+3,a.begin()+3+n);auto x=B("turnover-l1-projection",p),y=B("cardinality-trade-tracking",a);double c=x[n+1];return {c,y[0],y[0]-c,y[2],y[1]};
}
if(name=="expert-likelihood-wealth"){
ck(a.size()>=2);int m=integer(a[0],2,20),T=integer(a[1],1,100);ck(a.size()==2u+T+T*m);V p{a[0],a[1]};for(int t=0;t<T;t++){int y=integer(a[2+t],0,1);for(int j=0;j<m;j++){double q=a[2+T+t*m+j];ck(q>=.25&&q<=.75);p.push_back(2*(y?q:1-q));}}auto x=B("specialist-logloss",a),z=B("expert-account-wealth",p);double r=*std::max_element(x.begin()+1,x.begin()+1+m);return {x[0],z[0],x[0]-T*std::log(2.)+std::log(z[0]),r,z[z.size()-3]};
}
if(name=="binary-rank-fisher-equivalence"){
ck(a.size()==3);int n=integer(a[0],1,9),u=integer(a[1],0,n),v=integer(a[2],0,n);V p{double(n),double(n)};p.insert(p.end(),u,1);p.insert(p.end(),n-u,0);p.insert(p.end(),v,1);p.insert(p.end(),n-v,0);auto x=B("exact-rank-sum",p),f=B("fisher-conditional-test",{double(u),double(n-u),double(v),double(n-v)});double d=double(u-v)/n;return {x[0],x[1],x[2],f[3],d,x[1]-.5-.5*d};
}
if(name=="bond-yield-greek-reconciliation"){
ck(a.size()==6&&a[5]>-.19&&a[5]<.49);auto x=B("regular-coupon-clean-dirty",a);V z=a;z[5]=x[0];auto r=B("coupon-bond-yield-inversion",z);double h=1e-4;z=a;z[5]+=h;double u=B("regular-coupon-clean-dirty",z)[0];z=a;z[5]-=h;double v=B("regular-coupon-clean-dirty",z)[0];return {r[0],x[0],x[1],x[2],x[5],(v-u)/2,x[4],(u+v-2*x[0])/(x[0]*h*h)};
}
if(name=="normalized-information-update"){
int n=integer(a[0],2,40);ck(a.size()==5+2u*n);V x(a.begin()+1,a.begin()+1+n),p(a.begin()+1+n,a.begin()+1+2*n);pmf(p);double z=a[1+2*n],w=a[2+2*n],u=a[3+2*n],v=a[4+2*n];ck(w>=0);double m=dot(x,p),q=0;for(int i=0;i<n;i++)q+=p[i]*sq(x[i]);auto r=B("rank-one-information-update",{1,m,q,z,w,u,v});V d{double(n+1)};d=pack(d,x);d.push_back(z);for(double k:p)d.push_back(k/(1+w));d.push_back(w/(1+w));d.push_back(u);d.push_back(v);auto t=B("design-information-metrics",d);return {r[2],r[3],t[3],r[5],r[1]/r[0],t[3]-(1+w)*r[3]};
}
if(name=="binomial-coverage-ledger"){
ck(a.size()==2);int n=integer(a[0],1,30);double p=a[1];ck(p>=0&&p<=1);V f=pb(V(n,p));double C=0,W=0,L=0,M=0;for(int k=0;k<=n;k++){auto x=B("clopper-pearson-interval",{double(n),double(k),.05});double m=double(k)/n,z=1.95996398454*std::sqrt(m*(1-m)/n),l=std::max(0.,m-z),u=std::min(1.,m+z);if(x[1]<=p+1e-12&&p<=x[2]+1e-12)C+=f[k];if(l<=p+1e-12&&p<=u+1e-12)W+=f[k];L+=f[k]*x[3];M+=f[k]*(u-l);}return {C,W,L,M,C-.95};
}
if(name=="venue-fee-vs-price-priority"){
ck(a.size()>=2);int n=integer(a[0],1,6),Q=integer(a[1],0,30);ck(a.size()==2+3u*n);V z{a[0],a[1],1e9};z.insert(z.end(),a.begin()+2,a.begin()+2+n);z.insert(z.end(),a.begin()+2+2*n,a.end());auto x=B("depth-sweep-ledger",z),y=B("fee-adjusted-venue-routing",a);double c=0;for(int i=0;i<n;i++)c+=x[i]*(a[2+i]+a[2+n+i]);V out{c,y[n+2],c-y[n+2],y[n]};x.resize(n);y.resize(n);return pack(pack(out,x),y);
}
if(name=="rts-tridiagonal-precision"){
auto s=kal(a);int n=integer(a[0],2,30);double f=a[1],q=a[2],r=a[3],m=a[4],p=a[5];ck(std::abs(f)<=.5&&p<=q);V d(n),b(n-1,-f/q),v(n);d[0]=1/p;v[0]=m/p;for(int i=0;i<n;i++){if(i){d[i]+=1/q;d[i-1]+=f*f/q;}if(a[6+n+i]){d[i]+=1/r;v[i]+=a[6+i]/r;}}V x=pack(pack(pack(V{double(n)},d),b),v);auto y=B("tridiagonal-ldlt",x),z=B("tridiagonal-inverse-diagonal",x);double e=0,h=0;for(int i=0;i<n;i++){e=std::max(e,std::abs(y[i]-s.u[i]));h=std::max(h,std::abs(z[i]-s.v[i]));}return pack(pack(s.u,s.v),{e,h,y[n]});
}
throw std::invalid_argument("unknown experiment");
}
int main(int argc,char** argv){try{ck(argc>=2);V a;for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);ck(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}V v=experiment(argv[1],a);std::cout<<std::setprecision(17);for(size_t i=0;i<v.size();i++){ck(std::isfinite(v[i]));if(i)std::cout<<',';std::cout<<v[i];}std::cout<<'\n';}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
