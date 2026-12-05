#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using V=std::vector<double>;
V probability(const std::string&,const V&);
V markets_compute(const std::string&,const V&);
void check(bool);
int integer(double,int,int);
bool prob(double);
double sq(double);
double pi();
V P(const std::string& name,const V& a){return probability(name,a);}
V M(const std::string& name,const V& a){return markets_compute(name,a);}
V experiment(const std::string& name,const V& a){
    check(!a.empty());
    if(name=="unit-exposure-equivalence"){
        check(!a.empty());int n=integer(a[0],1,10);check(a.size()==1u+n);V x=a;for(int i=0;i<n;i++)x.push_back(1);auto p=P("poisson-binomial",a),q=P("weighted-bernoulli",x);double e=0,s=0;for(int i=0;i<=n;i++){e=std::max(e,std::abs(p[i]-q[i]));s+=p[i];}return {e,p[n+1],q[n+1],p[n+2],q[n+2],s};
    }
    if(name=="rare-count-approximation"){
        check(a.size()==2);int n=integer(a[0],1,12);double l=a[1];check(l>=0&&l<=n&&l<=8);V x{double(n)};for(int i=0;i<n;i++)x.push_back(l/n);auto b=P("poisson-binomial",x),p=P("compound-poisson",{l,double(n),1,1});double t=p[n+1];for(int i=0;i<=n;i++)t+=std::abs(b[i]-p[i]);return {t/2,b[n+1],p[n+2],b[n+2],p[n+3],p[n+1]};
    }
    if(name=="tilted-bernoulli-factor"){
        check(a.size()>=2);int n=integer(a[0],1,12);double t=a[1];check(a.size()==2u+n&&std::abs(t)<=2);V x{double(n)},y=x;double L=0;for(int i=0;i<n;i++){double p=a[2+i];check(prob(p));double z=1-p+p*std::exp(t);L+=std::log(z);x.push_back(p);y.push_back(p*std::exp(t)/z);}auto b=P("poisson-binomial",x),q=P("poisson-binomial",y);V z{double(n+1),t};z.insert(z.end(),b.begin(),b.begin()+n+1);auto r=P("exponential-tilt",z);double e=0;for(int i=0;i<=n;i++)e=std::max(e,std::abs(q[i]-r[3+i]));return {e,r[0],L,r[1],q[n+1],r[2],q[n+2]};
    }
    if(name=="js-mi-equivalence"){
        int n=integer(a[0],2,10);check(a.size()==1+2u*n);auto j=P("js-divergence",a);V x{2,double(n)};for(size_t i=1;i<a.size();i++)x.push_back(a[i]/2);auto z=P("mutual-information",x);return {j[0],z[0],j[1],z[4],z[2]-z[4]};
    }
    if(name=="conditional-information-chain"){
        check(a.size()>=3);int r=integer(a[0],2,6),c=integer(a[1],2,6),z=integer(a[2],2,6);check(c*z<=10&&a.size()==3u+r*c*z);V j{double(r),double(c*z)},b{double(r),double(z)};for(int i=0;i<r;i++)for(int k=0;k<z;k++){double s=0;for(int v=0;v<c;v++){double p=a[3+k*r*c+i*c+v];j.push_back(p);s+=p;}b.push_back(s);}auto I=P("mutual-information",j),B=P("mutual-information",b),C=P("conditional-mi",a);return {I[0],B[0],C[0],B[0]+C[0],I[0]-B[0]-C[0]};
    }
    if(name=="markov-information-flow"){
        check(a.size()==3);double p=a[0],q=a[1];int h=integer(a[2],1,20);auto v=P("markov-entropy-rate",{p,q});double x=v[0],y=v[1],r=std::pow(1-p-q,h);auto b=P("mutual-information",{2,2,x*(1-p),x*p,y*q,y*(1-q)}),c=P("mutual-information",{2,2,std::max(0.0,x*(x+y*r)),x*y*(1-r),y*x*(1-r),std::max(0.0,y*(y+x*r))});return {v[2],v[3],v[4],b[0],c[0]};
    }
    if(name=="beta-plugin-variance"){
        check(a.size()==5);int m=integer(a[4],1,12);auto b=P("beta-predictive",a);double p=b[0]/(b[0]+b[1]);V x{double(m)};for(int i=0;i<m;i++)x.push_back(p);auto q=P("poisson-binomial",x);double t=0;for(int i=0;i<=m;i++)t+=std::abs(b[4+i]-q[i]);double v=p*(1-p)/(b[0]+b[1]+1);return {b[2],q[m+1],b[3],q[m+2],b[3]-q[m+2],m*(m-1)*v,t/2};
    }
    if(name=="gamma-plugin-variance"){
        check(a.size()==6);int K=integer(a[5],1,40);auto b=P("gamma-poisson-predictive",a);check(b[2]<=8);auto q=P("compound-poisson",{b[2],double(K),1,1});double t=std::abs(b.back()-q[K+1]);for(int i=0;i<=K;i++)t+=std::abs(b[4+i]-q[i]);return {b[2],q[K+2],b[3],q[K+3],b[3]-q[K+3],t/2};
    }
    if(name=="prequential-model-factor"){
        check(a.size()>=4);int n=integer(a[2],1,50),m=integer(a[3],1,50);check(a.size()==4u+n+m);V x{a[0],a[1],double(n+m)},y{a[0],a[1],double(n)},z{a[0],a[1],double(m)};int s=0,t=0;for(int i=0;i<n+m;i++){int v=integer(a[4+i],0,1);x.push_back(v);if(i<n){y.push_back(v);s+=v;}else{z.push_back(v);t+=v;}}auto u=P("prequential-beta",x),v=P("prequential-beta",y),w=P("prequential-beta",z),b=P("beta-model-evidence",{a[0],a[1],double(s),double(n-s),double(t),double(m-t)});return {u[0],b[0],v[0]+w[0],b[1],b[2]};
    }
    if(name=="fir-parseval-chain"){
        check(a.size()>=2);int n=integer(a[0],2,128),m=integer(a[1],1,n);check(a.size()==2u+n+m);V x{double(n)},y{double(n)};for(int i=0;i<n;i++)x.push_back(a[2+i]);double time=0;for(int i=0;i<n;i++){double z=0;for(int j=0;j<m;j++)z+=a[2+n+j]*a[2+(i-j+n)%n];y.push_back(z);time+=z*z/n;}auto f=P("dft-parseval",x),g=P("dft-parseval",y);double v=0;for(int k=0;k<n;k++){V h{double(m),2*pi()*std::min(k,n-k)/n};h.insert(h.end(),a.begin()+2+n,a.end());v+=f[k]*P("fir-response",h)[3];}return {time,v,time-v,g[0]};
    }
    if(name=="phase-shift-energy"){
        check(a.size()==3);int n=integer(a[0],4,128),k=integer(a[1],1,(n-1)/2),d=integer(a[2],0,n-1);V x{double(n),double(k)},y=x,z{double(n),double(k)};for(int i=0;i<n;i++){double v=.4+std::cos(2*pi()*k*i/n);x.push_back(v);z.push_back(v);}for(int i=0;i<n;i++){double v=.4+std::cos(2*pi()*k*((i-d+n)%n)/n);x.push_back(v);y.push_back(v);}auto c=P("cross-phase",x),u=P("one-sided-bands",z),v=P("one-sided-bands",y);double w=2*pi()*k*d/n;return {c[0],c[1],std::cos(c[4]),std::sin(c[4]),std::cos(w),std::sin(w),u[3],v[3]};
    }
    if(name=="coherence-scale-invariance"){
        check(a.size()>=6);int n=integer(a[0],4,128);check(a.size()==6+2u*n&&a[4]!=0&&a[5]!=0);V x(a.begin(),a.begin()+4),y=x;for(int i=0;i<2*n;i++){x.push_back(a[6+i]);y.push_back(a[6+i]*(i<n?a[4]:a[5]));}auto p=P("welch-coherence",x),q=P("welch-coherence",y);return {p[4],q[4],p[0],q[0]/sq(a[4]),p[1],q[1]/sq(a[5]),std::hypot(p[2],p[3]),std::hypot(q[2],q[3])/std::abs(a[4]*a[5])};
    }
    if(name=="digital-atom-recovery"){
        check(a.size()>=4);int n=integer(a[0],3,40),i=integer(a[1],1,n-2);check(a.size()==4+2u*n);V x{double(n)},y{double(n),double(i)},z{double(n),a[2]};x.insert(x.end(),a.begin()+3,a.end());y.insert(y.end(),a.begin()+3,a.end());z.insert(z.end(),a.begin()+3,a.end());auto p=M("call-strip-atoms",x),q=M("digital-secant-bounds",y),r=M("call-quantile-es",z);return {p[i],q[2],q[0],q[1],r[0],r[1],p[n]};
    }
    if(name=="implied-variance-repricing"){
        check(a.size()>=2);int n=integer(a[0],3,40);check(a.size()==2+2u*n);auto q=M("call-strip-atoms",a);V x{double(n),2};x.insert(x.end(),a.begin()+1,a.end());auto r=M("call-power-moment",x);double F=q[n],v=0;for(int j=0;j<n;j++)v+=q[j]*sq(a[2+j]-F);return {F,r[0],r[1],r[0]-F*F,v,q[n+1]};
    }
    if(name=="parity-payoff-chain"){
        check(a.size()>=2);int n=integer(a[0],3,40);check(a.size()==2+3u*n);V x(a.begin(),a.begin()+2+2*n);auto q=M("call-strip-atoms",x),v=M("convex-payoff-replication",a);double D=a[1],F=q[n];V z{double(n)};z.insert(z.end(),a.begin()+2,a.begin()+2+2*n);for(int i=0;i<n;i++)z.push_back(std::max(0.0,a[2+n+i]-D*(F-a[2+i])));auto r=M("put-call-parity-fit",z);return {D,r[0],F,r[2],v[0],v[1],r[3]};
    }
    if(name=="float-cap-active-share"){
        check(a.size()>=2);int n=integer(a[0],2,100);check(a.size()==2+4u*n);V x{double(n)},y{double(n),a[1]};x.insert(x.end(),a.begin()+2,a.begin()+2+3*n);auto b=M("float-weights",x);for(int i=0;i<n;i++)y.push_back(a[2+i]*a[2+n+i]*a[2+2*n+i]);auto w=M("capped-proportional-weights",y);double h=0,s=0;V z{double(n)};z.insert(z.end(),b.begin()+1,b.begin()+1+n);z.insert(z.end(),w.begin(),w.begin()+n);z.insert(z.end(),a.begin()+2+3*n,a.end());z.push_back(0);z.push_back(0);for(int i=0;i<n;i++){h+=sq(w[i]);s+=std::abs(w[i]-b[1+i])/2;}auto r=M("tracking-residual",z);return {b[n+1],h,s,r[0],r[1],r[2]};
    }
    if(name=="index-event-return"){
        check(a.size()>=2);int n=integer(a[0],1,100);check(a.size()==2+4u*n);V x(a.begin(),a.begin()+2+2*n);auto d=M("divisor-continuity",x);V z{double(n)};for(int i=0;i<n;i++)z.push_back(1);for(int i=0;i<n;i++)z.push_back(1+a[2+2*n+i]);for(int i=0;i<n;i++)z.push_back(a[2+3*n+i]);z.insert(z.end(),a.begin()+2+n,a.begin()+2+2*n);auto r=M("price-total-return",z);return {d[0],d[2],r[4]/d[1],r[0],r[1],r[2]};
    }
    if(name=="rebalance-cost-covariance"){
        check(a.size()>=2);int n=integer(a[0],2,100);double c=a[1];check(a.size()==2+3u*n&&c>=0&&c<=1);V x{double(n)};x.insert(x.end(),a.begin()+2,a.end());auto v=M("rebalance-drift",x);double g=0,h=0,s=0;for(int i=0;i<n;i++){double w=a[2+i],r=1+a[2+n+i],z=1+a[2+2*n+i];g+=w*r;h+=w*z;s+=w*r*z;}return {v[0],v[1],v[1]*(1-c*v[3]),v[3],v[2],g*h-s};
    }
    if(name=="book-trade-cost"){
        check(a.size()>=4);int n=integer(a[0],1,100);check(a.size()==4+2u*n&&a[3]>0);V x{double(n),a[1],a[2]};x.insert(x.end(),a.begin()+4,a.end());auto z=M("depth-elasticity",x),v=M("spread-impact-decomposition",{1,z[1],a[1],a[3],1,z[0]});return {z[0],z[1],z[3],z[2],v[0],v[1],v[2]};
    }
    if(name=="roll-direction-model"){
        check(a.size()==3);double m=a[0],c=a[1];int n=integer(a[2],6,200);check(n%2==0&&m>c&&c>0);V x{double(n)};for(int i=0;i<n;i++)x.push_back(m+(i%2?c:-c));auto v=M("roll-spread",x),q=M("time-weighted-spread",{1,m-c,m+c,1});return {q[0],v[1],v[0],2*c,v[1]/q[0]};
    }
    if(name=="liquidity-unit-scaling"){
        check(a.size()>=2);int n=integer(a[0],2,200);double s=a[1];check(s>0&&a.size()==2+5u*n);V x{double(n)},y=x,z=x,w=x;for(int i=0;i<3*n;i++){double v=a[2+i];x.push_back(v);y.push_back(i<2*n?s*v:v);}for(int i=0;i<2*n;i++){double v=a[2+3*n+i];z.push_back(v);w.push_back(i<n?v:s*v);}auto p=M("time-weighted-spread",x),q=M("time-weighted-spread",y),b=M("amihud-aggregation",z),c=M("amihud-aggregation",w);return {p[0],q[0],p[1],q[1],b[0],c[0],b[0]/s};
    }
    if(name=="ate-regret-chain"){
        check(a.size()==7);V x(a.begin(),a.begin()+6);auto b=M("randomized-ate-bounds",x),r=M("minimax-regret-interval",{b[0],b[1],a[6]});return {b[0],b[1],r[0],r[1],r[2],r[3]};
    }
    if(name=="missing-sensitivity-nesting"){
        check(a.size()>=6);int N=integer(a[0],1,1000),n=integer(a[1],1,N);check(a.size()==6u+n);V x(a.begin(),a.begin()+4);x.insert(x.end(),a.begin()+6,a.end());auto b=M("bounded-missing-mean",x);double m=std::accumulate(a.begin()+6,a.end(),0.0)/n;auto s=M("pattern-mixture-shift",{double(n)/N,m,a[4],a[5],a[2],a[3]});return {b[0],b[1],s[0],s[1],b[2],s[1]-s[0]};
    }
    if(name=="lee-affine-equivariance"){
        check(a.size()>=6);int n=integer(a[0],1,200),m=integer(a[1],1,200);check(a.size()==6u+n+m&&a[4]>0);V x(a.begin(),a.begin()+4),y=x;for(int i=0;i<n+m;i++){x.push_back(a[6+i]);y.push_back(a[4]*a[6+i]+a[5]);}auto p=M("lee-fractional-trim",x),q=M("lee-fractional-trim",y);return {p[0],p[1],q[0],q[1],a[4]*p[0],a[4]*p[1],p[5]};
    }
    throw std::invalid_argument("unknown experiment");
}
int main(int argc,char** argv){
    try{
        check(argc>=2);
        V a;
        for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);check(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}
        auto o=experiment(argv[1],a);
        std::cout<<std::setprecision(17);
        for(size_t i=0;i<o.size();i++){check(std::isfinite(o[i]));if(i)std::cout<<',';std::cout<<o[i];}
        std::cout<<'\n';
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
