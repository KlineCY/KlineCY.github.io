#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using V=std::vector<double>;
namespace comp {
void ck(bool b){if(!b)throw std::invalid_argument("outside domain");}
int integer(double x,int l,int h){ck(x>=l&&x<=h&&std::floor(x)==x);return int(x);}
double sq(double x){return x*x;}
double sum(const V& x){return std::accumulate(x.begin(),x.end(),0.);}
double dot(const V& x,const V& y){return std::inner_product(x.begin(),x.end(),y.begin(),0.);}
double norm(const V& x){return std::sqrt(dot(x,x));}
V pack(V x,const V& y){x.insert(x.end(),y.begin(),y.end());return x;}
void pmf(const V& x){ck(!x.empty()&&std::abs(sum(x)-1)<1e-10);for(double v:x)ck(v>=0&&v<=1);}
struct Tri{int n;V d,b,r;};
Tri tri(const V& a){ck(!a.empty());int n=integer(a[0],2,80);ck(a.size()==3u*n);Tri t{n,V(a.begin()+1,a.begin()+1+n),V(a.begin()+1+n,a.begin()+2*n),V(a.begin()+2*n,a.end())};for(int i=0;i<n;i++)ck(t.d[i]>(i?std::abs(t.b[i-1]):0)+(i<n-1?std::abs(t.b[i]):0)+1e-12);return t;}
V mv(const Tri& t,const V& x){V y(t.n);for(int i=0;i<t.n;i++)y[i]=t.d[i]*x[i]+(i?t.b[i-1]*x[i-1]:0)+(i<t.n-1?t.b[i]*x[i+1]:0);return y;}
double res(const Tri& t,const V& x){V y=mv(t,x);double r=0;for(int i=0;i<t.n;i++)r=std::max(r,std::abs(y[i]-t.r[i]));return r;}
V ldlt(const Tri& t){V d=t.d,x=t.r;for(int i=1;i<t.n;i++){double q=t.b[i-1]/d[i-1];d[i]-=q*t.b[i-1];x[i]-=q*x[i-1];}for(int i=0;i<t.n;i++)x[i]/=d[i];for(int i=t.n-2;i>=0;i--)x[i]-=t.b[i]/d[i]*x[i+1];return x;}
double fun(int k,double x){switch(k){case 0:return 1;case 1:return x*x;case 2:return x*x*x*x;case 3:return std::exp(x);default:return std::sin(x);}}
double primitive(int k,double x){switch(k){case 0:return x;case 1:return x*x*x/3;case 2:return std::pow(x,5)/5;case 3:return std::exp(x);default:return -std::cos(x);}}
double deriv(int k,double x){switch(k){case 0:return 0;case 1:return 2*x;case 2:return 4*x*x*x;case 3:return std::exp(x);default:return std::cos(x);}}
V compute(const std::string& name,const V& a){
ck(!a.empty());
if(name=="tridiagonal-ldlt"){
ck(a.size()>=1);
auto t=tri(a);int n=t.n;V d=t.d,b=t.b,x=t.r;double L=0;for(int i=1;i<n;i++){double q=b[i-1]/d[i-1];d[i]-=q*b[i-1];x[i]-=q*x[i-1];}for(int i=0;i<n;i++){L+=std::log(d[i]);x[i]/=d[i];}for(int i=n-2;i>=0;i--)x[i]-=b[i]/d[i]*x[i+1];return pack(x,{L,res(t,x)});
}
if(name=="tridiagonal-pcg"){
ck(a.size()>=1);
auto t=tri(a);int n=t.n;V x(n),r=t.r,z(n),p;for(int i=0;i<n;i++)z[i]=r[i]/t.d[i];p=z;double rz=dot(r,z);for(int k=0;k<4*n&&norm(r)>1e-12*std::max(1.,norm(t.r));k++){V q=mv(t,p);double h=rz/dot(p,q);for(int i=0;i<n;i++){x[i]+=h*p[i];r[i]-=h*q[i];z[i]=r[i]/t.d[i];}double s=dot(r,z);if(s==0)break;for(int i=0;i<n;i++)p[i]=z[i]+s/rz*p[i];rz=s;}return pack(x,{res(t,x),.5*dot(x,mv(t,x))-dot(t.r,x)});
}
if(name=="jacobi-error-bound"){
ck(a.size()>=2);
ck(a.size()>1);int k=integer(a[0],1,200);auto t=tri(V(a.begin()+1,a.end()));int n=t.n;V x(n),y(n);double q=0,e=0;for(int i=0;i<n;i++)q=std::max(q,((i?std::abs(t.b[i-1]):0)+(i<n-1?std::abs(t.b[i]):0))/t.d[i]);for(int j=0;j<k;j++){e=0;for(int i=0;i<n;i++){y[i]=(t.r[i]-(i?t.b[i-1]*x[i-1]:0)-(i<n-1?t.b[i]*x[i+1]:0))/t.d[i];e=std::max(e,std::abs(y[i]-x[i]));}x.swap(y);}V z=ldlt(t);double E=0;for(int i=0;i<n;i++)E=std::max(E,std::abs(x[i]-z[i]));return pack(x,{res(t,x),q,q*e/(1-q),E});
}
if(name=="tridiagonal-inverse-diagonal"){
ck(a.size()>=1);
auto t=tri(a);int n=t.n;V d=t.d,x(n);double L=0;for(int i=1;i<n;i++)d[i]-=t.b[i-1]*t.b[i-1]/d[i-1];x[n-1]=1/d[n-1];for(int i=n-2;i>=0;i--)x[i]=1/d[i]+sq(t.b[i]/d[i])*x[i+1];for(double v:d)L+=std::log(v);return pack(x,{sum(x),L});
}
if(name=="weighted-isotonic-pava"){
ck(a.size()>=1);
int n=integer(a[0],1,100);ck(a.size()==1+2u*n);V w,y;std::vector<int>len;for(int i=0;i<n;i++){ck(a[1+n+i]>0);w.push_back(a[1+n+i]);y.push_back(a[1+i]);len.push_back(1);while(y.size()>1&&y[y.size()-2]>y.back()){size_t j=y.size()-2;y[j]=(w[j]*y[j]+w.back()*y.back())/(w[j]+w.back());w[j]+=w.back();len[j]+=len.back();w.pop_back();y.pop_back();len.pop_back();}}V x;for(size_t i=0;i<y.size();i++)x.insert(x.end(),len[i],y[i]);double L=0,R=0,Vio=0;for(int i=0;i<n;i++){double d=x[i]-a[1+i];L+=a[1+n+i]*d*d;R+=a[1+n+i]*d;if(i)Vio=std::max(Vio,x[i-1]-x[i]);}return pack(x,{L,Vio,R});
}
if(name=="weighted-box-budget"){
ck(a.size()>=2);
int n=integer(a[0],1,80);ck(a.size()==2+4u*n);double B=a[1],lo=1e300,hi=-1e300,L=0,U=0;for(int i=0;i<n;i++){double y=a[2+i],w=a[2+n+i],l=a[2+2*n+i],u=a[2+3*n+i];ck(w>0&&l<=u);L+=l;U+=u;lo=std::min(lo,w*(y-u));hi=std::max(hi,w*(y-l));}ck(B>=L-1e-12&&B<=U+1e-12);V x(n);auto f=[&](double v){for(int i=0;i<n;i++)x[i]=std::clamp(a[2+i]-v/a[2+n+i],a[2+2*n+i],a[2+3*n+i]);return sum(x);};for(int k=0;k<100;k++){double m=(lo+hi)/2;if(f(m)>B)lo=m;else hi=m;}f((lo+hi)/2);double z=0;for(int i=0;i<n;i++)z+=.5*a[2+n+i]*sq(x[i]-a[2+i]);return pack(x,{z,sum(x)-B});
}
if(name=="turnover-l1-projection"){
ck(a.size()>=2);
int n=integer(a[0],1,100);double R=a[1];ck(R>=0&&a.size()==2u+n);V v(a.begin()+2,a.end()),z=v;for(double& x:z)x=std::abs(x);std::sort(z.rbegin(),z.rend());double t=0,s=0;if(sum(z)>R){for(int i=0;i<n;i++){s+=z[i];t=(s-R)/(i+1);if(i==n-1||t>=z[i+1])break;}}double l=0,d=0;for(double& x:v){double y=std::copysign(std::max(0.,std::abs(x)-t),x);l+=std::abs(y);d+=sq(y-x);x=y;}return pack(v,{l,d,t});
}
if(name=="two-halfspace-dykstra"){
ck(a.size()>=5);
ck(a.size()==5&&std::abs(a[2])<=.8);double c=a[2],s=std::sqrt(1-c*c);V x{a[0],a[1]},p(2),q(2);for(int k=0;k<2000;k++){double u=x[0]+p[0],v=x[1]+p[1],h=std::max(0.,u-a[3]);double y=u-h,z=v;p={h,0};u=y+q[0];v=z+q[1];h=std::max(0.,c*u+s*v-a[4]);x={u-c*h,v-s*h};q={c*h,s*h};}return {x[0],x[1],sq(x[0]-a[0])+sq(x[1]-a[1]),std::max({0.,x[0]-a[3],c*x[0]+s*x[1]-a[4]})};
}
if(name=="simpson-error-ledger"){
ck(a.size()>=4);
ck(a.size()==4);int k=integer(a[0],0,4),n=integer(a[1],2,2000);double l=a[2],u=a[3];ck(n%2==0&&l>=-3&&u<=3&&l<u);auto f=[&](int m){double h=(u-l)/m,z=fun(k,l)+fun(k,u);for(int j=1;j<m;j++)z+=(j%2?4:2)*fun(k,l+j*h);return h*z/3;};double x=f(n),y=f(2*n),z=(16*y-x)/15,e=primitive(k,u)-primitive(k,l);return {x,y,z,e,x-e,y-e,z-e};
}
if(name=="gauss-legendre-panel"){
ck(a.size()>=4);
ck(a.size()==4);int k=integer(a[0],0,4),n=integer(a[1],1,1000);double l=a[2],u=a[3];ck(l>=-3&&u<=3&&l<u);double h=(u-l)/(2*n),x=0,y=0;for(int i=0;i<n;i++){double m=l+(2*i+1)*h,d=h/std::sqrt(3.),e=h*std::sqrt(.6);x+=h*(fun(k,m-d)+fun(k,m+d));y+=h*(5*(fun(k,m-e)+fun(k,m+e))+8*fun(k,m))/9;}double z=primitive(k,u)-primitive(k,l);return {x,y,z,x-z,y-z};
}
if(name=="chebyshev-barycentric"){
ck(a.size()>=3);
ck(a.size()==3);int k=integer(a[0],0,4),n=integer(a[1],1,30);double x=a[2],p=0,q=0,t=fun(k,x);ck(std::abs(x)<=1);for(int j=0;j<=n;j++){double z=std::cos(std::acos(-1.)*j/n);if(std::abs(x-z)<1e-14)return {fun(k,z),t,fun(k,z)-t};double w=(j%2?-1:1)*(j==0||j==n?.5:1)/(x-z);p+=w*fun(k,z);q+=w;}p/=q;return {p,t,p-t};
}
if(name=="richardson-first-derivative"){
ck(a.size()>=3);
ck(a.size()==3);int k=integer(a[0],0,4);double x=a[1],h=a[2];ck(std::abs(x)<=2&&h>=1e-4&&h<=.5);double p=(fun(k,x+h)-fun(k,x-h))/(2*h),q=(fun(k,x+h/2)-fun(k,x-h/2))/h,r=(4*q-p)/3,t=deriv(k,x);return {p,q,r,t,p-t,q-t,r-t};
}
if(name=="srs-exact-total"){
ck(a.size()>=2);
int N=integer(a[0],2,15),n=integer(a[1],1,N);ck(a.size()==2u+N);V y(a.begin()+2,a.end());double T=sum(y),m=T/N,Vr=0,E=0,c=0;for(unsigned mask=0;mask<(1u<<N);mask++){int k=0;double z=0;for(int i=0;i<N;i++)if(mask&(1u<<i)){k++;z+=y[i];}if(k==n){z*=double(N)/n;E+=z;Vr+=sq(z-T);c++;}}double S=0;for(double z:y)S+=sq(z-m)/(N-1);return {T,E/c,Vr/c,double(N)*N/n*(1-double(n)/N)*S};
}
if(name=="stratified-integer-allocation"){
ck(a.size()>=2);
int H=integer(a[0],2,5),n=integer(a[1],H,60);ck(a.size()==2+2u*H);V N(H),v(H),x(H,1),u(H,1);for(int i=0;i<H;i++){N[i]=integer(a[2+i],1,12);ck(a[2+H+i]>0);v[i]=sq(N[i]*a[2+H+i]);}ck(n<=sum(N));for(int j=H;j<n;j++){int b=-1;double best=-1;for(int i=0;i<H;i++)if(x[i]<N[i]){double d=v[i]/(x[i]*(x[i]+1));if(d>best+1e-12){best=d;b=i;}}x[b]++;for(int i=0;i<H;i++)if(u[i]<N[i]){u[i]++;break;}}double s=0,t=0;for(int i=0;i<H;i++){s+=v[i]*(1/x[i]-1/N[i]);t+=v[i]*(1/u[i]-1/N[i]);}return pack(x,{s,t-s});
}
if(name=="hansen-hurwitz-exact"){
ck(a.size()>=2);
int N=integer(a[0],1,100),m=integer(a[1],1,10000);ck(a.size()==2+2u*N);V y(a.begin()+2,a.begin()+2+N),p(a.begin()+2+N,a.end());pmf(p);double T=sum(y),v=0,u=0;for(int i=0;i<N;i++){ck(p[i]>0);v+=p[i]*sq(y[i]/p[i]-T);u+=sq(N*y[i]-T)/N;}return {T,v,v/m,u/m,(u-v)/m};
}
if(name=="bernoulli-ht-total"){
ck(a.size()>=1);
int N=integer(a[0],1,100);ck(a.size()==1+3u*N);double T=0,H=0,V=0,W=0,m=0;for(int i=0;i<N;i++){double y=a[1+i],p=a[1+N+i];int z=integer(a[1+2*N+i],0,1);ck(p>0&&p<=1&&(p<1||z));T+=y;H+=z*y/p;V+=(1-p)*y*y/p;W+=z*(1-p)*sq(y/p);m+=z;}return {T,H,V,W,m};
}
throw std::invalid_argument("unknown model");
}
}
V computational_compute(const std::string& name,const V& a){return comp::compute(name,a);}
#ifndef COMPUTATIONAL_LIBRARY
int main(int argc,char** argv){try{comp::ck(argc>=2);V a;for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);comp::ck(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}V o=computational_compute(argv[1],a);std::cout<<std::setprecision(17);for(size_t i=0;i<o.size();i++){comp::ck(std::isfinite(o[i]));if(i)std::cout<<',';std::cout<<o[i];}std::cout<<'\n';}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
#endif
