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
V pb(const V& p){V f(p.size()+1);f[0]=1;int i=0;for(double x:p){ck(x>=0&&x<=1);i++;for(int j=i;j>=0;j--)f[j]=(1-x)*f[j]+(j?x*f[j-1]:0);}return f;}
struct Survival{V t,y,d;};
Survival surv(const V& a){ck(!a.empty());int n=integer(a[0],1,200);ck(a.size()==1+2u*n);std::vector<int> ix(n);std::iota(ix.begin(),ix.end(),0);for(int i=0;i<n;i++){ck(a[1+i]>=0);integer(a[1+n+i],0,1);}std::sort(ix.begin(),ix.end(),[&](int i,int j){return a[1+i]<a[1+j];});Survival o;double Y=n;for(int i=0;i<n;){int j=i;double d=0,t=a[1+ix[i]];while(j<n&&a[1+ix[j]]==t)d+=a[1+n+ix[j++]];o.t.push_back(t);o.y.push_back(Y);o.d.push_back(d);Y-=j-i;i=j;}return o;}
double Phi(double x){return .5*std::erfc(-x/std::sqrt(2.));}
std::vector<int> ranks2(const V& v){int n=int(v.size());std::vector<int> idx(n),r(n);std::iota(idx.begin(),idx.end(),0);std::sort(idx.begin(),idx.end(),[&](int i,int j){return v[i]<v[j];});for(int i=0;i<n;){int j=i+1;while(j<n&&v[idx[j]]==v[idx[i]])j++;for(int k=i;k<j;k++)r[idx[k]]=i+1+j;i=j;}return r;}
bool leap(int y){return y%4==0&&(y%100!=0||y%400==0);}
int ordinal(int y,int m,int d){int days[]={31,28+(leap(y)?1:0),31,30,31,30,31,31,30,31,30,31};ck(m>=1&&m<=12&&d>=1&&d<=days[m-1]);int z=0;for(int i=1900;i<y;i++)z+=365+leap(i);for(int i=1;i<m;i++)z+=days[i-1];return z+d-1;}
V bond(const V& a){ck(a.size()==6);double F=a[0],c=a[1],A=a[4],y=a[5];int m=integer(a[2],1,12),n=integer(a[3],1,120);ck(F>0&&c>=0&&c<=.2&&(m==1||m==2||m==4||m==12)&&A>=0&&A<1&&y>=-.2&&y<=.5);double z=1+y/m,P=0,d=0,e=0;for(int j=1;j<=n;j++){double k=j-A,v=(F*c/m+(j==n?F:0))*std::pow(z,-k);P+=v;d-=k*v/(m*z);e+=k*(k+1)*v/(m*m*z*z);}return {P,d,e};}
struct Kal{V m,p,u,v,j;};
Kal kal(const V& a){ck(a.size()>=6);int n=integer(a[0],1,30);ck(a.size()==6+2u*n);double f=a[1],q=a[2],r=a[3],m=a[4],p=a[5];ck(std::abs(f)<=1&&q>=.01&&q<=10&&r>=.01&&r<=10&&p>=.01&&p<=10);Kal s;V mp,pp;for(int i=0;i<n;i++){if(i){m*=f;p=f*f*p+q;}mp.push_back(m);pp.push_back(p);if(integer(a[6+n+i],0,1)){double K=p/(p+r);m+=K*(a[6+i]-m);p=p*r/(p+r);}s.m.push_back(m);s.p.push_back(p);}s.u=s.m;s.v=s.p;s.j.resize(n-1);for(int i=n-2;i>=0;i--){double J=s.p[i]*f/pp[i+1];s.j[i]=J;s.u[i]+=J*(s.u[i+1]-mp[i+1]);s.v[i]+=J*J*(s.v[i+1]-pp[i+1]);}return s;}
struct HMM{double L;V f,s,x;};
HMM hmm(const V& a){ck(a.size()>=6);int n=integer(a[0],1,12);ck(a.size()==6u+n);for(int i=1;i<=5;i++)ck(a[i]>0&&a[i]<1);double P[2][2]={{a[2],1-a[2]},{a[3],1-a[3]}};auto e=[&](int j,int t){int y=integer(a[6+t],-1,1);return y<0?1.:y?a[4+j]:1-a[4+j];};V f(2*n),b(2*n,1);HMM h{0,{},{},{}};double z=0;for(int t=0;t<n;t++){for(int j=0;j<2;j++)f[2*t+j]=e(j,t)*(t?f[2*t-2]*P[0][j]+f[2*t-1]*P[1][j]:j?a[1]:1-a[1]);z=f[2*t]+f[2*t+1];h.L+=std::log(z);f[2*t]/=z;f[2*t+1]/=z;h.f.push_back(f[2*t+1]);}for(int t=n-2;t>=0;t--){for(int i=0;i<2;i++)b[2*t+i]=P[i][0]*e(0,t+1)*b[2*t+2]+P[i][1]*e(1,t+1)*b[2*t+3];z=b[2*t]+b[2*t+1];b[2*t]/=z;b[2*t+1]/=z;}for(int t=0;t<n;t++){double u=f[2*t]*b[2*t],v=f[2*t+1]*b[2*t+1];h.s.push_back(v/(u+v));if(t<n-1){V x;for(int i=0;i<2;i++)for(int j=0;j<2;j++)x.push_back(f[2*t+i]*P[i][j]*e(j,t+1)*b[2*t+2+j]);z=sum(x);for(double q:x)h.x.push_back(q/z);}}return h;}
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
if(name=="finite-control-variate"){
int n=integer(a[0],2,100);ck(a.size()==1+3u*n);V p(a.begin()+1,a.begin()+1+n),x(a.begin()+1+n,a.begin()+1+2*n),y(a.begin()+1+2*n,a.end());pmf(p);double m=dot(p,x),v=dot(p,y),A=0,B=0,C=0;for(int i=0;i<n;i++){A+=p[i]*sq(x[i]-m);B+=p[i]*sq(y[i]-v);C+=p[i]*(x[i]-m)*(y[i]-v);}ck(B>1e-12);double q=C/B,W=0;for(int i=0;i<n;i++)W+=p[i]*sq(x[i]-m-q*(y[i]-v));return {m,A,q,W,A-W};
}
if(name=="finite-antithetic-efficiency"){
int n=integer(a[0],2,100);ck(a.size()==1u+n);V x(a.begin()+1,a.end());double m=sum(x)/n,v=0,c=0,w=0;for(int i=0;i<n;i++){v+=sq(x[i]-m)/n;c+=(x[i]-m)*(x[n-1-i]-m)/n;w+=sq((x[i]+x[n-1-i])/2-m)/n;}return {m,v,c,w,v/2,v/2-w};
}
if(name=="finite-importance-proposal"){
int n=integer(a[0],1,100);ck(a.size()==1+3u*n);V p(a.begin()+1,a.begin()+1+n),q(a.begin()+1+n,a.begin()+1+2*n),f(a.begin()+1+2*n,a.end());pmf(p);pmf(q);double m=dot(p,f),v=0,w=0,z=0,e=0;for(int i=0;i<n;i++){ck(q[i]>0);double r=p[i]/q[i];v+=p[i]*sq(f[i]-m);w+=q[i]*sq(r*f[i]-m);z+=p[i]*std::abs(f[i]);e+=q[i]*r*r;}return {m,v,w,std::max(0.,z*z-m*m),e,1/e};
}
if(name=="stratified-mc-variance"){
int H=integer(a[0],2,20);ck(a.size()==1+4u*H);V w(a.begin()+1,a.begin()+1+H),m(a.begin()+1+H,a.begin()+1+2*H);pmf(w);double M=dot(w,m),v=0,b=0,s=0,c=0,N=0;for(int i=0;i<H;i++){double u=a[1+2*H+i],n=integer(a[1+3*H+i],1,10000);ck(w[i]>0&&u>0);v+=w[i]*u;b+=w[i]*sq(m[i]-M);s+=w[i]*w[i]*u/n;c+=w[i]*std::sqrt(u);N+=n;}return {M,v,b,(v+b)/N,s,(v+b)/N-s,c*c/N};
}
if(name=="heterogeneous-default-count"){
int n=integer(a[0],1,16);ck(a.size()==1u+n);V p(a.begin()+1,a.end()),f=pb(p);double m=0,v=0;for(double x:p){m+=x;v+=x*(1-x);}return pack(f,{m,v,sum(f)});
}
if(name=="default-tail-attribution"){
ck(a.size()>=2);int n=integer(a[0],1,16),k=integer(a[1],1,n);ck(a.size()==2u+n);V p(a.begin()+2,a.end());for(double x:p)ck(x>0&&x<1);auto f=pb(p);double q=std::accumulate(f.begin()+k,f.end(),0.);ck(q>1e-14);V x;for(int i=0;i<n;i++){V r=p;r.erase(r.begin()+i);auto g=pb(r);x.push_back(p[i]*std::accumulate(g.begin()+k-1,g.end(),0.)/q);}double M=0;for(int i=k;i<=n;i++)M+=i*f[i]/q;return pack(pack(V{q},x),{M,sum(p)});
}
if(name=="beta-binomial-default-mixture"){
ck(a.size()==3);int n=integer(a[0],1,100);double u=a[1],v=a[2];ck(u>=.2&&u<=100&&v>=.2&&v<=100);V f(n+1);f[0]=std::exp(std::lgamma(v+n)-std::lgamma(v)+std::lgamma(u+v)-std::lgamma(u+v+n));for(int i=0;i<n;i++)f[i+1]=f[i]*(n-i)/(i+1)*(u+i)/(v+n-i-1);double z=sum(f);for(double& x:f)x/=z;double p=u/(u+v),r=1/(u+v+1),w=n*p*(1-p);return pack(f,{n*p,w*(1+(n-1)*r),w,r,sum(f)});
}
if(name=="two-regime-default-count"){
ck(a.size()>=3);int n=integer(a[0],1,12),k=integer(a[1],1,n);double w=a[2];ck(w>=0&&w<=1&&a.size()==3+2u*n);V p(a.begin()+3,a.begin()+3+n),q(a.begin()+3+n,a.end()),r(n);auto f=pb(p),g=pb(q);for(int i=0;i<n;i++)r[i]=w*p[i]+(1-w)*q[i];auto h=pb(r);V z(n+1);double T=0,U=0,M=sum(r),V=0,W=0;for(int i=0;i<=n;i++){z[i]=w*f[i]+(1-w)*g[i];V+=z[i]*sq(i-M);W+=h[i]*sq(i-M);if(i>=k){T+=z[i];U+=h[i];}}return pack(pack(z,h),{T,U,M,V,W,w*(1-w)*sq(sum(p)-sum(q))});
}
if(name=="kaplan-meier-greenwood"){
auto v=surv(a);double s=1,z=0;V S,W;for(size_t i=0;i<v.t.size();i++){double Y=v.y[i],d=v.d[i];s*=1-d/Y;if(d<Y)z+=d/(Y*(Y-d));S.push_back(s);W.push_back(s==0?0:s*s*z);}return pack(pack(pack(pack(pack(V{double(v.t.size())},v.t),v.y),v.d),S),W);
}
if(name=="nelson-aalen-hazard"){
auto v=surv(a);double h=0,z=0,s=1;V H,W,E,S;for(size_t i=0;i<v.t.size();i++){h+=v.d[i]/v.y[i];z+=v.d[i]/sq(v.y[i]);s*=1-v.d[i]/v.y[i];H.push_back(h);W.push_back(z);E.push_back(std::exp(-h));S.push_back(s);}return pack(pack(pack(pack(pack(V{double(v.t.size())},v.t),H),W),E),S);
}
if(name=="restricted-mean-survival"){
ck(a.size()>=2);V b(a.begin()+1,a.end());auto v=surv(b);double T=a[0],last=0,s=1,h=0,M=0,N=0;ck(T>=0&&T<=v.t.back());for(size_t i=0;i<v.t.size();i++){double t=v.t[i];if(t>T)break;M+=(t-last)*s;N+=(t-last)*std::exp(-h);s*=1-v.d[i]/v.y[i];h+=v.d[i]/v.y[i];last=t;}M+=(T-last)*s;N+=(T-last)*std::exp(-h);return {M,N,s,std::exp(-h)};
}
if(name=="two-sample-logrank"){
int n=integer(a[0],2,200);ck(a.size()==1+3u*n);std::vector<int> ix(n);std::iota(ix.begin(),ix.end(),0);double Y=n,Y1=0,O=0,E=0,V=0;for(int i=0;i<n;i++){ck(a[1+i]>=0);integer(a[1+n+i],0,1);Y1+=integer(a[1+2*n+i],0,1);}ck(Y1>0&&Y1<n);std::sort(ix.begin(),ix.end(),[&](int i,int j){return a[1+i]<a[1+j];});for(int i=0;i<n;){int j=i;double d=0,d1=0,c1=0;while(j<n&&a[1+ix[j]]==a[1+ix[i]]){int z=ix[j++];double e=a[1+n+z],g=a[1+2*n+z];d+=e;d1+=e*g;c1+=g;}O+=d1;E+=Y1*d/Y;if(Y>1)V+=Y1*(Y-Y1)*d*(Y-d)/(Y*Y*(Y-1));Y-=j-i;Y1-=c1;i=j;}ck(V>1e-12);return {O,E,O-E,V,sq(O-E)/V};
}
if(name=="bridge-crossing-probability"){
ck(a.size()==4);double x=a[0],y=a[1],s=a[2],t=a[3];ck(std::abs(x)<=3&&std::abs(y)<=3&&s>=.05&&s<=2&&t>=.01&&t<=5);double z=x>0&&y>0?-2*x*y/(s*s*t):0;return {std::exp(z),-std::expm1(z),z};
}
if(name=="bridge-path-payoff"){
ck(a.size()>=5);int n=integer(a[0],1,200);double s=a[1],T=a[2],D=a[3],K=a[4];ck(s>=.05&&s<=2&&T>=.01&&T<=5&&D>0&&D<=1&&K>=0&&a.size()==6u+n);double p=1,disc=1;for(int i=0;i<=n;i++){ck(std::abs(a[5+i])<=3);if(a[5+i]<=0)disc=0;}if(disc)for(int i=0;i<n;i++)p*= -std::expm1(-2*a[5+i]*a[6+i]*n/(s*s*T));else p=0;double v=D*std::max(0.,std::exp(a[5+n])-K);return {disc,p,v,v*p,v*(1-p),v*(disc-p)};
}
if(name=="drifted-first-passage"){
ck(a.size()==4);double x=a[0],m=a[1],s=a[2],T=a[3];ck(x>0&&x<=2&&std::abs(m)<=.3&&s>=.15&&s<=1&&T>=.1&&T<=3);double v=s*std::sqrt(T),p=Phi((x+m*T)/v),q=std::exp(-2*m*x/(s*s))*Phi((-x+m*T)/v),S=std::clamp(p-q,0.,1.);return {S,1-S,p,p-S};
}
if(name=="down-out-call-reflection"){
ck(a.size()==6);double x=a[0],K=a[1],r=a[2],q=a[3],s=a[4],T=a[5];ck(x>0&&x<=1&&K>=1&&K<=3&&r>=0&&r<=.1&&q>=0&&q<=.1&&s>=.15&&s<=1&&T>=.1&&T<=2);double m=r-q-s*s/2,v=s*std::sqrt(T),z=std::log(K),D=std::exp(-r*T);auto J=[&](double u){return std::exp(u+v*v/2)*Phi((u+v*v-z)/v)-K*Phi((u-z)/v);};double C=std::max(0.,D*J(x+m*T)),O=std::clamp(C-D*std::exp(-2*m*x/(s*s))*J(-x+m*T),0.,C);return {C,O,C-O,C-O-(C-O)};
}
if(name=="lot-selection-knapsack"){
ck(a.size()>=2);int n=integer(a[0],1,16),B=integer(a[1],0,400);ck(a.size()==2+2u*n);V v(B+1,-1e100);std::vector<unsigned> mask(B+1);v[0]=0;for(int i=0;i<n;i++){int c=integer(a[2+i],1,100),r=integer(a[2+n+i],-100,100);for(int j=B;j>=c;j--)if(v[j-c]>-1e90){double z=v[j-c]+r;unsigned m=mask[j-c]|(1u<<i);if(z>v[j]||(z==v[j]&&m<mask[j])){v[j]=z;mask[j]=m;}}}int b=0;for(int j=1;j<=B;j++)if(v[j]>v[b])b=j;V o{v[b],double(b)};for(int i=0;i<n;i++)o.push_back((mask[b]>>i)&1);return o;
}
if(name=="separable-integer-lots"){
ck(a.size()>=2);int n=integer(a[0],1,8),L=integer(a[1],0,48);ck(a.size()==2+3u*n);V u(n),y(n),w(n),x(n);for(int i=0;i<n;i++){u[i]=integer(a[2+i],0,6);y[i]=a[2+n+i];ck(std::abs(y[i])<=20&&2*y[i]==std::floor(2*y[i]));w[i]=integer(a[2+2*n+i],1,20);}ck(L<=sum(u));for(int j=0;j<L;j++){int k=-1;double b=1e100;for(int i=0;i<n;i++)if(x[i]<u[i]){double c=w[i]*(2*x[i]+1-2*y[i]);if(c<b){b=c;k=i;}}x[k]++;}double z=0;for(int i=0;i<n;i++)z+=w[i]*sq(x[i]-y[i]);return pack(x,{z,sum(x)-L});
}
if(name=="cardinality-trade-tracking"){
ck(a.size()>=3);int n=integer(a[0],1,7),B=integer(a[1],0,21),K=integer(a[2],0,n);ck(a.size()==3+2u*n);V y(n),u(n);for(int i=0;i<n;i++){y[i]=integer(a[3+i],-6,6);u[i]=integer(a[3+n+i],0,3);}int W=K+1,N=(B+1)*W;V dp(N,1e100);std::vector<unsigned> code(N);dp[0]=0;for(int i=0;i<n;i++){V nd(N,1e100);std::vector<unsigned> nc(N);for(int b=0;b<=B;b++)for(int k=0;k<=K;k++)if(dp[b*W+k]<1e90)for(int q=0;q<=u[i]&&b+q<=B&&k+(q>0)<=K;q++){int j=(b+q)*W+k+(q>0);double v=dp[b*W+k]+sq(q-std::abs(y[i]));unsigned z=4*code[b*W+k]+q;if(v<nd[j]||(v==nd[j]&&z<nc[j])){nd[j]=v;nc[j]=z;}}dp=nd;code=nc;}int j=0;for(int i=1;i<N;i++)if(dp[i]<dp[j])j=i;V x(n);unsigned z=code[j];for(int i=n-1;i>=0;i--){x[i]=std::copysign(double(z%4),y[i]);z/=4;}return pack(V{dp[j],double(j/W),double(j%W)},x);
}
if(name=="capacity-one-assignment"){
int n=integer(a[0],1,8);ck(a.size()==1u+n*n);V c(a.begin()+1,a.end());for(double z:c)integer(z,-100,100);int N=1<<n;V dp(N,1e100);dp[N-1]=0;for(int m=N-2;m>=0;m--){int k=0;for(int j=0;j<n;j++)k+=(m>>j)&1;for(int j=0;j<n;j++)if(!(m&(1<<j)))dp[m]=std::min(dp[m],c[k*n+j]+dp[m|(1<<j)]);}V x;int m=0;double L=0;for(int i=0;i<n;i++){L+=*std::min_element(c.begin()+i*n,c.begin()+(i+1)*n);for(int j=0;j<n;j++)if(!(m&(1<<j))&&dp[m]==c[i*n+j]+dp[m|(1<<j)]){x.push_back(j);m|=1<<j;break;}}return pack(pack(V{dp[0]},x),{L,dp[0]-L});
}
if(name=="hedge-static-regret"){
ck(a.size()>=3);int m=integer(a[0],2,20),T=integer(a[1],1,200);double e=a[2];ck(e>=.01&&e<=5&&a.size()==3u+m*T);V w(m,1./m),L(m);double v=0;for(int t=0;t<T;t++){double z=0;for(int j=0;j<m;j++){double x=a[3+t*m+j];ck(x>=0&&x<=1);v+=w[j]*x;L[j]+=x;w[j]*=std::exp(-e*x);z+=w[j];}for(double& x:w)x/=z;}double b=*std::min_element(L.begin(),L.end());return pack(V{v,b,v-b,std::log(m)/e+e*T/8},w);
}
if(name=="fixed-share-path-mixture"){
ck(a.size()>=4);int m=integer(a[0],2,4),T=integer(a[1],1,7);double e=a[2],al=a[3];ck(e>=.1&&e<=3&&al>=.01&&al<=.9&&a.size()==4u+m*T);V w(m,1./m),L(m),p(m,std::log(m)/e);double totalLoss=0,Z=0;for(int t=0;t<T;t++){double z=0;for(int j=0;j<m;j++){double x=a[4+t*m+j];ck(x>=0&&x<=1);totalLoss+=w[j]*x;L[j]+=x;p[j]+=x;w[j]*=std::exp(-e*x);z+=w[j];}Z-=std::log(z)/e;for(double& x:w)x=(1-al)*x/z+al/m;if(t<T-1){V nd(m,1e100);for(int j=0;j<m;j++)for(int i=0;i<m;i++)nd[j]=std::min(nd[j],p[i]-std::log((i==j?1-al:0)+al/m)/e);p=nd;}}double best=*std::min_element(p.begin(),p.end());return pack(V{totalLoss,Z,best,best-Z,*std::min_element(L.begin(),L.end())},w);
}
if(name=="specialist-logloss"){
ck(a.size()>=2);int m=integer(a[0],2,20),T=integer(a[1],1,100);ck(a.size()==2u+T+T*m);V w(m,1./m),r(m);double L=0;for(int t=0;t<T;t++){int y=integer(a[2+t],0,1);double p=0,z=0;for(int j=0;j<m;j++){double q=a[2+T+t*m+j];ck(q==-1||(q>=.01&&q<=.99));if(q!=-1){p+=w[j]*(y?q:1-q);z+=w[j];}}ck(z>0);p/=z;L-=std::log(p);for(int j=0;j<m;j++){double q=a[2+T+t*m+j];if(q!=-1){double s=(y?q:1-q)/p;w[j]*=s;r[j]+=std::log(s);}}}double z=0;for(double v:r)z=std::max(z,v-std::log(m));return pack(pack(pack(V{L},r),w),{z});
}
if(name=="expert-account-wealth"){
ck(a.size()>=2);int m=integer(a[0],2,20),T=integer(a[1],1,100);ck(a.size()==2u+m*T);V w(m,1./m),x(m,1);double W=1;for(int t=0;t<T;t++){double z=0;for(int j=0;j<m;j++){double r=a[2+t*m+j];ck(r>=.5&&r<=1.5);w[j]*=r;x[j]*=r;z+=w[j];}W*=z;for(double& q:w)q/=z;}double A=sum(x)/m,b=*std::max_element(x.begin(),x.end());return pack(pack(V{W},x),{std::log(b/W),std::log(m),W/A-1});
}
if(name=="exact-signed-rank"){
int n=integer(a[0],1,18);ck(a.size()==1u+n);V d;for(int i=0;i<n;i++)if(a[1+i]!=0)d.push_back(a[1+i]);ck(!d.empty());V v;for(double x:d)v.push_back(std::abs(x));auto r=ranks2(v);int R=0,W=0;double V=0;for(size_t i=0;i<r.size();i++){R+=r[i];if(d[i]>0)W+=r[i];V+=sq(r[i])/16;}std::vector<long long> f(R+1);f[0]=1;int s=0;for(int q:r){for(int j=s;j>=0;j--)f[j+q]+=f[j];s+=q;}double p=0;for(int j=0;j<=R;j++)if(std::abs(2*j-R)>=std::abs(2*W-R))p+=f[j];return {double(d.size()),W/2.,R/4.,p/std::pow(2.,d.size()),V};
}
if(name=="exact-rank-sum"){
ck(a.size()>=2);int n=integer(a[0],1,17),m=integer(a[1],1,18-n),N=n+m;ck(a.size()==2u+N);V x(a.begin()+2,a.end());auto r=ranks2(x);int R=0,W=0;double V=0;for(int i=0;i<N;i++){R+=r[i];if(i<n)W+=r[i];V+=sq(r[i]/2.-(N+1)/2.);}std::vector<std::vector<long long>> f(n+1,std::vector<long long>(R+1));f[0][0]=1;int s=0,k=0;for(int q:r){k++;for(int j=std::min(k,n);j>=1;j--)for(int z=0;z<=s;z++)f[j][z+q]+=f[j-1][z];s+=q;}double p=0,total=0;int center=n*(N+1);for(int z=0;z<=R;z++){total+=f[n][z];if(std::abs(z-center)>=std::abs(W-center))p+=f[n][z];}double U=(W-n*(n+1))/2.;return {U,U/(n*m),p/total,double(n)*m/(N*(N-1))*V};
}
if(name=="kendall-tau-b-ledger"){
int n=integer(a[0],2,200);ck(a.size()==1+2u*n);double C=0,D=0,X=0,Y=0,Z=0;for(int i=0;i<n;i++)for(int j=0;j<i;j++){double x=a[1+i]-a[1+j],y=a[1+n+i]-a[1+n+j];if(x==0&&y==0)Z++;else if(x==0)X++;else if(y==0)Y++;else if((x>0)==(y>0))C++;else D++;}double q=std::sqrt((C+D+X)*(C+D+Y));return {C,D,X,Y,Z,q?(C-D)/q:0};
}
if(name=="spearman-permutation-exact"){
int n=integer(a[0],3,8);ck(a.size()==1+2u*n);auto x=ranks2(V(a.begin()+1,a.begin()+1+n)),y=ranks2(V(a.begin()+1+n,a.end()));int A=0,B=0,C=0;for(int i=0;i<n;i++){x[i]-=n+1;y[i]-=n+1;A+=x[i]*x[i];B+=y[i]*y[i];C+=x[i]*y[i];}ck(A>0&&B>0);std::sort(y.begin(),y.end());int count=0,k=0;do{int z=0;for(int i=0;i<n;i++)z+=x[i]*y[i];count++;k+=std::abs(z)>=std::abs(C);}while(std::next_permutation(y.begin(),y.end()));return {C/std::sqrt(double(A)*B),double(k)/count,double(count)};
}
if(name=="contract-daycount-fractions"){
ck(a.size()==6);int y=integer(a[0],1900,2100),m=integer(a[1],1,12),d=integer(a[2],1,31),Y=integer(a[3],1900,2100),M=integer(a[4],1,12),D=integer(a[5],1,31);int l=ordinal(y,m,d),u=ordinal(Y,M,D);ck(l<=u);double v=0;for(int k=y;k<=Y;k++){int p=std::max(l,ordinal(k,1,1)),q=std::min(u,ordinal(k+1,1,1));v+=std::max(0,q-p)/(365.+leap(k));}double n=u-l;return {n,n/360,n/365,v,(360.*(Y-y)+30*(M-m)+std::min(D,30)-std::min(d,30))/360};
}
if(name=="regular-coupon-clean-dirty"){
auto b=bond(a);double P=b[0],AI=a[0]*a[1]*a[4]/a[2];return {P,AI,P-AI,-b[1]/P,b[2]/P,-b[1]*1e-4};
}
if(name=="coupon-bond-yield-inversion"){
ck(a.size()==6&&a[5]>0);V z=a;double P=a[5],l=-.2,h=.5;z[5]=l;double A=bond(z)[0];z[5]=h;double B=bond(z)[0];ck(P<=A+1e-8&&P>=B-1e-8);for(int k=0;k<100;k++){z[5]=(l+h)/2;if(bond(z)[0]>P)l=z[5];else h=z[5];}z[5]=(l+h)/2;auto q=bond(z);return {z[5],q[0],q[0]-P,-q[1]/q[0],q[2]/q[0]};
}
if(name=="coupon-bond-forward-carry"){
ck(a.size()>=5);double C=a[0],A=a[1],B=a[2],D=a[3];int n=integer(a[4],0,100);ck(C>=0&&A>=0&&B>=0&&D>0&&D<=2&&a.size()==5+2u*n);double p=0;for(int i=0;i<n;i++){ck(a[5+i]>=0&&a[5+n+i]>0&&a[5+n+i]<=2);p+=a[5+i]*a[5+n+i];}double S=C+A;ck(S>=p);double F=(S-p)/D;return {S,p,F,F-B,S/D,p/D,S/D-p/D-F};
}
if(name=="design-information-metrics"){
ck(a.size()>=1);int n=integer(a[0],2,100);ck(a.size()==3+2u*n);V w(a.begin()+1+n,a.begin()+1+2*n);pmf(w);double s=0,t=0;for(int i=0;i<n;i++){s+=w[i]*a[i+1];t+=w[i]*sq(a[i+1]);}double d=t-s*s;ck(d>1e-12);double c=a[1+2*n],e=a[2+2*n],q=0,r=0;for(int i=0;i<n;i++){double v=(t-2*s*a[i+1]+sq(a[i+1]))/d;q=std::max(q,v);r+=w[i]*v;}return {d,(1+t)/d,2*d/(1+t+std::hypot(1-t,2*s)),(t*c*c-2*s*c*e+e*e)/d,q,r};
}
if(name=="endpoint-d-optimal-design"){
ck(a.size()==4);int n=integer(a[0],2,200);double l=a[1],h=a[2],q=a[3];ck(l<h&&q>0&&q<1);double m=q*l+(1-q)*h,d=q*(1-q)*sq(h-l),opt=sq(h-l)/4,v=0,z=0;for(int i=0;i<n;i++){double x=l+(h-l)*i/(n-1);v=std::max(v,1+sq(x-m)/d);z=std::max(z,1+sq(x-(l+h)/2)/opt);}return {d,opt,std::sqrt(d/opt),v,z,opt-d};
}
if(name=="integer-endpoint-design"){
ck(a.size()==3);int n=integer(a[0],2,200);double l=a[1],h=a[2];ck(l<h);int k=0;double best=-1;for(int j=0;j<=n;j++){double d=double(j)*(n-j)/sq(n)*sq(h-l);if(d>best){best=d;k=j;}}double o=sq(h-l)/4;return {double(k),double(n-k),best,o,std::sqrt(best/o)};
}
if(name=="rank-one-information-update"){
ck(a.size()==7);double A=a[0],B=a[1],C=a[2],x=a[3],w=a[4],c=a[5],e=a[6],d=A*C-B*B;ck(A>0&&d>1e-12&&w>=0);double v=(C*c*c-2*B*c*e+A*e*e)/d,h=(C-2*B*x+A*x*x)/d,z=(c*(C-B*x)+e*(A*x-B))/d;double F=A+w,G=B+w*x,H=C+w*x*x,D=F*H-G*G,u=(H*c*c-2*G*c*e+F*e*e)/D;return {d,D,v,u,v-u,w*z*z/(1+w*h)};
}
if(name=="clopper-pearson-interval"){
ck(a.size()==3);int n=integer(a[0],1,200),k=integer(a[1],0,n);double al=a[2];ck(al>0&&al<1);double L=0,U=1;if(k){double l=0,h=1;for(int j=0;j<70;j++){double m=(l+h)/2;V f=pb(V(n,m));double z=std::accumulate(f.begin()+k,f.end(),0.);if(z<al/2)l=m;else h=m;}L=(l+h)/2;}if(k<n){double l=0,h=1;for(int j=0;j<70;j++){double m=(l+h)/2;V f=pb(V(n,m));double z=std::accumulate(f.begin(),f.begin()+k+1,0.);if(z>al/2)l=m;else h=m;}U=(l+h)/2;}return {double(k)/n,L,U,U-L};
}
if(name=="fisher-conditional-test"){
ck(a.size()==4);int A=integer(a[0],0,200),B=integer(a[1],0,200),C=integer(a[2],0,200),D=integer(a[3],0,200),n=A+B+C+D,r=A+B,c=A+C;ck(n>0&&n<=200);auto lc=[](int n,int k){return std::lgamma(n+1.)-std::lgamma(k+1.)-std::lgamma(n-k+1.);};auto p=[&](int j){return std::exp(lc(c,j)+lc(n-c,r-j)-lc(n,r));};double o=p(A),l=0,h=0,t=0;for(int j=std::max(0,r+c-n);j<=std::min(r,c);j++){double z=p(j);if(j<=A)l+=z;if(j>=A)h+=z;if(z<=o*(1+1e-10))t+=z;}return {o,std::min(1.,l),std::min(1.,h),std::min(1.,t),double(r)*c/n};
}
if(name=="mcnemar-exact-pairs"){
ck(a.size()==2);int b=integer(a[0],0,100),c=integer(a[1],0,100),n=b+c;if(!n)return {0,0,1,0};V f=pb(V(n,.5));double p=2*std::accumulate(f.begin(),f.begin()+std::min(b,c)+1,0.);return {double(n),double(b-c),std::min(1.,p),sq(std::max(0,std::abs(b-c)-1))/n};
}
if(name=="multiple-testing-adjustments"){
ck(a.size()>=1);int n=integer(a[0],1,200);ck(a.size()==1u+n);std::vector<int> ix(n);std::iota(ix.begin(),ix.end(),0);for(int i=0;i<n;i++)ck(a[1+i]>=0&&a[1+i]<=1);std::stable_sort(ix.begin(),ix.end(),[&](int i,int j){return a[i+1]<a[j+1];});V h(n),b(n),y(n);double z=0,H=0;for(int i=0;i<n;i++){H+=1./(i+1);z=std::max(z,(n-i)*a[1+ix[i]]);h[ix[i]]=std::min(1.,z);}z=1;for(int i=n-1;i>=0;i--){z=std::min(z,n*a[1+ix[i]]/(i+1));b[ix[i]]=z;y[ix[i]]=std::min(1.,H*z);}return pack(pack(h,b),y);
}
if(name=="depth-sweep-ledger"){
ck(a.size()>=3);int n=integer(a[0],1,100);double Q=a[1],L=a[2];ck(Q>=0&&L>=0&&a.size()==3+2u*n);V x(n);double b=Q,C=0;for(int i=0;i<n;i++){double p=a[3+i],v=a[3+n+i];ck(p>0&&v>=0&&(i==0||p>a[2+i]));if(p<=L){x[i]=std::min(b,v);b-=x[i];C+=p*x[i];}}double z=Q-b;return pack(x,{z,b,C,z?C/z:0,C-z*a[3]});
}
if(name=="fifo-queue-event-ledger"){
ck(a.size()>=4);int n=integer(a[0],1,100),A=integer(a[1],0,100),O=integer(a[2],0,100),B=integer(a[3],0,100);ck(a.size()==4+2u*n);int F=0;V v;for(int i=0;i<n;i++){int t=integer(a[4+2*i],0,3),q=integer(a[5+2*i],0,100),r=0;if(t==0)B+=q;else if(t==1){ck(q<=A);A-=q;}else if(t==2){ck(q<=B);B-=q;}else{int z=std::min(A,q);A-=z;q-=z;z=std::min(O,q);O-=z;F+=z;q-=z;z=std::min(B,q);B-=z;r=q-z;}v.insert(v.end(),{double(A),double(O),double(B),double(F),double(r)});}return v;
}
if(name=="fee-adjusted-venue-routing"){
ck(a.size()>=2);int n=integer(a[0],1,8),Q=integer(a[1],0,40);ck(a.size()==2+3u*n);std::vector<int> ix(n);std::iota(ix.begin(),ix.end(),0);V x(n);for(int i=0;i<n;i++){ck(a[2+i]>0&&a[2+i]+a[2+n+i]>0);integer(a[2+2*n+i],0,6);}std::stable_sort(ix.begin(),ix.end(),[&](int i,int j){return a[2+i]+a[2+n+i]<a[2+j]+a[2+n+j];});int r=Q;double p=0,f=0;for(int i:ix){int q=std::min(r,int(a[2+2*n+i]));x[i]=q;r-=q;p+=q*a[2+i];f+=q*a[2+n+i];}return pack(x,{double(Q-r),double(r),p+f,p,f});
}
if(name=="fifo-prorata-allocation"){
ck(a.size()>=2);int n=integer(a[0],1,50),Q=integer(a[1],0,100);ck(a.size()==2u+n);std::vector<int> v(n),r(n),ix(n);std::iota(ix.begin(),ix.end(),0);int S=0;for(int i=0;i<n;i++){v[i]=integer(a[2+i],0,100);S+=v[i];}int T=std::min(Q,S),l=T,k=T;V x(n),y(n);for(int i=0;i<n;i++){x[i]=std::min(l,v[i]);l-=x[i];if(S){y[i]=T*v[i]/S;r[i]=T*v[i]%S;k-=int(y[i]);}}std::stable_sort(ix.begin(),ix.end(),[&](int i,int j){return r[i]>r[j];});for(int i=0;i<k;i++)y[ix[i]]++;double d=0;for(int i=0;i<n;i++)d+=std::abs(x[i]-y[i]);return pack(pack(x,y),{double(T),double(Q-T),d});
}
if(name=="scalar-rts-batch-posterior"){
auto s=kal(a);return pack(pack(pack(s.m,s.p),s.u),s.v);
}
if(name=="smoothed-transition-moments"){
auto s=kal(a);int n=int(a[0]);ck(n>=2);double f=a[1],z=0,w=0;V c,e;for(int i=0;i<n-1;i++){double u=s.j[i]*s.v[i+1],v=sq(s.u[i+1]-f*s.u[i])+s.v[i+1]+f*f*s.v[i]-2*f*u;c.push_back(u);e.push_back(v);z+=v;}for(int i=0;i<n;i++)if(a[6+n+i])w+=sq(a[6+i]-s.u[i])+s.v[i];return pack(pack(c,e),{z,w});
}
if(name=="binary-hmm-forward-backward"){
auto h=hmm(a);return pack(pack(pack(V{h.L},h.f),h.s),h.x);
}
if(name=="hmm-viterbi-posterior"){
auto h=hmm(a);int n=int(a[0]);double p=a[1],P[2][2]={{a[2],1-a[2]},{a[3],1-a[3]}};auto e=[&](int j,int t){double y=a[6+t],v=a[4+j];return y<0?1.:y?v:1-v;};V d{std::log((1-p)*e(0,0)),std::log(p*e(1,0))};std::vector<unsigned> c{0,1};for(int t=1;t<n;t++){V v(2);std::vector<unsigned>b(2);for(int j=0;j<2;j++){double x=d[0]+std::log(P[0][j]),y=d[1]+std::log(P[1][j]);int i=y>x+1e-12?1:x>y+1e-12?0:c[0]<=c[1]?0:1;v[j]=d[i]+std::log(P[i][j])+std::log(e(j,t));b[j]=2*c[i]+j;}d=v;c=b;}int k=d[1]>d[0]+1e-12?1:d[0]>d[1]+1e-12?0:c[0]<=c[1]?0:1;V x(n),y(n);unsigned u=c[k];for(int i=n-1;i>=0;i--){x[i]=u&1;u>>=1;}double l=0,z=0;for(int i=0;i<n;i++){int j=h.s[i]>.5+1e-12?1:0;y[i]=j;z+=x[i]!=y[i];l+=std::log(e(j,i))+(i?std::log(P[int(y[i-1])][j]):std::log(j?p:1-p));}return pack(pack(x,y),{d[k],std::exp(d[k]-h.L),std::exp(l-h.L),z});
}
throw std::invalid_argument("unknown model");
}
}
V computational_compute(const std::string& name,const V& a){return comp::compute(name,a);}
#ifndef COMPUTATIONAL_LIBRARY
int main(int argc,char** argv){try{comp::ck(argc>=2);V a;for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);comp::ck(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}V o=computational_compute(argv[1],a);std::cout<<std::setprecision(17);for(size_t i=0;i<o.size();i++){comp::ck(std::isfinite(o[i]));if(i)std::cout<<',';std::cout<<o[i];}std::cout<<'\n';}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
#endif
