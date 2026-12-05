#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using V=std::vector<double>;
V compute(const std::string&,const V&);
void check(bool);
int integer(double,int,int);
bool prob(double);
double expint(double,double,double);
V experiment(const std::string& name,const V& a){
    if(name=="clayton-tail-path"){
        check(a.size()==3);double t=a[0],u=a[1],p=a[2];auto c=compute("clayton",{u,u,t}),v=compute("clayton-inverse",{u,p,t});return {c[0]/u,c[4],v[0],v[1],u};
    }
    if(name=="rank-transform"){
        check(a.size()>=2);int n=integer(a[0],2,200);check(a.size()==2+2u*n);V x{double(n)},z{double(n)},c{double(n),a[1],a[1]},d=c;for(int i=0;i<2*n;i++){double v=a[2+i],w=i<n?3*v+7:v*v*v;x.push_back(v);z.push_back(w);c.push_back(v);d.push_back(w);}return {compute("spearman-ties",x)[0],compute("spearman-ties",z)[0],compute("kendall-b",x)[0],compute("kendall-b",z)[0],compute("empirical-copula",c)[0],compute("empirical-copula",d)[0]};
    }
    if(name=="pot-threshold-invariance"){
        check(a.size()==6);double u=a[0],p=a[1],x=a[2],b=a[3],h=a[4],q=a[5];auto z=compute("gpd-threshold-stability",{x,b,h,0}),v=compute("pot-var-es",{u,p,x,b,q}),w=compute("pot-var-es",{u+h,p*z[1],x,z[0],q});return {v[0],v[1],w[0],w[1],p*z[1],z[0]};
    }
    if(name=="pareto-grid"){
        check(a.size()==3&&a[0]>0&&a[0]<1);double x=a[0];int n=integer(a[1],3,500),k=integer(a[2],2,n-1);V h{double(n),double(k)},m{double(n),0};for(int i=0;i<n;i++){double v=std::pow((n-i-.5)/n,-x);h.push_back(v);m.push_back(v);}auto z=compute("hill",h);m[1]=z[2];auto e=compute("mean-excess",m);return {z[0],z[2],e[2],x*z[2]/(1-x),e[1]};
    }
    if(name=="expectile-omega"){
        check(a.size()>=2);int n=integer(a[0],2,500);check(a.size()==2u+n);auto e=compute("expectile",a);V b=a;b[1]=e[0];auto z=compute("partial-moments",b);return {e[0],z[0],z[1],z[3],(1-a[1])/a[1],e[1]};
    }
    if(name=="layer-telescope"){
        check(a.size()>=3);int n=integer(a[0],2,500);check(a.size()==3u+n&&a[1]>0&&a[2]>a[1]);V x{double(n),0,a[1]},y{double(n),a[1],a[2]-a[1]},z{double(n),a[2]},w{double(n),a[1]};double m=0;for(int i=3;i<n+3;i++){x.push_back(a[i]);y.push_back(a[i]);z.push_back(a[i]);w.push_back(a[i]);m+=a[i];}double p=compute("layer-premium",x)[0],q=compute("layer-premium",y)[0],r=compute("stop-loss",z)[0];return {p,q,r,p+q+r,m/n,compute("stop-loss",w)[0]};
    }
    if(name=="quadrature-convergence"){
        check(a.size()==4);auto m=compute("midpoint-exp",a),s=compute("simpson-richardson",a);return {m[2],m[3],std::abs(s[0]-s[3]),std::abs(s[1]-s[3]),std::abs(s[2]-s[3]),s[3]};
    }
    if(name=="coupon-piecewise"){
        check(a.size()==4);double r=a[0],h=a[2],c=a[3];int n=integer(a[1],1,100);V x{double(n),h};for(int i=0;i<n;i++)x.push_back(r);x.push_back(c);auto p=compute("coupon-integral",x);double T=n*h,e=c*expint(-r,0,T),d=std::exp(-r*T);return {p[1],e,p[2],d,p[0],e+d};
    }
    if(name=="cip-mtm-chain"){
        check(a.size()==7&&a[0]>0&&a[3]>0&&a[4]>=0&&a[4]<1&&a[5]>=0&&a[6]>0);double s=a[0],d=a[1],f=a[2],t=a[3],e=a[4],w=a[5],k=a[6];check(1+d*t>0&&1+f*t>0);double F=s*(1+d*t)/(1+f*t);auto b=compute("cip-bounds",{s*(1-e),s*(1+e),d-w,d+w,f-w,f+w,t,F,F}),v=compute("forward-mtm",{1,k,s,1/(1+d*t),1/(1+f*t)}),z=compute("cip-basis",{s,F,d,f,t});return {F,b[0],b[1],v[0],v[1],z[3]};
    }
    if(name=="hedge-path"){
        check(a.size()>=2);int n=integer(a[0],1,100);check(a.size()==2+4u*n);auto p=compute("fx-roll",a);double w=a[1],last=0;for(int i=0;i<n;i++){auto z=compute("foreign-hedge",{1,a[2+n+i],a[2+i],a[2+2*n+i],a[2+3*n+i]});last=z[2];w*=1+last;}return {p[0],w,p[1],p[2],last};
    }
    if(name=="arm-loan-path"){
        check(a.size()>=9&&a[0]>0);int n=integer(a[1],1,600);V x(a.begin()+2,a.end());auto rates=compute("arm-caps",x);check(rates.size()<=static_cast<size_t>(n));double b=a[0],p=0,i=0,A=0,m=0;for(size_t j=0;j<rates.size();j++){auto z=compute("arm-recast",{b,double(n)-double(j),rates[j],1});b=z[1];p+=z[2];i+=z[3];A+=z[0];m=std::max(m,z[0]);}return {b,p,i,A,rates.front(),rates.back(),m};
    }
    if(name=="credit-reserve-chain"){
        check(a.size()>=5&&a[0]>0);int n=integer(a[4],1,100);check(a.size()==5+4u*n&&a[1]>=0&&a[1]<=a[2]);double b=a[0],r=a[1],d=0,p=0,l=0,rec=0,u=0,dist=0,abs=0;for(int j=0;j<n;j++){auto z=compute("competing-exits",{a[5+j],a[5+n+j],a[3],b,a[5+2*n+j]});b=z[0];d+=z[1];p+=z[2];l+=z[3];rec+=z[4];auto w=compute("reserve-waterfall",{r,a[5+3*n+j],z[3],a[2]});r=w[4];u+=w[2];dist+=w[5];abs+=w[0];}return {b,d,p,l,rec,r,u,dist,abs};
    }
    throw std::invalid_argument("unknown experiment");
}
int main(int argc,char** argv){
    try{
        check(argc>=2);
        V a;
        for(int i=2;i<argc;i++){
            size_t p=0;
            double x=std::stod(argv[i],&p);
            check(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e12);
            a.push_back(x);
        }
        V result=experiment(argv[1],a);
        std::cout<<std::setprecision(17);
        for(size_t i=0;i<result.size();i++){
            check(std::isfinite(result[i]));
            if(i)std::cout<<',';
            std::cout<<result[i];
        }
        std::cout<<'\n';
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
