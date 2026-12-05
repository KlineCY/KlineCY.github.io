#include <algorithm>
#include <cmath>
#include <complex>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using V=std::vector<double>;
namespace process {
void check(bool b){if(!b)throw std::invalid_argument("outside documented domain");}
int integer(double x,int l,int r){check(x>=l&&x<=r&&x==std::floor(x));return static_cast<int>(x);}
bool prob(double x){return x>=0&&x<=1;}
void pmf(const V& p){check(!p.empty());double s=0;for(double x:p){check(prob(x));s+=x;}check(std::abs(s-1)<1e-10);}
double sq(double x){return x*x;}
double pi(){return std::acos(-1.0);}
double mean(const V& x){return std::accumulate(x.begin(),x.end(),0.0)/x.size();}
V cent(const V& x,const V& y,const V& z){
 double X=mean(x),Y=mean(y),Z=mean(z);V o(6);
 for(size_t i=0;i<x.size();i++){double a=x[i]-X,b=y[i]-Y,c=z[i]-Z;o[0]+=a*a;o[1]+=b*b;o[2]+=c*c;o[3]+=a*c;o[4]+=b*c;o[5]+=a*b;}return o;
}
V quadset(double A,double B,double C,double l,double u){
 V cuts{l,u};
 auto add=[&](double x){if(x>l&&x<u&&std::isfinite(x))cuts.push_back(x);};
 if(std::abs(A)<1e-14){if(std::abs(B)>1e-14)add(-C/B);}
 else {double d=B*B-4*A*C;if(d>=-1e-14){double s=std::sqrt(std::max(0.0,d)),q=-.5*(B+std::copysign(s,B));if(q!=0){add(q/A);add(C/q);}else add(-B/(2*A));}}
 std::sort(cuts.begin(),cuts.end());cuts.erase(std::unique(cuts.begin(),cuts.end(),[](double a,double b){return std::abs(a-b)<1e-12;}),cuts.end());
 auto f=[&](double x){return (A*x+B)*x+C;};
 std::vector<std::pair<double,double>> v;
 auto push=[&](double a,double b){if(!v.empty()&&a<=v.back().second+1e-10)v.back().second=std::max(v.back().second,b);else v.push_back({a,b});};
 for(size_t j=0;j<cuts.size();j++){if(f(cuts[j])<=1e-10)push(cuts[j],cuts[j]);if(j+1<cuts.size()&&f((cuts[j]+cuts[j+1])/2)<=0)push(cuts[j],cuts[j+1]);}
 V o{double(v.size())};for(auto p:v){o.push_back(p.first);o.push_back(p.second);}return o;
}
V eye(int n){V a(n*n);for(int i=0;i<n;i++)a[i*n+i]=1;return a;}
V matmul(const V& a,const V& b,int n){V c(n*n);for(int i=0;i<n;i++)for(int k=0;k<n;k++)for(int j=0;j<n;j++)c[i*n+j]+=a[i*n+k]*b[k*n+j];return c;}
void transition(const V& p,int n){for(int i=0;i<n;i++){V r(p.begin()+i*n,p.begin()+(i+1)*n);pmf(r);if(i==n-1)for(int j=0;j<n;j++)check(r[j]==(j==n-1?1:0));}}
V solve(V a,V b,int n){
 for(int i=0;i<n;i++){int k=i;for(int j=i+1;j<n;j++)if(std::abs(a[j*n+i])>std::abs(a[k*n+i]))k=j;check(std::abs(a[k*n+i])>1e-14);for(int j=0;j<n;j++)std::swap(a[i*n+j],a[k*n+j]);std::swap(b[i],b[k]);double p=a[i*n+i];for(int j=i;j<n;j++)a[i*n+j]/=p;b[i]/=p;for(int k2=0;k2<n;k2++)if(k2!=i){double q=a[k2*n+i];for(int j=i;j<n;j++)a[k2*n+j]-=q*a[i*n+j];b[k2]-=q*b[i];}}
 return b;
}
V compute(const std::string& name,const V& a){
    check(!a.empty());
    if(name=="poisson-exposure-scale"){
        int n=integer(a[0],1,100);check(a.size()==1+3u*n);double S=0,E=0,L=0;V e(n),k(n);for(int i=0;i<n;i++){k[i]=integer(a[1+i],0,1000);check(a[1+n+i]>0&&a[1+2*n+i]>0);e[i]=a[1+n+i]*a[1+2*n+i];E+=e[i];S+=k[i];}double t=S/E;for(int i=0;i<n;i++){double v=t*e[i];L-=v+std::lgamma(k[i]+1);if(k[i])L+=k[i]*std::log(v);}return {t,L,t*E,S,t>0?E/t:0};
    }
    if(name=="hawkes-rescaled-gaps"){
        check(a.size()>=6);double mu=a[0],al=a[1],b=a[2],h=a[3],T=a[4];int n=integer(a[5],0,200);check(a.size()==6u+n&&mu>0&&b>0&&al>=0&&al<b&&h>=0&&T>0);double t=0,C=0,L=0;V z;for(int i=0;i<=n;i++){double u=i<n?a[6+i]:T;check(u>t&&(i==n||u<T));double d=u-t,x=mu*d+h*(-std::expm1(-b*d))/b;z.push_back(x);C+=x;h*=std::exp(-b*d);if(i<n){L+=std::log(mu+h);h+=al;}t=u;}V o{C,L-C,h};o.insert(o.end(),z.begin(),z.end());return o;
    }
    if(name=="hawkes-conditional-forecast"){
        check(a.size()==5&&a[0]>0&&a[1]>=0&&a[2]>a[1]&&a[3]>=0&&a[4]>=0);double m=a[0],al=a[1],b=a[2],h=a[3],T=a[4],d=b-al,L=m*b/d,x=m+h-L;double z=-std::expm1(-d*T);return {L,L+x*std::exp(-d*T),L*T+x*z/d,m+h,(m+h)*T};
    }
    if(name=="hawkes-amplitude-information"){
        check(a.size()>=5);double m=a[0],al=a[1],b=a[2],T=a[3];int n=integer(a[4],0,200);check(a.size()==5u+n&&m>0&&al>=0&&b>al&&T>0);double h=0,last=0,B=0,L=0,g=0,j=0,u=0,v=0,w=0;for(int i=0;i<n;i++){double t=a[5+i];check(t>last&&t<T);h*=std::exp(-b*(t-last));double z=m+al*h,q=1/z;L+=std::log(z);g+=q;j+=h*q;u+=q*q;v+=h*q*q;w+=h*h*q*q;B+=-std::expm1(-b*(T-t))/b;h+=1;last=t;}return {L-m*T-al*B,g-T,j-B,u,v,w};
    }
    if(name=="borel-cluster-progeny"){
        check(a.size()==2&&a[0]>=0&&a[0]<1);double e=a[0];int K=integer(a[1],1,100);V o;double s=0;for(int k=1;k<=K;k++){double p=e==0?(k==1?1:0):std::exp(-e*k+(k-1)*std::log(e*k)-std::lgamma(k+1));o.push_back(p);s+=p;}o.push_back(std::max(0.0,1-s));o.push_back(1/(1-e));o.push_back(e/std::pow(1-e,3));return o;
    }
    if(name=="piecewise-event-compensator"){
        check(a.size()>=2);int m=integer(a[0],1,100),n=integer(a[1],0,200);check(a.size()==2+2u*m+n);V b(m+1),c(m+1);for(int j=0;j<m;j++){double d=a[2+j],v=a[2+m+j];check(d>0&&v>0);b[j+1]=b[j]+d;c[j+1]=c[j]+d*v;}int j=0;double prev=0,last=0,L=0;V z;for(int i=0;i<n;i++){double t=a[2+2*m+i];check(t>last&&t<b[m]);while(j+1<m&&t>=b[j+1])j++;double C=c[j]+(t-b[j])*a[2+m+j];z.push_back(C-prev);L+=std::log(a[2+m+j]);prev=C;last=t;}V o{c[m],L-c[m]};o.insert(o.end(),z.begin(),z.end());o.push_back(c[m]-prev);return o;
    }
    if(name=="finite-mm1k"){
        check(a.size()==3&&a[0]>0&&a[1]>0);double l=a[0],m=a[1],r=l/m;int K=integer(a[2],1,100);check(r>=.01-1e-14&&r<=100+1e-12);double z=std::log(r),b=std::max(0.0,K*z),s=0,L=0;V p(K+1);for(int j=0;j<=K;j++){p[j]=std::exp(j*z-b);s+=p[j];}for(int j=0;j<=K;j++){p[j]/=s;L+=j*p[j];}double eff=m*(1-p[0]);p.push_back(p[K]);p.push_back(eff);p.push_back(L);p.push_back(L/eff);p.push_back(eff/m);return p;
    }
    if(name=="erlang-c-wait"){
        check(a.size()==3&&a[0]>0&&a[1]>0);double l=a[0],m=a[1];int c=integer(a[2],1,100);double v=l/m,r=v/c;check(r<1);double z=1,s=1;for(int j=1;j<c;j++){z*=v/j;s+=z;}z*=v/c;double q=z/(1-r)/(s+z/(1-r)),w=q/(c*m-l);return {r,q,w,w+1/m,l*w,l*(w+1/m)};
    }
    if(name=="erlang-b-loss"){
        check(a.size()==3&&a[0]>0&&a[1]>0);double l=a[0],m=a[1],v=l/m;int c=integer(a[2],1,100);check(v<=1000);double B=1;for(int j=1;j<=c;j++)B=v*B/(j+v*B);double f=l*(1-B);return {B,f,f/m,f/(m*c),l*B};
    }
    if(name=="mg1-service-moments"){
        check(a.size()>=2&&a[0]>0);int n=integer(a[1],1,100);check(a.size()==2+2u*n);V p(a.begin()+2+n,a.end());pmf(p);double e=0,v=0;for(int i=0;i<n;i++){double x=a[2+i];check(x>0);e+=p[i]*x;v+=p[i]*x*x;}double r=a[0]*e;check(r<1);double w=a[0]*v/(2*(1-r));return {e,v,r,w,w+e,a[0]*w};
    }
    if(name=="lindley-wait-ledger"){
        int n=integer(a[0],1,200);check(a.size()==1+2u*n);V b,c,w;double last=0,idle=0,svc=0,S=0;for(int i=0;i<n;i++){double t=a[1+i],v=a[1+n+i];check(t>=0&&v>0&&(i==0||t>=a[i]));double z=std::max(t,last),q=z+v;b.push_back(z);c.push_back(q);w.push_back(z-t);idle+=z-last;svc+=v;S+=z-t;last=q;}b.insert(b.end(),c.begin(),c.end());b.insert(b.end(),w.begin(),w.end());b.insert(b.end(),{S/n,idle,svc,last});return b;
    }
    if(name=="mm1-wait-quantile"){
        check(a.size()==4&&a[0]>0&&a[1]>a[0]&&a[2]>=0&&a[3]>0&&a[3]<1);double l=a[0],m=a[1],t=a[2],q=a[3],r=l/m,d=m-l;return {r,r*std::exp(-d*t),std::max(0.0,(std::log(r)-std::log1p(-q))/d),r/d,-std::log1p(-q)/d};
    }
    if(name=="weighted-wasserstein1"){
        check(a.size()>=2);int n=integer(a[0],1,100),m=integer(a[1],1,100);check(a.size()==2+2u*(n+m));V x(a.begin()+2,a.begin()+2+n),p(a.begin()+2+n,a.begin()+2+2*n),y(a.begin()+2+2*n,a.begin()+2+2*n+m),q(a.begin()+2+2*n+m,a.end());pmf(p);pmf(q);std::vector<std::pair<double,double>>z;double A=0,B=0;for(int i=0;i<n;i++){z.push_back({x[i],p[i]});A+=x[i]*p[i];}for(int j=0;j<m;j++){z.push_back({y[j],-q[j]});B+=y[j]*q[j];}std::sort(z.begin(),z.end());double c=0,w=0,k=0,last=z[0].first;for(size_t i=0;i<z.size();){double t=z[i].first;w+=std::abs(c)*(t-last);while(i<z.size()&&z[i].first==t)c+=z[i++].second;k=std::max(k,std::abs(c));last=t;}return {w,A,B,std::abs(A-B),k};
    }
    if(name=="weighted-wasserstein2"){
        check(a.size()>=2);int n=integer(a[0],1,100),m=integer(a[1],1,100);check(a.size()==2+2u*(n+m));V p(a.begin()+2+n,a.begin()+2+2*n),q(a.begin()+2+2*n+m,a.end());pmf(p);pmf(q);std::vector<std::pair<double,double>>x,y;double A=0,B=0;for(int i=0;i<n;i++){x.push_back({a[2+i],p[i]});A+=a[2+i]*p[i];}for(int j=0;j<m;j++){y.push_back({a[2+2*n+j],q[j]});B+=a[2+2*n+j]*q[j];}std::sort(x.begin(),x.end());std::sort(y.begin(),y.end());int i=0,j=0;double r=x[0].second,s=y[0].second,w=0,v=0,T=0;while(i<n&&j<m){double z=std::min(r,s),d=std::abs(x[i].first-y[j].first);w+=z*d;v+=z*d*d;T+=z;r-=z;s-=z;if(r<=1e-15){i++;r=i<n?x[i].second:0;}if(s<=1e-15){j++;s=j<m?y[j].second:0;}}return {std::sqrt(v),v,w,std::abs(A-B),T};
    }
    if(name=="energy-distance"){
        check(a.size()>=2);int n=integer(a[0],1,100),m=integer(a[1],1,100);check(a.size()==2+2u*(n+m));V x(a.begin()+2,a.begin()+2+n),p(a.begin()+2+n,a.begin()+2+2*n),y(a.begin()+2+2*n,a.begin()+2+2*n+m),q(a.begin()+2+2*n+m,a.end());pmf(p);pmf(q);std::vector<std::pair<double,double>>z;for(int i=0;i<n;i++)z.push_back({x[i],p[i]});for(int j=0;j<m;j++)z.push_back({y[j],-q[j]});std::sort(z.begin(),z.end());double d=0,c=0,last=z[0].first;for(size_t i=0;i<z.size();){double t=z[i].first;d+=2*c*c*(t-last);while(i<z.size()&&z[i].first==t)c+=z[i++].second;last=t;}double U=0,V=0,W=0;for(int i=0;i<n;i++){for(int j=0;j<m;j++)U+=p[i]*q[j]*std::abs(x[i]-y[j]);for(int j=0;j<n;j++)V+=p[i]*p[j]*std::abs(x[i]-x[j]);}for(int i=0;i<m;i++)for(int j=0;j<m;j++)W+=q[i]*q[j]*std::abs(y[i]-y[j]);return {d,std::sqrt(d),U,V,W};
    }
    if(name=="cdf-discrepancies"){
        check(a.size()>=2);int n=integer(a[0],1,100),m=integer(a[1],1,100);check(a.size()==2+2u*(n+m));V p(a.begin()+2+n,a.begin()+2+2*n),q(a.begin()+2+2*n+m,a.end());pmf(p);pmf(q);V z;for(int i=0;i<n;i++)z.push_back(a[2+i]);for(int j=0;j<m;j++)z.push_back(a[2+2*n+j]);std::sort(z.begin(),z.end());z.erase(std::unique(z.begin(),z.end()),z.end());double F=0,G=0,K=0,H=0,L=0,where=z[0],last=z[0];for(double t:z){L+=sq(F-G)*(t-last);double u=0,v=0;for(int i=0;i<n;i++)if(a[2+i]==t)u+=p[i];for(int j=0;j<m;j++)if(a[2+2*n+j]==t)v+=q[j];F+=u;G+=v;double d=std::abs(F-G);H+=sq(d)*(u+v)/2;if(d>K+1e-12){K=d;where=t;}last=t;}return {K,H,L,where};
    }
    if(name=="quantile-barycenter"){
        check(a.size()>=2);int n=integer(a[0],1,200);double w=a[1];check(prob(w)&&a.size()==2+2u*n);V x(a.begin()+2,a.begin()+2+n),y(a.begin()+2+n,a.end()),z;std::sort(x.begin(),x.end());std::sort(y.begin(),y.end());double C=0,m=0;for(int i=0;i<n;i++){double v=w*x[i]+(1-w)*y[i];z.push_back(v);m+=v/n;C+=w*(1-w)*sq(x[i]-y[i])/n;}double V=0;for(double v:z)V+=sq(v-m)/n;z.insert(z.end(),{C,m,V});return z;
    }
    if(name=="wasserstein-robust-mean"){
        check(a.size()>=4);int n=integer(a[0],1,100);double L=a[1],U=a[2],e=a[3];check(L<=U&&e>=0&&a.size()==4+2u*n);V p(a.begin()+4+n,a.end());pmf(p);double m=0;for(int i=0;i<n;i++){check(a[4+i]>=L&&a[4+i]<=U);m+=a[4+i]*p[i];}double l=std::max(L,m-e),u=std::min(U,m+e);return {m,l,u,m-l,u-m};
    }
    if(name=="empirical-cf"){
        check(a.size()>=2);int n=integer(a[0],1,100);double t=a[1];check(a.size()==2+2u*n);V p(a.begin()+2+n,a.end());pmf(p);double R=0,I=0,m=0,v=0;for(int i=0;i<n;i++){double x=a[2+i];R+=p[i]*std::cos(t*x);I+=p[i]*std::sin(t*x);m+=p[i]*x;}for(int i=0;i<n;i++)v+=p[i]*sq(a[2+i]-m);return {R,I,std::hypot(R,I),m,v};
    }
    if(name=="lattice-inverse-cf"){
        check(a.size()>=2);int n=integer(a[0],1,100),K=integer(a[1],2,128);check(a.size()==2+2u*n);V p(a.begin()+2+n,a.end());pmf(p);std::vector<std::complex<double>>c(K);for(int i=0;i<n;i++){int x=integer(a[2+i],-1000,1000),r=(x%K+K)%K;for(int j=0;j<K;j++){double w=2*pi()*j*r/K;c[j]+=p[i]*std::complex<double>(std::cos(w),std::sin(w));}}V o;double M=0,S=0;for(int r=0;r<K;r++){std::complex<double>z=0;for(int j=0;j<K;j++){double w=-2*pi()*j*r/K;z+=c[j]*std::complex<double>(std::cos(w),std::sin(w));}z/=K;double p=std::max(0.0,z.real());o.push_back(p);S+=p;M=std::max(M,std::abs(z.imag()));}o.insert(o.end(),{S,M});return o;
    }
    if(name=="cf-independent-sum"){
        check(a.size()>=3);int n=integer(a[0],1,100),m=integer(a[1],1,100),K=integer(a[2],2,128);check(a.size()==3+2u*(n+m));V p(a.begin()+3+n,a.begin()+3+2*n),q(a.begin()+3+2*n+m,a.end());pmf(p);pmf(q);std::vector<std::complex<double>>z(K);for(int k=0;k<K;k++){std::complex<double>u=0,v=0;for(int i=0;i<n;i++){int x=integer(a[3+i],-1000,1000),r=(x%K+K)%K;double w=2*pi()*k*r/K;u+=p[i]*std::complex<double>(std::cos(w),std::sin(w));}for(int i=0;i<m;i++){int x=integer(a[3+2*n+i],-1000,1000),r=(x%K+K)%K;double w=2*pi()*k*r/K;v+=q[i]*std::complex<double>(std::cos(w),std::sin(w));}z[k]=u*v;}V o;double S=0,M=0;for(int j=0;j<K;j++){std::complex<double>u=0;for(int k=0;k<K;k++){double w=-2*pi()*k*j/K;u+=z[k]*std::complex<double>(std::cos(w),std::sin(w));}u/=K;double p0=std::max(0.0,u.real());o.push_back(p0);S+=p0;M=std::max(M,std::abs(u.imag()));}o.insert(o.end(),{S,M});return o;
    }
    if(name=="cf-compound-poisson-mod"){
        check(a.size()>=3);double l=a[0];int n=integer(a[1],1,20),K=integer(a[2],2,64);check(l>=0&&l<=10&&a.size()==3+2u*n);V p(a.begin()+3+n,a.end());pmf(p);double M=0,Vr=0;std::vector<int>x;for(int i=0;i<n;i++){int v=integer(a[3+i],0,100);x.push_back(v);M+=l*v*p[i];Vr+=l*v*v*p[i];}std::vector<std::complex<double>>z(K);for(int k=0;k<K;k++){std::complex<double>v=0;for(int i=0;i<n;i++){double w=2*pi()*k*(x[i]%K)/K;v+=p[i]*std::complex<double>(std::cos(w),std::sin(w));}z[k]=std::exp(l*(v-1.0));}V o;double S=0,I=0;for(int r=0;r<K;r++){std::complex<double>v=0;for(int k=0;k<K;k++){double w=-2*pi()*k*r/K;v+=z[k]*std::complex<double>(std::cos(w),std::sin(w));}v/=K;double q=std::max(0.0,v.real());o.push_back(q);S+=q;I=std::max(I,std::abs(v.imag()));}o.insert(o.end(),{S,I,M,Vr});return o;
    }
    if(name=="cf-cumulant-small-t"){
        check(a.size()>=2);int n=integer(a[0],1,100);double h=a[1];check(h>=1e-4&&h<=.2&&a.size()==2+2u*n);V p(a.begin()+2+n,a.end());pmf(p);double I=0,R=0,m=0,v=0;for(int i=0;i<n;i++){double x=a[2+i];check(std::abs(h*x)<=.5);I+=p[i]*std::sin(h*x);R-=2*p[i]*sq(std::sin(h*x/2));m+=p[i]*x;}for(int i=0;i<n;i++)v+=p[i]*sq(a[2+i]-m);double u=I/h,s=-std::log1p(2*R+R*R+I*I)/(h*h);return {u,s,m,v,u-m,s-v};
    }
    if(name=="cf-frequency-discrepancy"){
        check(a.size()>=3);int n=integer(a[0],1,100),m=integer(a[1],1,100),K=integer(a[2],1,50);check(a.size()==3+2u*(n+m+K));int b=3+2*n+2*m;V p(a.begin()+3+n,a.begin()+3+2*n),q(a.begin()+3+2*n+m,a.begin()+b),w(a.begin()+b+K,a.end());pmf(p);pmf(q);pmf(w);double D=0,M=0,A=0,B=0;for(int i=0;i<n;i++)A+=p[i]*a[3+i];for(int j=0;j<m;j++)B+=q[j]*a[3+2*n+j];for(int k=0;k<K;k++){double t=a[b+k];std::complex<double>z=0;for(int i=0;i<n;i++)z+=p[i]*std::exp(std::complex<double>(0,t*a[3+i]));for(int j=0;j<m;j++)z-=q[j]*std::exp(std::complex<double>(0,t*a[3+2*n+j]));D+=w[k]*std::norm(z);M=std::max(M,std::abs(z));}return {D,std::sqrt(D),M,A-B};
    }
    if(name=="single-iv-ratio"){
        int n=integer(a[0],4,200);check(a.size()==1+3u*n);V x(a.begin()+1,a.begin()+1+n),y(a.begin()+1+n,a.begin()+1+2*n),z(a.begin()+1+2*n,a.end());double X=mean(x),Y=mean(y),Z=mean(z);auto q=cent(x,y,z);double xx=q[0],zz=q[2],xz=q[3],yz=q[4];check(zz>1e-12&&std::abs(xz)>1e-12);double p=xz/zz,r=yz/zz,b=yz/xz,c=Y-b*X,s=0,m=0;for(int i=0;i<n;i++){s+=sq(x[i]-X-p*(z[i]-Z));m+=(z[i]-Z)*(y[i]-c-b*x[i]);}check(s>1e-12&&xx>0);return {b,c,p,r,p*p*zz*(n-2)/s,m/n};
    }
    if(name=="anderson-rubin-statistic"){
        check(a.size()>=2);int n=integer(a[0],4,200);double t=a[1];check(a.size()==2+3u*n);V x(a.begin()+2,a.begin()+2+n),y(a.begin()+2+n,a.begin()+2+2*n),z(a.begin()+2+2*n,a.end()),w(n);for(int i=0;i<n;i++)w[i]=y[i]-t*x[i];auto q=cent(x,w,z);double xx=q[0],yy=q[1],zz=q[2],xz=q[3],yz=q[4];check(zz>1e-12);double p=yz/zz,r=xz/zz,m=mean(w),X=mean(x),Z=mean(z),s=0,e=0;for(int i=0;i<n;i++){s+=sq(w[i]-m-p*(z[i]-Z));e+=sq(x[i]-X-r*(z[i]-Z));}check(s>1e-12&&e>1e-12&&xx>=0&&yy>=0);return {p*p*zz*(n-2)/s,p,s/(n-2),r*r*zz*(n-2)/e};
    }
    if(name=="anderson-rubin-set"){
        check(a.size()>=4);int n=integer(a[0],4,200);double c=a[1],l=a[2],h=a[3];check(c>0&&l<h&&a.size()==4+3u*n);V x(a.begin()+4,a.begin()+4+n),y(a.begin()+4+n,a.begin()+4+2*n),z(a.begin()+4+2*n,a.end());auto v=cent(x,y,z);double xx=v[0],yy=v[1],zz=v[2],xz=v[3],yz=v[4],xy=v[5];check(zz>1e-12);double a0=xx-xz*xz/zz,b0=xy-xz*yz/zz,d0=yy-yz*yz/zz;check(a0>1e-12&&d0>1e-12&&a0*d0-b0*b0>1e-12);double A=(n-2)*xz*xz/zz-c*a0,B=-2*(n-2)*xz*yz/zz+2*c*b0,C=(n-2)*yz*yz/zz-c*d0;double s=std::max({std::abs(A),std::abs(B),std::abs(C),1e-30});A/=s;B/=s;C/=s;auto q=quadset(A,B,C,l,h);q.insert(q.end(),{A,B,C});return q;
    }
    if(name=="fieller-ratio-set"){
        check(a.size()==8);double y=a[0],x=a[1],v=a[2],w=a[3],c=a[4],k=a[5],l=a[6],h=a[7];check(v>0&&w>0&&v*w>c*c&&k>0&&l<h);double A=x*x-k*w,B=-2*x*y+2*k*c,C=y*y-k*v,s=std::max({std::abs(A),std::abs(B),std::abs(C),1e-30});A/=s;B/=s;C/=s;auto o=quadset(A,B,C,l,h);o.insert(o.end(),{A,B,C});return o;
    }
    if(name=="two-instrument-strength"){
        int n=integer(a[0],5,200);check(a.size()==1+3u*n);V x(a.begin()+1,a.begin()+1+n),u(a.begin()+1+n,a.begin()+1+2*n),v(a.begin()+1+2*n,a.end());auto q=cent(u,v,x);double A=q[0],C=q[1],S=q[2],D=q[5],p=q[3],r=q[4],det=A*C-D*D;check(A>0&&C>0&&det>1e-12&&S>1e-12);double b=(C*p-D*r)/det,c=(A*r-D*p)/det,m=mean(x)-b*mean(u)-c*mean(v),e=0;for(int i=0;i<n;i++)e+=sq(x[i]-m-b*u[i]-c*v[i]);check(e>1e-12);double E=S-e,hi=(A+C+std::hypot(A-C,2*D))/2,lo=det/hi;return {b,c,m,E/S,E*(n-3)/(2*e),lo,hi,hi/lo,e/(n-3)};
    }
    if(name=="iv-direct-effect-bound"){
        check(a.size()==4&&std::abs(a[1])>1e-8&&a[2]<=a[3]);double b=a[0]/a[1],x=(a[0]-a[2])/a[1],y=(a[0]-a[3])/a[1];return {b,std::min(x,y),std::max(x,y),std::abs(x-y),-1/a[1]};
    }
    if(name=="gmm-moment-basis"){
        check(a.size()==8);double g=a[0],h=a[1],d=a[2],e=a[3],u=a[4],v=a[5],w=a[6],t=a[7];check(u>0&&w>0&&u*w>v*v&&d*d+e*e>1e-12&&std::abs(t)<=10);auto fit=[](double g,double h,double d,double e,double u,double v,double w){double z=d*(u*d+v*e)+e*(v*d+w*e);double b=(d*(u*g+v*h)+e*(v*g+w*h))/z,x=g-d*b,y=h-e*b;return V{b,u*x*x+2*v*x*y+w*y*y,d*(u*x+v*y)+e*(v*x+w*y)};};auto p=fit(g,h,d,e,u,v,w),q=fit(g+t*h,h,d+t*e,e,u,v-u*t,w-2*v*t+u*t*t);return {p[0],q[0],p[1],q[1],p[2],q[2]};
    }
    if(name=="credit-migration-power"){
        check(a.size()>=3);int n=integer(a[0],2,8),h=integer(a[1],0,100),i=integer(a[2],0,n-1);check(a.size()==3u+n*n);V P(a.begin()+3,a.end());transition(P,n);V R=eye(n);while(h){if(h%2)R=matmul(R,P,n);P=matmul(P,P,n);h/=2;}V o(R.begin()+i*n,R.begin()+(i+1)*n);o.push_back(o.back());o.push_back(std::accumulate(o.begin(),o.begin()+n,0.0));return o;
    }
    if(name=="credit-first-default"){
        check(a.size()>=3);int n=integer(a[0],2,8),h=integer(a[1],1,100),i=integer(a[2],0,n-2);check(a.size()==3u+n*n);V P(a.begin()+3,a.end());transition(P,n);for(int j=0;j<n-1;j++)check(P[j*n+n-1]<=.95);V v(n-1);v[i]=1;V f,q;double S=1,E=0;for(int t=0;t<h;t++){double F=0;V w(n-1);E+=S;for(int j=0;j<n-1;j++){F+=v[j]*P[j*n+n-1];for(int k=0;k<n-1;k++)w[k]+=v[j]*P[j*n+k];}f.push_back(F);q.push_back(F/S);v=w;S=std::accumulate(v.begin(),v.end(),0.0);}f.insert(f.end(),q.begin(),q.end());f.insert(f.end(),{S,1-S,E});return f;
    }
    if(name=="credit-absorption-time"){
        check(a.size()>=2);int n=integer(a[0],2,6),i=integer(a[1],0,n-2);check(a.size()==2u+n*n);V P(a.begin()+2,a.end());transition(P,n);int m=n-1;V A(m*m),rhs(m,1);for(int j=0;j<m;j++){check(P[j*n+n-1]>=.05-1e-12);for(int k=0;k<m;k++)A[j*m+k]=(j==k?1:0)-P[j*n+k];}auto M=solve(A,rhs,m);for(int j=0;j<m;j++){rhs[j]=1;for(int k=0;k<m;k++)rhs[j]+=2*P[j*n+k]*M[k];}auto S=solve(A,rhs,m);V o=M;for(int j=0;j<m;j++)o.push_back(std::max(0.0,S[j]-M[j]*M[j]));o.insert(o.end(),{M[i],o[m+i]});return o;
    }
    if(name=="credit-recovery-cashflow"){
        check(a.size()>=5);int n=integer(a[0],2,8),h=integer(a[1],1,100),i=integer(a[2],0,n-2);double d=a[3],r=a[4];check(d>0&&d<=1&&prob(r)&&a.size()==5u+n*n);V P(a.begin()+5,a.end());transition(P,n);V v(n-1);v[i]=1;double R=0,D=1;for(int t=0;t<h;t++){D*=d;V w(n-1);double q=0;for(int j=0;j<n-1;j++){q+=v[j]*P[j*n+n-1];for(int k=0;k<n-1;k++)w[k]+=v[j]*P[j*n+k];}R+=D*r*q;v=w;}double S=std::accumulate(v.begin(),v.end(),0.0),B=D*S;return {B+R,B,R,S,1-S};
    }
    if(name=="default-odds-stress"){
        check(a.size()>=2);int n=integer(a[0],2,8);double s=a[1];check(s>=0&&s<=100&&a.size()==2u+n*n);V p(a.begin()+2,a.end());transition(p,n);V q=p,u,v;for(int i=0;i<n-1;i++){double x=p[i*n+n-1];check(x<1);double z=1-x+s*x;for(int j=0;j<n;j++)q[i*n+j]=p[i*n+j]*(j==n-1?s:1)/z;u.push_back(x);v.push_back(q[i*n+n-1]);}q.insert(q.end(),u.begin(),u.end());q.insert(q.end(),v.begin(),v.end());return q;
    }
    if(name=="credit-generator-uniformization"){
        check(a.size()>=2);int n=integer(a[0],2,6);double t=a[1];check(t>=0&&a.size()==2u+n*n);V Q(a.begin()+2,a.end());double nu=0;for(int i=0;i<n;i++){double s=0;for(int j=0;j<n;j++){double x=Q[i*n+j];check((i==j?x<=0:x>=0)&&(i!=n-1||x==0));s+=x;}check(std::abs(s)<1e-10);nu=std::max(nu,-Q[i*n+i]);}check(nu*t<=20+1e-12);V I=eye(n),R=I,o=I;if(nu>0&&t>0){double v=nu*t,w=std::exp(-v);for(int j=0;j<n*n;j++){R[j]+=Q[j]/nu;o[j]*=w;}V A=I;for(int k=1;k<=160;k++){A=matmul(A,R,n);w*=v/k;for(int j=0;j<n*n;j++)o[j]+=w*A[j];}}double e=0,z=0;for(int i=0;i<n;i++){double s=0;for(int j=0;j<n;j++){s+=o[i*n+j];z=std::max(z,-o[i*n+j]);}e=std::max(e,std::abs(s-1));}o.insert(o.end(),{e,z});return o;
    }
    if(name=="bernoulli-sprt-path"){
        check(a.size()>=5);double p=a[0],q=a[1],l=a[2],u=a[3];int n=integer(a[4],1,500);check(a.size()==5u+n&&p>0&&p<1&&q>0&&q<1&&p!=q&&l<0&&u>0);double x=std::log(q/p),y=std::log((1-q)/(1-p)),s=0,b=0;int t=0,d=0;V path;for(int i=0;i<n;i++){int z=integer(a[5+i],0,1);s+=z?x:y;path.push_back(s);if(!t&&(s<=l+1e-12||s>=u-1e-12)){t=i+1;d=s>=u-1e-12?1:-1;b=s;}}V o{double(t),double(d),t?b:s};o.insert(o.end(),path.begin(),path.end());return o;
    }
    if(name=="sprt-finite-crossing"){
        check(a.size()==6);double p=a[0],q=a[1],r=a[2],l=a[3],u=a[4];int n=integer(a[5],1,16);check(p>0&&p<1&&q>0&&q<1&&r>0&&r<1&&p!=q&&l<0&&u>0);double x=std::log(q/p),y=std::log((1-q)/(1-p)),lo=0,hi=0,E=0;V v(n+1),st;v[0]=1;for(int t=1;t<=n;t++){E+=std::accumulate(v.begin(),v.end(),0.0);V w(n+1);double F=0;for(int k=0;k<t;k++)for(int b=0;b<=1;b++){double z=v[k]*(b?r:1-r),s=(k+b)*x+(t-k-b)*y;if(s<=l+1e-12){lo+=z;F+=z;}else if(s>=u-1e-12){hi+=z;F+=z;}else w[k+b]+=z;}v=w;st.push_back(F);}V o{lo,hi,std::accumulate(v.begin(),v.end(),0.0),E};o.insert(o.end(),st.begin(),st.end());return o;
    }
    if(name=="beta-mixture-eprocess"){
        check(a.size()>=4);double p=a[0],A=a[1],B=a[2];int n=integer(a[3],1,500);check(a.size()==4u+n&&p>0&&p<1&&A>=.1&&A<=100&&B>=.1&&B<=100);V o;double s=0,M=0;for(int i=0;i<n;i++){int y=integer(a[4+i],0,1);double q=A/(A+B);s+=y?std::log(q/p):std::log((1-q)/(1-p));A+=y;B+=1-y;M=std::max(M,s);o.push_back(s);}o.insert(o.end(),{M,std::exp(-M),A/(A+B)});return o;
    }
    if(name=="bounded-betting-mixture"){
        check(a.size()>=3);double m=a[0];int n=integer(a[1],1,200),K=integer(a[2],1,20);check(m>0&&m<1&&a.size()==3u+n+2*K);V w(a.begin()+3+n+K,a.end()),L(K);pmf(w);for(int j=0;j<K;j++){check(a[3+n+j]>=0&&a[3+n+j]<=.99/m);L[j]=w[j]>0?std::log(w[j]):-1e300;}V o;double M=0;for(int i=0;i<n;i++){double x=a[3+i];check(prob(x));double v=-1e300;for(int j=0;j<K;j++){L[j]+=std::log1p(a[3+n+j]*(x-m));v=std::max(v,L[j]);}double S=0;for(double z:L)S+=std::exp(z-v);double t=v+std::log(S);o.push_back(t);M=std::max(M,t);}o.insert(o.end(),{M,std::exp(-M)});return o;
    }
    if(name=="hoeffding-spending-cs"){
        check(a.size()>=2);double al=a[0];int n=integer(a[1],1,500);check(al>0&&al<1&&a.size()==2u+n);V l,u;double s=0,L=0,U=1,B=0;for(int i=1;i<=n;i++){double x=a[1+i];check(prob(x));s+=x;double v=al/(double(i)*(i+1)),e=std::sqrt(std::log(2/v)/(2*i)),m=s/i;B+=v;l.push_back(std::max(0.0,m-e));u.push_back(std::min(1.0,m+e));L=std::max(L,l.back());U=std::min(U,u.back());}l.insert(l.end(),u.begin(),u.end());l.insert(l.end(),{L,U,double(L<=U),B});return l;
    }
    if(name=="bernoulli-cusum"){
        check(a.size()>=4);double p=a[0],q=a[1],h=a[2];int n=integer(a[3],1,500);check(p>0&&p<1&&q>0&&q<1&&p!=q&&h>0&&a.size()==4u+n);V o;double c=0,M=0;int t=0;for(int i=0;i<n;i++){int y=integer(a[4+i],0,1);c=std::max(0.0,c+(y?std::log(q/p):std::log((1-q)/(1-p))));o.push_back(c);M=std::max(M,c);if(!t&&c>=h-1e-12)t=i+1;}o.insert(o.end(),{double(t),c,M});return o;
    }
    if(name=="forecast-likelihood-eprocess"){
        int n=integer(a[0],1,500);check(a.size()==1+3u*n);V o;double L=0,Q=0,S=0,M=0;for(int i=0;i<n;i++){int y=integer(a[1+i],0,1);double p=a[1+n+i],q=a[1+2*n+i];check(p>0&&p<1&&q>0&&q<1);double x=y?std::log(p):std::log1p(-p),z=y?std::log(q):std::log1p(-q);L-=x;Q-=z;S+=z-x;M=std::max(M,S);o.push_back(S);}o.insert(o.end(),{M,std::exp(-M),L,Q});return o;
    }
    if(name=="weighted-discrete-crps"){
        check(a.size()>=2);int n=integer(a[0],1,100);double y=a[1];check(a.size()==2+2u*n);V p(a.begin()+2+n,a.end());pmf(p);std::vector<std::pair<double,double>>z{{y,-1}};double A=0,B=0;for(int i=0;i<n;i++){double x=a[2+i];z.push_back({x,p[i]});A+=p[i]*std::abs(x-y);for(int j=0;j<n;j++)B+=p[i]*p[j]*std::abs(x-a[2+j]);}std::sort(z.begin(),z.end());double F=0,L=0,last=z[0].first;for(size_t i=0;i<z.size();){double x=z[i].first;L+=F*F*(x-last);while(i<z.size()&&z[i].first==x)F+=z[i++].second;last=x;}return {L,A,B,A-B/2};
    }
    if(name=="multivariate-energy-score"){
        check(a.size()>=3);int n=integer(a[0],1,100),d=integer(a[1],1,10);double b=a[2];check(b>0&&b<2&&a.size()==3u+d+n+n*d);V w(a.begin()+3+d,a.begin()+3+d+n);pmf(w);int k=3+d+n;double A=0,B=0;for(int i=0;i<n;i++){double v=0;for(int j=0;j<d;j++)v+=sq(a[k+i*d+j]-a[3+j]);A+=w[i]*std::pow(v,b/2);for(int j=0;j<i;j++){double s=0;for(int l=0;l<d;l++)s+=sq(a[k+i*d+l]-a[k+j*d+l]);B+=w[i]*w[j]*std::pow(s,b/2);}}return {A-B,A,2*B};
    }
    if(name=="variogram-score"){
        check(a.size()>=3);int n=integer(a[0],1,100),d=integer(a[1],2,10);double b=a[2];int K=d*(d-1)/2,k=3+d+n;check(b>0&&b<=2&&a.size()==3u+d+n+n*d+K);V p(a.begin()+3+d,a.begin()+k),w(a.begin()+k+n*d,a.end());pmf(p);pmf(w);V E,S;double T=0;int q=0;for(int i=0;i<d;i++)for(int j=i+1;j<d;j++){double v=0;for(int s=0;s<n;s++)v+=p[s]*std::pow(std::abs(a[k+s*d+i]-a[k+s*d+j]),b);double z=w[q++]*sq(std::pow(std::abs(a[3+i]-a[3+j]),b)-v);E.push_back(v);S.push_back(z);T+=z;}V o{T};o.insert(o.end(),E.begin(),E.end());o.insert(o.end(),S.begin(),S.end());return o;
    }
    if(name=="ranked-probability-score"){
        check(a.size()>=2);int K=integer(a[0],2,100),j=integer(a[1],0,K-1);check(a.size()==2u+K);V p(a.begin()+2,a.end());pmf(p);double s=0,T=0,B=0;V v;for(int k=0;k<K;k++){B+=sq(p[k]-(k==j?1:0));s+=p[k];if(k<K-1){double z=sq(s-(j<=k?1:0));v.push_back(z);T+=z;}}V o{T,T/(K-1)};o.insert(o.end(),v.begin(),v.end());o.push_back(B);return o;
    }
    if(name=="brier-group-decomposition"){
        int G=integer(a[0],1,100);check(a.size()==1+3u*G);double N=0,S=0,B=0;V n(G),s(G);for(int i=0;i<G;i++){double p=a[1+i];check(prob(p));n[i]=integer(a[1+G+i],1,10000);s[i]=integer(a[1+2*G+i],0,int(n[i]));N+=n[i];S+=s[i];B+=s[i]*sq(1-p)+(n[i]-s[i])*sq(p);}double o=S/N,R=0,D=0,U=o*(1-o);for(int i=0;i<G;i++){double r=s[i]/n[i];R+=n[i]*sq(a[1+i]-r)/N;D+=n[i]*sq(r-o)/N;}return {B/N,R,D,U,R-D+U,o};
    }
    if(name=="weighted-interval-score"){
        check(a.size()>=3);int K=integer(a[0],1,50);double y=a[1],m=a[2];check(a.size()==3+3u*K);double W=0,L=0,U=0,P=.5*std::abs(y-m);V v;auto pin=[](double x,double t){return x>=0?t*x:(t-1)*x;};for(int j=0;j<K;j++){double al=a[3+j],l=a[3+K+j],u=a[3+2*K+j];check(al>0&&al<1&&l<=m&&m<=u&&(j==0||(al>a[2+j]&&l>=a[2+K+j]&&u<=a[2+2*K+j])));W+=al*(u-l)/2;L+=std::max(0.0,l-y);U+=std::max(0.0,y-u);P+=pin(y-l,al/2)+pin(y-u,1-al/2);v.push_back(double(l<=y&&y<=u));}double d=K+.5;V o{(.5*std::abs(y-m)+W+L+U)/d,P/d,W/d,L/d,U/d};o.insert(o.end(),v.begin(),v.end());return o;
    }
    if(name=="randomized-discrete-pit"){
        check(a.size()>=3);int n=integer(a[0],1,100);double y=a[1],u=a[2];check(prob(u)&&a.size()==3+2u*n);V p(a.begin()+3+n,a.end());pmf(p);double l=0,h=0;for(int i=0;i<n;i++){double x=a[3+i];if(x<y)l+=p[i];if(x<=y)h+=p[i];}return {l,h,h-l,l+u*(h-l),h};
    }
    throw std::invalid_argument("unknown method");
}
}
V process_compute(const std::string& n,const V& a){return process::compute(n,a);}
#ifndef PROCESS_LIBRARY
int main(int argc,char** argv){
    try{
        process::check(argc>=2);
        V a;
        for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);process::check(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}
        V o=process_compute(argv[1],a);
        std::cout<<std::setprecision(17);
        for(size_t i=0;i<o.size();i++){process::check(std::isfinite(o[i]));if(i)std::cout<<',';std::cout<<o[i];}
        std::cout<<'\n';
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
#endif
