#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using V=std::vector<double>;
namespace markets {
void check(bool b){if(!b)throw std::invalid_argument("input outside documented domain");}
int integer(double x,int l,int r){check(x>=l&&x<=r&&x==std::floor(x));return static_cast<int>(x);}
bool prob(double x){return x>=0&&x<=1;}
double sq(double x){return x*x;}
void pmf(const V& p){check(!p.empty());double s=0;for(double x:p){check(prob(x));s+=x;}check(std::abs(s-1)<1e-10);}
V stripatoms(const V& k,const V& c,double D){
    int n=static_cast<int>(k.size());
    check(n>=3&&c.size()==k.size()&&D>0&&k[0]==0&&std::abs(c.back())<=1e-10);
    V slope(n-1),q(n);
    for(int i=0;i<n-1;i++){
        check(k[i+1]>k[i]&&c[i]>=-1e-10);
        slope[i]=(c[i+1]-c[i])/(D*(k[i+1]-k[i]));
        check(slope[i]>=-1-1e-10&&slope[i]<=1e-10&&(i==0||slope[i]>=slope[i-1]-1e-10));
    }
    q[0]=1+slope[0];q[n-1]=-slope[n-2];
    for(int i=1;i<n-1;i++)q[i]=slope[i]-slope[i-1];
    for(double& v:q)if(v<0&&v>=-1e-10)v=0;
    return q;
}
V compute(const std::string& name,const V& a){
    check(!a.empty());
    if(name=="call-strip-atoms"){
        check(a.size()>=2);int n=integer(a[0],3,40);check(a.size()==2+2u*n);double D=a[1];V k(a.begin()+2,a.begin()+2+n),c(a.begin()+2+n,a.end());auto q=stripatoms(k,c,D);double F=0,e=0;for(int j=0;j<n;j++)F+=k[j]*q[j];for(int i=0;i<n;i++){double v=0;for(int j=i+1;j<n;j++)v+=D*q[j]*(k[j]-k[i]);e=std::max(e,std::abs(v-c[i]));}q.push_back(F);q.push_back(e);return q;
    }
    if(name=="digital-secant-bounds"){
        check(a.size()>=3);int n=integer(a[0],3,40),i=integer(a[1],1,n-2);check(a.size()==3+2u*n);double D=a[2];V k(a.begin()+3,a.begin()+3+n),c(a.begin()+3+n,a.end());auto q=stripatoms(k,c,D);double l=(c[i]-c[i+1])/(D*(k[i+1]-k[i])),u=(c[i-1]-c[i])/(D*(k[i]-k[i-1]));return {l,u,u-l,q[i]};
    }
    if(name=="call-power-moment"){
        check(a.size()>=3);int n=integer(a[0],3,40),r=integer(a[1],2,5);check(a.size()==3+2u*n);double D=a[2];V k(a.begin()+3,a.begin()+3+n),c(a.begin()+3+n,a.end());check(k.back()<=1000);auto q=stripatoms(k,c,D);double v=0,z=0;for(int i=0;i<n-1;i++){double x=k[i],y=k[i+1],m=(c[i+1]-c[i])/(y-x),b=c[i]-m*x;v+=b*(std::pow(y,r-1)-std::pow(x,r-1))/(r-1)+m*(std::pow(y,r)-std::pow(x,r))/r;}v*=r*(r-1)/D;for(int i=0;i<n;i++)z+=q[i]*std::pow(k[i],r);return {v,z,(v-z)/std::max(1.0,std::abs(z))};
    }
    if(name=="convex-payoff-replication"){
        check(a.size()>=2);int n=integer(a[0],3,40);check(a.size()==2+3u*n);double D=a[1];V k(a.begin()+2,a.begin()+2+n),c(a.begin()+2+n,a.begin()+2+2*n),g(a.begin()+2+2*n,a.end());auto q=stripatoms(k,c,D);double m=(g[1]-g[0])/(k[1]-k[0]),p=D*g[0]+m*c[0],v=0;V change{m};for(int i=1;i<n-1;i++){double z=(g[i+1]-g[i])/(k[i+1]-k[i]);p+=(z-m)*c[i];change.push_back(z-m);m=z;}for(int i=0;i<n;i++)v+=D*q[i]*g[i];V o{p,v,(p-v)/std::max(1.0,std::abs(v))};o.insert(o.end(),change.begin(),change.end());return o;
    }
    if(name=="put-call-parity-fit"){
        int n=integer(a[0],2,100);check(a.size()==1+3u*n);V k(a.begin()+1,a.begin()+1+n),y(n);double m=0,z=0;for(int i=0;i<n;i++){check(k[i]>=0&&(i==0||k[i]>k[i-1])&&a[1+n+i]>=0&&a[1+2*n+i]>=0);y[i]=a[1+n+i]-a[1+2*n+i];m+=k[i]/n;z+=y[i]/n;}double u=0,v=0;for(int i=0;i<n;i++){u+=(k[i]-m)*(y[i]-z);v+=sq(k[i]-m);}double D=-u/v,A=z+D*m;check(D>0&&A>0);double s=0,e=0;for(int i=0;i<n;i++){double r=y[i]-A+D*k[i];s+=r*r/n;e=std::max(e,std::abs(r));}return {D,A,A/D,std::sqrt(s),e};
    }
    if(name=="call-quantile-es"){
        check(a.size()>=3);int n=integer(a[0],3,40);double al=a[1],D=a[2];check(a.size()==3+2u*n&&al>0&&al<1);V k(a.begin()+3,a.begin()+3+n),c(a.begin()+3+n,a.end());auto q=stripatoms(k,c,D);double s=0,F=0;int j=0;for(;j<n-1;j++){s+=q[j];if(s+1e-12>=al)break;}double tail=0;for(int i=0;i<n;i++){F+=q[i]*k[i];if(i>j)tail+=q[i];}return {k[j],k[j]+c[j]/(D*(1-al)),tail,F};
    }
    if(name=="float-weights"){
        int n=integer(a[0],2,100);check(a.size()==1+3u*n);V v(n);double s=0;for(int i=0;i<n;i++){check(a[1+i]>0&&a[1+n+i]>0&&prob(a[1+2*n+i]));v[i]=a[1+i]*a[1+n+i]*a[1+2*n+i];s+=v[i];}check(s>0);V o{s};double h=0;for(double x:v){o.push_back(x/s);h+=sq(x/s);}o.push_back(h);o.push_back(1/h);return o;
    }
    if(name=="divisor-continuity"){
        check(a.size()>=2);int n=integer(a[0],1,100);check(a.size()==2+2u*n&&a[1]>0);double x=0,y=0;for(int i=0;i<n;i++){check(a[2+i]>=0&&a[2+n+i]>=0);x+=a[2+i];y+=a[2+n+i];}check(x>0&&y>0);double I=x/a[1],d=a[1]*y/x;return {I,d,y/d,y/x-1};
    }
    if(name=="price-total-return"){
        int n=integer(a[0],1,100);check(a.size()==1+4u*n);double b=0,e=0,d=0;for(int i=0;i<n;i++){double p=a[1+i],q=a[1+3*n+i];check(p>0&&a[1+n+i]>=0&&a[1+2*n+i]>=0&&q>=0);b+=p*q;e+=a[1+n+i]*q;d+=a[1+2*n+i]*q;}check(b>0);return {e/b-1,(e+d)/b-1,d/b,b,e,d};
    }
    if(name=="capped-proportional-weights"){
        check(a.size()>=2);int n=integer(a[0],2,100);double c=a[1];check(a.size()==2u+n&&c*n>=1-1e-12&&c<=1);V x(a.begin()+2,a.end());check(*std::min_element(x.begin(),x.end())>0);double l=0,h=c/(*std::min_element(x.begin(),x.end()));for(int j=0;j<150;j++){double m=(l+h)/2,s=0;for(double v:x)s+=std::min(c,m*v);if(s<1)l=m;else h=m;}V o;double s=0,m=0,k=0;for(double v:x){double w=c*n<=1+1e-12?1.0/n:std::min(c,(l+h)*v/2);o.push_back(w);s+=w;m=std::max(m,w);k+=std::abs(w-c)<1e-10;}o.push_back(s);o.push_back(m);o.push_back(k);return o;
    }
    if(name=="rebalance-drift"){
        int n=integer(a[0],2,100);check(a.size()==1+3u*n);V w(a.begin()+1,a.begin()+1+n);pmf(w);double g=0,H=0,R=0;for(int i=0;i<n;i++){double x=a[1+n+i],y=a[1+2*n+i];check(x>=-1&&y>=-1);g+=w[i]*(1+x);H+=w[i]*(1+x)*(1+y);R+=w[i]*(1+y);}check(g>0);R*=g;V d(n);double t=0;for(int i=0;i<n;i++){d[i]=w[i]*(1+a[1+n+i])/g;t+=std::abs(d[i]-w[i])/2;}V o{H,R,R-H,t};o.insert(o.end(),d.begin(),d.end());return o;
    }
    if(name=="tracking-residual"){
        int n=integer(a[0],2,100);check(a.size()==3+3u*n);V b(a.begin()+1,a.begin()+1+n),w(a.begin()+1+n,a.begin()+1+2*n);pmf(b);double s=std::accumulate(w.begin(),w.end(),0.0),rc=a[1+3*n],f=a[2+3*n];check(*std::min_element(w.begin(),w.end())>=0&&s<=1+1e-12&&rc>=-1&&f>=0);double B=0,R=0,A=0,C=(1-s)*rc;for(int i=0;i<n;i++){double r=a[1+2*n+i];check(r>=-1);B+=b[i]*r;R+=w[i]*r;A+=(w[i]-b[i])*r;}R+=C-f;return {B,R,R-B,A,C,-f};
    }
    if(name=="roll-spread"){
        int n=integer(a[0],4,200);check(a.size()==1u+n);V d(n-1);double m=0;for(int i=0;i<n;i++){check(a[1+i]>0);m+=a[1+i]/n;if(i)d[i-1]=a[1+i]-a[i];}int k=n-2;double u=0,v=0;for(int i=0;i<k;i++){u+=d[i]/k;v+=d[i+1]/k;}double c=0;for(int i=0;i<k;i++)c+=(d[i]-u)*(d[i+1]-v)/k;return {c,2*std::sqrt(std::max(0.0,-c)),double(c<0),m};
    }
    if(name=="amihud-aggregation"){
        int n=integer(a[0],2,500);check(a.size()==1+2u*n);double s=0,v=0,r=0;for(int i=0;i<n;i++){double x=a[1+i],y=a[1+n+i];check(x>=-1&&y>0);s+=std::abs(x)/y;r+=std::abs(x);v+=y;}return {s/n,r/v,v,r/n};
    }
    if(name=="time-weighted-spread"){
        int n=integer(a[0],1,200);check(a.size()==1+3u*n);double s=0,r=0,e=0,T=0;for(int i=0;i<n;i++){double b=a[1+i],p=a[1+n+i],d=a[1+2*n+i];check(b>0&&p>=b&&d>=0);double x=p-b;s+=d*x;r+=d*2*x/(b+p);e+=x;T+=d;}check(T>0);return {s/T,r/T,e/n,T};
    }
    if(name=="spread-impact-decomposition"){
        int n=integer(a[0],1,200);check(a.size()==1+5u*n);double e=0,r=0,p=0,T=0;for(int i=0;i<n;i++){double x=a[1+i],m=a[1+n+i],f=a[1+2*n+i],q=a[1+3*n+i],v=a[1+4*n+i];check(x>0&&m>0&&f>0&&(q==-1||q==1)&&v>0);e+=v*2*q*(x-m)/m;r+=v*2*q*(x-f)/m;p+=v*2*q*(f-m)/m;T+=v;}return {e/T,r/T,p/T,(e-r-p)/T};
    }
    if(name=="signed-flow-slope"){
        int n=integer(a[0],3,300);check(a.size()==1+2u*n);double x=0,y=0;for(int i=0;i<n;i++){x+=a[1+i]/n;y+=a[1+n+i]/n;}double xx=0,xy=0,yy=0;for(int i=0;i<n;i++){double u=a[1+i]-x,v=a[1+n+i]-y;xx+=u*u;xy+=u*v;yy+=v*v;}check(xx>0&&yy>0);double b=xy/xx,c=y-b*x,s=0;for(int i=0;i<n;i++)s+=sq(a[1+n+i]-c-b*a[1+i]);return {c,b,std::sqrt(s/n),1-s/yy};
    }
    if(name=="depth-elasticity"){
        check(a.size()>=3);int n=integer(a[0],1,100);double M=a[1],Q=a[2];check(a.size()==3+2u*n&&M>0&&Q>0);double r=Q,c=0,z=0,last=0;for(int i=0;i<n;i++){double p=a[3+i],v=a[3+n+i];check(p>=M&&(i==0||p>a[3+i-1])&&v>0);double x=std::min(v,r);if(x>0){c+=p*x;z+=x;r-=x;last=p;}}check(z>0);return {z,c/z,c/(z*M)-1,r,last};
    }
    if(name=="bounded-missing-mean"){
        check(a.size()>=4);int N=integer(a[0],1,1000),m=integer(a[1],0,N);double L=a[2],U=a[3];check(a.size()==4u+m&&L<=U);double s=0;for(int i=0;i<m;i++){check(a[4+i]>=L&&a[4+i]<=U);s+=a[4+i];}double l=(s+(N-m)*L)/N,u=(s+(N-m)*U)/N;return {l,u,u-l,double(m)/N};
    }
    if(name=="randomized-ate-bounds"){
        check(a.size()==6);double p=a[0],m=a[1],q=a[2],z=a[3],L=a[4],U=a[5];check(prob(p)&&prob(q)&&L<=m&&m<=U&&L<=z&&z<=U);double l=p*m+(1-p)*L,u=p*m+(1-p)*U,c=q*z+(1-q)*L,d=q*z+(1-q)*U;return {l-d,u-c,l,u,c,d};
    }
    if(name=="lee-fractional-trim"){
        check(a.size()>=4);int n=integer(a[0],1,200),m=integer(a[1],1,200);double p=a[2],q=a[3];check(a.size()==4u+n+m&&p>0&&p<=1&&q>0&&q<=p);V x(a.begin()+4,a.begin()+4+n),y(a.begin()+4+n,a.end());std::sort(x.begin(),x.end());double keep=n*q/p,L=0,U=0,r=keep;for(int i=0;i<n&&r>0;i++){double z=std::min(1.0,r);L+=z*x[i];U+=z*x[n-1-i];r-=z;}L/=keep;U/=keep;double C=std::accumulate(y.begin(),y.end(),0.0)/m;return {L-C,U-C,L,U,C,q/p};
    }
    if(name=="binary-benefit-bounds"){
        check(a.size()==2&&prob(a[0])&&prob(a[1]));double p=a[0],q=a[1],l=std::max(0.0,p+q-1),u=std::min(p,q);return {p-u,p-l,q-u,q-l,p-q,l,u};
    }
    if(name=="pattern-mixture-shift"){
        check(a.size()==6);double p=a[0],m=a[1],dl=a[2],du=a[3],L=a[4],U=a[5];check(p>0&&p<=1&&L<=m&&m<=U&&dl<=du);double l=std::max(L,m+dl),u=std::min(U,m+du);check(l<=u);double x=(1-p)*(l-m),y=(1-p)*(u-m);return {m+x,m+y,l,u,x,y};
    }
    if(name=="minimax-regret-interval"){
        check(a.size()==3&&a[0]<=a[1]&&a[2]>=0);double l=a[0]-a[2],u=a[1]-a[2],A=std::max(0.0,-l),B=std::max(0.0,u),p=A+B>0?B/(A+B):0;return {l,u,p,std::max(p*A,(1-p)*B),B,A};
    }
    throw std::invalid_argument("unknown method");
}
}
V markets_compute(const std::string& name,const V& a){return markets::compute(name,a);}
#ifndef CONDITIONAL_MARKETS_LIBRARY
int main(int argc,char** argv){
    try{
        markets::check(argc>=2);
        V a;
        for(int i=2;i<argc;i++){size_t pos=0;double x=std::stod(argv[i],&pos);markets::check(pos==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}
        V o=markets_compute(argv[1],a);
        std::cout<<std::setprecision(17);
        for(size_t i=0;i<o.size();i++){markets::check(std::isfinite(o[i]));if(i)std::cout<<',';std::cout<<o[i];}
        std::cout<<'\n';
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
#endif
