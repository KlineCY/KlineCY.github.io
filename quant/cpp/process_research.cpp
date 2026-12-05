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
