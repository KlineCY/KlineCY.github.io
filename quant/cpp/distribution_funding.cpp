#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using V=std::vector<double>;
void check(bool v){if(!v)throw std::invalid_argument("input outside documented domain");}
int integer(double x,int lo,int hi){check(x>=lo&&x<=hi&&x==std::floor(x));return static_cast<int>(x);}
bool prob(double x){return x>=0&&x<=1;}
double sq(double x){return x*x;}
int sign(double x){return (x>0)-(x<0);}
double expint(double k,double a,double b){return k==0?b-a:std::exp(k*a)*std::expm1(k*(b-a))/k;}
V ranks(const V& x){
    std::vector<int> idx(x.size());
    for(size_t i=0;i<x.size();i++)idx[i]=static_cast<int>(i);
    std::sort(idx.begin(),idx.end(),[&](int i,int j){return x[i]<x[j];});
    V r(x.size());
    for(size_t i=0;i<idx.size();){
        size_t j=i+1;
        while(j<idx.size()&&x[idx[j]]==x[idx[i]])j++;
        for(size_t k=i;k<j;k++)r[idx[k]]=(i+j+1)/2.0;
        i=j;
    }
    return r;
}
V compute(const std::string& name,const V& a){
    check(!a.empty());
    if(name=="spearman-ties"){
        int n=integer(a[0],2,200); check(a.size()==1+2u*n); V x(a.begin()+1,a.begin()+1+n),y(a.begin()+1+n,a.end()); auto r=ranks(x),s=ranks(y); double u=0,v=0,w=0,m=(n+1)/2.0; for(int i=0;i<n;i++){u+=(r[i]-m)*(s[i]-m);v+=sq(r[i]-m);w+=sq(s[i]-m);} check(v>0&&w>0); return {u/std::sqrt(v*w),v,w};
    }
    if(name=="kendall-b"){
        int n=integer(a[0],2,200); check(a.size()==1+2u*n);double c=0,d=0,tx=0,ty=0,b=0; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int x=sign(a[1+i]-a[1+j]),y=sign(a[1+n+i]-a[1+n+j]); if(!x&&!y)b++;else if(!x)tx++;else if(!y)ty++;else if(x==y)c++;else d++;}check((c+d+tx)*(c+d+ty)>0);return {(c-d)/std::sqrt((c+d+tx)*(c+d+ty)),c,d,tx,ty,b};
    }
    if(name=="empirical-copula"){
        int n=integer(a[0],2,200);check(a.size()==3+2u*n&&prob(a[1])&&prob(a[2]));V x(a.begin()+3,a.begin()+3+n),y(a.begin()+3+n,a.end());auto r=ranks(x),s=ranks(y);double p=0,q=0,b=0;for(int i=0;i<n;i++){bool u=r[i]/(n+1)<=a[1],v=s[i]/(n+1)<=a[2];p+=u;q+=v;b+=u&&v;}p/=n;q/=n;b/=n;return {b,p,q,std::max(0.0,p+q-1),std::min(p,q)};
    }
    if(name=="tail-overlap"){
        int n=integer(a[0],2,200);check(a.size()==2+2u*n&&a[1]>0&&a[1]<.5);double l=0,u=0,jl=0,ju=0;for(int i=0;i<n;i++){double x=a[2+i],y=a[2+n+i];check(prob(x)&&prob(y));if(x<=a[1]){l++;jl+=y<=a[1];}if(x>1-a[1]){u++;ju+=y>1-a[1];}}check(l>0&&u>0);return {jl/n,jl/l,ju/n,ju/u};
    }
    if(name=="clayton"){
        check(a.size()==3&&a[0]>=.01&&a[0]<=.99&&a[1]>=.01&&a[1]<=.99&&a[2]>=.05&&a[2]<=10);double u=a[0],v=a[1],t=a[2],A=std::pow(u,-t)+std::pow(v,-t)-1,C=std::pow(A,-1/t);return {C,(1+t)*std::pow(u*v,-t-1)*std::pow(A,-2-1/t),std::pow(u,-t-1)*std::pow(A,-1/t-1),t/(t+2),std::pow(2,-1/t)};
    }
    if(name=="clayton-inverse"){
        check(a.size()==3&&a[0]>=.01&&a[0]<=.99&&a[1]>=.01&&a[1]<=.99&&a[2]>=.05&&a[2]<=10);double u=a[0],p=a[1],t=a[2],v=std::pow(1+std::pow(u,-t)*std::expm1(-t/(1+t)*std::log(p)),-1/t);double C=std::pow(std::pow(u,-t)+std::pow(v,-t)-1,-1/t);return {v,std::pow(C/u,1+t)};
    }
    if(name=="hill"){
        int n=integer(a[0],2,500);check(a.size()==2u+n);int k=integer(a[1],1,n-1);V x(a.begin()+2,a.end());for(double v:x)check(v>0);std::sort(x.begin(),x.end());double t=x[n-k-1],s=0;for(int i=n-k;i<n;i++)s+=std::log(x[i]/t);s/=k;check(s>0);return {s,1/s,t};
    }
    if(name=="mean-excess"){
        int n=integer(a[0],2,500);check(a.size()==2u+n);double u=a[1],s=0,m=0;int k=0;for(int i=2;i<n+2;i++)if(a[i]>u){double v=a[i]-u;k++;s+=v;m+=v*v;}check(k>=2);return {double(k),double(k)/n,s/k,std::sqrt(std::max(0.0,(m-s*s/k)/(k-1)))};
    }
    if(name=="gpd-quantile"){
        check(a.size()==4);double x=a[0],b=a[1],z=a[2],p=a[3];check(x>=-.5&&x<=.9&&b>0&&z>=0&&1+x*z/b>0&&p>0&&p<1);auto ls=[&](double q){return x==0?-q/b:-std::log1p(x*q/b)/x;};double q=x==0?-b*std::log1p(-p):b*std::expm1(-x*std::log1p(-p))/x;return {-std::expm1(ls(z)),std::exp(ls(z)),q,-std::expm1(ls(q))};
    }
    if(name=="pot-var-es"){
        check(a.size()==5);double u=a[0],p=a[1],x=a[2],b=a[3],q=a[4];check(p>0&&p<=1&&q>1-p&&q<1&&x>=-.5&&x<=.9&&b>0);double l=std::log(p/(1-q)),e=x==0?b*l:b*std::expm1(x*l)/x,v=u+e,m=(b+x*e)/(1-x);return {v,v+m,m};
    }
    if(name=="gpd-moments"){
        int n=integer(a[0],2,500);check(a.size()==1u+n);double m=0,v=0,zmax=0;for(int i=1;i<=n;i++){check(a[i]>=0);m+=a[i];zmax=std::max(zmax,a[i]);}m/=n;for(int i=1;i<=n;i++)v+=sq(a[i]-m);v/=n;check(m>0&&v>0);double x=.5*(1-m*m/v),b=m*(1-x);check(1+x*zmax/b>0);return {x,b,m,v};
    }
    if(name=="gpd-threshold-stability"){
        check(a.size()==4);double x=a[0],b=a[1],h=a[2],z=a[3];check(x>=-.5&&x<=.9&&b>0&&h>=0&&z>=0&&1+x*(h+z)/b>0);auto sf=[&](double s,double v){return std::exp(x==0?-v/s:-std::log1p(x*v/s)/x);};double bh=b+x*h;return {bh,sf(b,h),sf(b,h+z),sf(b,h)*sf(bh,z)};
    }
    if(name=="partial-moments"){
        int n=integer(a[0],2,500);check(a.size()==2u+n);double t=a[1],u=0,l=0,q=0,m=0;for(int i=2;i<n+2;i++){double d=a[i]-t;u+=std::max(d,0.0);l+=std::max(-d,0.0);q+=sq(std::max(-d,0.0));m+=a[i];}check(l>0);return {u/n,l/n,q/n,u/l,m/n};
    }
    if(name=="expectile"){
        int n=integer(a[0],2,500);check(a.size()==2u+n&&a[1]>0&&a[1]<1);double t=a[1];V x(a.begin()+2,a.end());auto f=[&](double e){double v=0;for(double z:x)v+=z>=e?t*(z-e):(1-t)*(z-e);return v/n;};double l=*std::min_element(x.begin(),x.end()),h=*std::max_element(x.begin(),x.end());for(int i=0;i<100;i++){double m=(l+h)/2;if(f(m)>0)l=m;else h=m;}double e=(l+h)/2,q=0;for(double z:x)q+=(z>=e?t:1-t)*sq(z-e);return {e,f(e),q/n};
    }
    if(name=="spectral-power"){
        int n=integer(a[0],2,500);check(a.size()==2u+n&&a[1]>=1&&a[1]<=20);double p=a[1],s=0,w=0,lo=1,hi=0;V x(a.begin()+2,a.end());std::sort(x.begin(),x.end());for(int i=1;i<=n;i++){double q=std::pow(double(i)/n,p)-std::pow(double(i-1)/n,p);s+=q*x[i-1];w+=q;lo=std::min(lo,q);hi=std::max(hi,q);}return {s,w,lo,hi};
    }
    if(name=="stop-loss"){
        int n=integer(a[0],2,500);check(a.size()==2u+n&&a[1]>=0);double d=a[1],s=0,m=0,k=0;for(int i=2;i<n+2;i++){check(a[i]>=0);s+=std::max(a[i]-d,0.0);m+=std::min(a[i],d);k+=a[i]>d;}return {s/n,k/n,k?s/k:0,m/n};
    }
    if(name=="layer-premium"){
        int n=integer(a[0],2,500);check(a.size()==3u+n&&a[1]>=0&&a[2]>0);double d=a[1],w=a[2],s=0,k=0,h=0;for(int i=3;i<n+3;i++){check(a[i]>=0);s+=std::clamp(a[i]-d,0.0,w);k+=a[i]>=d+w;h+=a[i]>d;}return {s/n,w-s/n,k/n,h/n};
    }
    if(name=="stochastic-dominance"){
        int n=integer(a[0],2,200);check(a.size()==1+2u*n);V x(a.begin()+1,a.begin()+1+n),y(a.begin()+1+n,a.end());std::sort(x.begin(),x.end());std::sort(y.begin(),y.end());int i=0,j=0,mn=0,mx=0;while(i<n||j<n){double z=i==n?y[j]:j==n?x[i]:std::min(x[i],y[j]);while(i<n&&x[i]<=z)i++;while(j<n&&y[j]<=z)j++;mn=std::min(mn,i-j);mx=std::max(mx,i-j);}return {double(mx)/n,double(mn)/n,double(mn>=0),double(mx<=0)};
    }
    if(name=="midpoint-exp"){
        check(a.size()==4);double k=a[0],l=a[1],r=a[2];int n=integer(a[3],1,10000);check(std::abs(k)<=5&&l>=-3&&l<r&&r<=3);auto f=[&](int m){double h=(r-l)/m,s=0;for(int i=0;i<m;i++)s+=std::exp(k*(l+(i+.5)*h));return s*h;};double e=expint(k,l,r),q=f(n);return {q,e,std::abs(q-e),std::abs(f(2*n)-e)};
    }
    if(name=="simpson-richardson"){
        check(a.size()==4);double k=a[0],l=a[1],r=a[2];int n=integer(a[3],2,10000);check(n%2==0&&std::abs(k)<=5&&l>=-3&&l<r&&r<=3);auto f=[&](int m){double h=(r-l)/m,s=std::exp(k*l)+std::exp(k*r);for(int i=1;i<m;i++)s+=(i%2?4:2)*std::exp(k*(l+i*h));return h*s/3;};double q=f(n),qq=f(2*n);return {q,qq,(16*qq-q)/15,expint(k,l,r)};
    }
    if(name=="legendre3"){
        check(a.size()==8&&a[0]>=-3&&a[0]<a[1]&&a[1]<=3);for(int i=2;i<8;i++)check(std::abs(a[i])<=100);double l=a[0],r=a[1],m=(l+r)/2,h=(r-l)/2,z=std::sqrt(.6);auto f=[&](double x){double s=0;for(int i=7;i>=2;i--)s=s*x+a[i];return s;};double q=h*(5*f(m-h*z)+8*f(m)+5*f(m+h*z))/9,e=0;for(int i=0;i<6;i++)e+=a[i+2]*(std::pow(r,i+1)-std::pow(l,i+1))/(i+1);return {q,e,std::abs(q-e)};
    }
    if(name=="hermite3"){
        check(a.size()==3&&std::abs(a[0])<=3&&a[1]>=0&&a[1]<=2&&std::abs(a[2])<=2);double m=a[0],s=a[1],k=a[2],z=std::sqrt(3.0)*s;double q=(std::exp(k*(m-z))+4*std::exp(k*m)+std::exp(k*(m+z)))/6,e=std::exp(k*m+sq(k*s)/2);return {q,e,std::abs(q-e)};
    }
    if(name=="chebyshev"){
        check(a.size()==2);int n=integer(a[0],1,200),m=integer(a[1],0,20);double p=std::acos(-1.0),q=0;for(int j=1;j<=n;j++)q+=std::pow(std::cos((2*j-1)*p/(2*n)),m)*p/n;double e=m%2?0:p;for(int j=2;j<=m&&m%2==0;j+=2)e*=double(j-1)/j;return {q,e,std::abs(q-e)};
    }
    if(name=="coupon-integral"){
        int n=integer(a[0],1,100);check(a.size()==3u+n&&a[1]>0&&a[1]<=1);double h=a[1],c=a.back();check(c>=0&&c<=1);double d=1,s=0;for(int i=0;i<n;i++){double r=a[2+i];check(std::abs(r)<=.5);s+=c*d*(r==0?h:-std::expm1(-r*h)/r);d*=std::exp(-r*h);}return {s+d,s,d,n*h};
    }
    if(name=="cross-quotes"){
        check(a.size()==6&&a[0]>0&&a[2]>0&&a[4]>0&&a[0]<=a[1]&&a[2]<=a[3]&&a[4]<=a[5]);double b=a[0]*a[2],s=a[1]*a[3];return {b,s,a[4]/s,b/a[5]};
    }
    if(name=="cip-basis"){
        check(a.size()==5&&a[0]>0&&a[1]>0&&a[4]>0);double s=a[0],f=a[1],rd=a[2],rf=a[3],t=a[4],d=1+rd*t,g=1+rf*t;check(d>0&&g>0);double z=(f/s*g-1)/t;return {s*d/g,f-s,z,z-rd};
    }
    if(name=="cip-bounds"){
        check(a.size()==9);double sb=a[0],sa=a[1],t=a[6],fb=a[7],fa=a[8];check(sb>0&&sb<=sa&&fb>0&&fb<=fa&&a[2]<=a[3]&&a[4]<=a[5]&&t>0);double dl=1+a[2]*t,db=1+a[3]*t,fl=1+a[4]*t,fbr=1+a[5]*t;check(dl>0&&db>0&&fl>0&&fbr>0);return {sb*dl/fbr,sa*db/fl,fb*fl/sa-db,dl-fa*fbr/sb};
    }
    if(name=="forward-mtm"){
        check(a.size()==5&&*std::min_element(a.begin(),a.end())>0);double q=a[0],k=a[1],s=a[2],d=a[3],f=a[4];double v=q*s*f,w=q*k*d;return {v-w,s*f/d,v,w};
    }
    if(name=="foreign-hedge"){
        check(a.size()==5&&a[0]>0&&a[1]>0&&a[3]>0&&a[2]>=-1&&a[4]>=0&&a[4]<=2);double s=a[0],v=a[1],r=a[2],f=a[3],h=a[4],u=(1+r)*v/s-1,p=h*(f-v)/s;return {u,p,u+p,1+r-h};
    }
    if(name=="fx-roll"){
        int n=integer(a[0],1,100);check(a.size()==2+4u*n&&a[1]>0);double w=a[1],u=w,m=w;for(int i=0;i<n;i++){double r=a[2+i],s=a[2+n+i],f=a[2+2*n+i],h=a[2+3*n+i];check(r>=-1&&s>0&&f>0&&h>=0&&h<=1);double g=(1+r-h)*s+h*f;check(g>=0);w*=g;u*=(1+r)*s;m=std::min(m,w);}return {w,u,m};
    }
    if(name=="psa-age"){
        check(a.size()==3);int t=integer(a[0],1,600),n=integer(a[1],1,600);double p=a[2];check(p>=0&&p<=10);auto c=[&](int j){return p*std::min(.002*j,.06);};double z=0;for(int j=0;j<n;j++)z+=std::log1p(-c(t+j))/12;return {c(t),c(t+n-1),-std::expm1(std::log1p(-c(t))/12),-std::expm1(std::log1p(-c(t+n-1))/12),std::exp(z)};
    }
    if(name=="arm-caps"){
        check(a.size()>=7&&a.size()<=106);double r0=a[0],c1=a[1],c2=a[2],cl=a[3],f=a[4],m=a[5];check(r0>=0&&r0<=1&&c1>=0&&c2>=0&&cl>=0&&cl<=1&&f>=0&&f<=r0&&std::abs(m)<=1);V out;double r=r0;for(size_t i=6;i<a.size();i++){check(std::abs(a[i])<=1);double c=i==6?c1:c2,l=std::max({f,r0-cl,r-c}),u=std::min(r0+cl,r+c);r=std::clamp(a[i]+m,l,u);out.push_back(r);}return out;
    }
    if(name=="arm-recast"){
        check(a.size()==4&&a[0]>0&&a[2]>=0&&a[2]<=1);int n=integer(a[1],1,600),k=integer(a[3],0,n);double B=a[0],b=B,r=a[2]/12,A=r==0?B/n:B*r/(-std::expm1(-n*std::log1p(r))),I=0;for(int j=0;j<k;j++){double i=b*r;I+=i;b=std::max(0.0,b-(j==n-1?b:A-i));}return {A,b,B-b,I};
    }
    if(name=="competing-exits"){
        check(a.size()==5);double d=a[0],p=a[1],t=a[2],b=a[3],g=a[4];check(d>=0&&p>=0&&d+p<=20&&t>0&&t<=10&&b>0&&prob(g));double l=d+p,s=std::exp(-l*t),h=l==0?t:-std::expm1(-l*t)/l,D=b*d*h,P=b*p*h;return {b*s,D,P,D*g,D*(1-g)};
    }
    if(name=="reserve-waterfall"){
        check(a.size()==4&&*std::min_element(a.begin(),a.end())>=0&&a[0]<=a[3]);double r=a[0],e=a[1],l=a[2],k=a[3],x=std::min(e,l),y=std::min(r,l-x),z=l-x-y,d=std::min(e-x,k-r+y);return {x,y,z,d,r-y+d,e-x-d};
    }
    if(name=="servicing-strip"){
        check(a.size()==6&&a[0]>0&&a[2]>=0&&a[3]>=0&&prob(a[4])&&a[5]>=-.1&&a[5]<=1);int n=integer(a[1],1,600);double b=a[0],q=a[4]==1?0:std::exp(std::log1p(-a[4])/12),f=0,c=0,p=0;for(int t=1;t<=n;t++){double d=std::pow(1+a[5]/12,-t);f+=a[2]*b*d/12;c+=a[3]*b*d/12;double end=(b-b/(n-t+1))*q;p+=b-end;b=end;}return {f,c,f-c,p};
    }
    throw std::invalid_argument("unknown method");
}
#ifndef DISTRIBUTION_FUNDING_LIBRARY
int main(int argc,char** argv){
    try{
        if(argc<2)throw std::invalid_argument("method and numeric inputs required");
        V a;
        for(int i=2;i<argc;i++){
            size_t pos=0;
            double v=std::stod(argv[i],&pos);
            check(pos==std::string(argv[i]).size()&&std::isfinite(v)&&std::abs(v)<=1e12);
            a.push_back(v);
        }
        V out=compute(argv[1],a);
        for(double v:out)check(std::isfinite(v));
        std::cout<<std::setprecision(17);
        for(size_t i=0;i<out.size();i++){if(i)std::cout<<',';std::cout<<out[i];}
        std::cout<<'\n';
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
#endif
