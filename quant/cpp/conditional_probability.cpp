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
void check(bool b){if(!b)throw std::invalid_argument("input outside documented domain");}
int integer(double x,int l,int r){check(x>=l&&x<=r&&x==std::floor(x));return static_cast<int>(x);}
bool prob(double x){return x>=0&&x<=1;}
double sq(double x){return x*x;}
double pi(){return std::acos(-1.0);}
void pmf(const V& p){check(!p.empty());double s=0;for(double x:p){check(prob(x));s+=x;}check(std::abs(s-1)<1e-10);}
double entropy(const V& p){double h=0;for(double x:p)if(x>0)h-=x*std::log(x);return h;}
double lbeta(double a,double b){return std::lgamma(a)+std::lgamma(b)-std::lgamma(a+b);}
double lchoose(int n,int k){return std::lgamma(n+1)-std::lgamma(k+1)-std::lgamma(n-k+1);}
std::complex<double> dft(const V& x,int k){std::complex<double>z=0;for(size_t t=0;t<x.size();t++){double w=-2*pi()*k*double(t)/x.size();z+=x[t]*std::complex<double>(std::cos(w),std::sin(w));}return z;}
V probability(const std::string& name,const V& a){
    check(!a.empty());
    if(name=="poisson-binomial"){
        int n=integer(a[0],1,12);check(a.size()==1u+n);V f(n+1);f[0]=1;double m=0,v=0;for(int i=1;i<=n;i++){double p=a[i];check(prob(p));for(int k=i;k>=1;k--)f[k]=(1-p)*f[k]+p*f[k-1];f[0]*=1-p;m+=p;v+=p*(1-p);}f.push_back(m);f.push_back(v);return f;
    }
    if(name=="weighted-bernoulli"){
        int n=integer(a[0],1,10);check(a.size()==1+2u*n);int total=0;std::vector<int>w;for(int i=0;i<n;i++){check(prob(a[1+i]));w.push_back(integer(a[1+n+i],1,20));total+=w.back();}V f(total+1);f[0]=1;int top=0;double m=0,v=0;for(int i=0;i<n;i++){int z=w[i];double p=a[1+i];top+=z;for(int j=top;j>=0;j--)f[j]=(1-p)*f[j]+(j>=z?p*f[j-z]:0);m+=z*p;v+=z*z*p*(1-p);}f.push_back(m);f.push_back(v);return f;
    }
    if(name=="compound-poisson"){
        check(a.size()>=3);double l=a[0];int K=integer(a[1],1,40),m=integer(a[2],1,8);check(a.size()==3u+m&&l>=0&&l<=8);V q(a.begin()+3,a.end());pmf(q);V f(K+1);f[0]=std::exp(-l);double u=0,v=0;for(int j=1;j<=m;j++){u+=j*q[j-1];v+=j*j*q[j-1];}for(int k=1;k<=K;k++)for(int j=1;j<=std::min(k,m);j++)f[k]+=l*j*q[j-1]*f[k-j]/k;double s=std::accumulate(f.begin(),f.end(),0.0);f.push_back(std::max(0.0,1-s));f.push_back(l*u);f.push_back(l*v);return f;
    }
    if(name=="convolution-cdf"){
        check(a.size()>=2);int n=integer(a[0],1,30),m=integer(a[1],1,30);check(a.size()==2u+n+m);V x(a.begin()+2,a.begin()+2+n),y(a.begin()+2+n,a.end());pmf(x);pmf(y);V f(n+m-1);for(int i=0;i<n;i++)for(int j=0;j<m;j++)f[i+j]+=x[i]*y[j];double s=0;for(int k=0;k<n+m-1;k++){s+=f[k];f.push_back(s);}return f;
    }
    if(name=="conditional-bernoulli"){
        check(a.size()>=2);int n=integer(a[0],2,12),k=integer(a[1],0,n);check(a.size()==2u+n);for(int i=0;i<n;i++)check(prob(a[2+i]));auto mass=[&](int skip,int z){if(z<0)return 0.0;V f(n+1);f[0]=1;for(int i=0;i<n;i++)if(i!=skip){double p=a[2+i];for(int j=n;j>0;j--)f[j]=(1-p)*f[j]+p*f[j-1];f[0]*=1-p;}return f[z];};double d=mass(-1,k);check(d>0);V r{d};double s=0;for(int i=0;i<n;i++){double q=a[2+i]*mass(i,k-1)/d;r.push_back(q);s+=q;}r.push_back(s);return r;
    }
    if(name=="exponential-tilt"){
        check(a.size()>=2);int n=integer(a[0],2,40);double t=a[1];check(a.size()==2u+n&&std::abs(t)<=2);V p(a.begin()+2,a.end());pmf(p);double m=-1e300;for(int i=0;i<n;i++)if(p[i]>0)m=std::max(m,std::log(p[i])+t*i);V q(n);double z=0;for(int i=0;i<n;i++)if(p[i]>0){q[i]=std::exp(std::log(p[i])+t*i-m);z+=q[i];}double L=m+std::log(z),u=0,v=0,e=0;for(int i=0;i<n;i++){q[i]/=z;u+=i*q[i];e=std::max(e,std::abs(q[i]*std::exp(L-t*i)-p[i]));}for(int i=0;i<n;i++)v+=q[i]*sq(i-u);V r{L,u,v};r.insert(r.end(),q.begin(),q.end());r.push_back(e);return r;
    }
    if(name=="entropy-kl"){
        int n=integer(a[0],2,100);check(a.size()==1+2u*n);V p(a.begin()+1,a.begin()+1+n),q(a.begin()+1+n,a.end());pmf(p);pmf(q);double h=0,c=0,d=0,t=0;for(int i=0;i<n;i++){if(p[i]>0){check(q[i]>0);h-=p[i]*std::log(p[i]);c-=p[i]*std::log(q[i]);d+=p[i]*std::log(p[i]/q[i]);}t+=std::abs(p[i]-q[i]);}return {h,c,d,t/2};
    }
    if(name=="js-divergence"){
        int n=integer(a[0],2,100);check(a.size()==1+2u*n);V p(a.begin()+1,a.begin()+1+n),q(a.begin()+1+n,a.end()),m(n);pmf(p);pmf(q);double j=0;for(int i=0;i<n;i++){m[i]=(p[i]+q[i])/2;if(p[i])j+=.5*p[i]*std::log(p[i]/m[i]);if(q[i])j+=.5*q[i]*std::log(q[i]/m[i]);}return {j,entropy(m),entropy(p),entropy(q),std::sqrt(std::max(0.0,j))};
    }
    if(name=="mutual-information"){
        check(a.size()>=2);int r=integer(a[0],2,10),c=integer(a[1],2,10);check(a.size()==2u+r*c);V p(a.begin()+2,a.end()),x(r),y(c);pmf(p);for(int i=0;i<r;i++)for(int j=0;j<c;j++){x[i]+=p[i*c+j];y[j]+=p[i*c+j];}double z=0;for(int i=0;i<r;i++)for(int j=0;j<c;j++)if(p[i*c+j]>0)z+=p[i*c+j]*std::log(p[i*c+j]/(x[i]*y[j]));double hx=entropy(x),hy=entropy(y),h=entropy(p);return {z,hx,hy,h,h-hx,h-hy};
    }
    if(name=="conditional-mi"){
        check(a.size()>=3);int r=integer(a[0],2,6),c=integer(a[1],2,6),z=integer(a[2],2,6);check(a.size()==3u+r*c*z);V p(a.begin()+3,a.end());pmf(p);double info=0,hx=0,hy=0,hxy=0;for(int k=0;k<z;k++){V x(r),y(c),b(p.begin()+k*r*c,p.begin()+(k+1)*r*c);double s=std::accumulate(b.begin(),b.end(),0.0);if(s==0)continue;for(double&v:b)v/=s;for(int i=0;i<r;i++)for(int j=0;j<c;j++){x[i]+=b[i*c+j];y[j]+=b[i*c+j];}for(int i=0;i<r;i++)for(int j=0;j<c;j++)if(b[i*c+j])info+=s*b[i*c+j]*std::log(b[i*c+j]/(x[i]*y[j]));hx+=s*entropy(x);hy+=s*entropy(y);hxy+=s*entropy(b);}return {info,hx,hy,hxy};
    }
    if(name=="coarse-kl"){
        check(a.size()>=2);int n=integer(a[0],2,100),g=integer(a[1],1,n);check(a.size()==2+3u*n);V p(a.begin()+2,a.begin()+2+n),q(a.begin()+2+n,a.begin()+2+2*n),P(g),Q(g);pmf(p);pmf(q);double d=0,e=0;for(int i=0;i<n;i++){check(q[i]>0);int k=integer(a[2+2*n+i],0,g-1);P[k]+=p[i];Q[k]+=q[i];if(p[i])d+=p[i]*std::log(p[i]/q[i]);}for(int j=0;j<g;j++)if(P[j])e+=P[j]*std::log(P[j]/Q[j]);V o{d,e,d-e};o.insert(o.end(),P.begin(),P.end());o.insert(o.end(),Q.begin(),Q.end());return o;
    }
    if(name=="markov-entropy-rate"){
        check(a.size()==2&&a[0]>0&&a[0]<=1&&a[1]>0&&a[1]<=1);double p=a[0],q=a[1],x=q/(p+q),y=1-x,h=x*entropy({1-p,p})+y*entropy({q,1-q}),H=entropy({x,y});return {x,y,h,H,H-h};
    }
    if(name=="beta-predictive"){
        check(a.size()==5&&a[0]>=.1&&a[0]<=100&&a[1]>=.1&&a[1]<=100);double A=a[0]+integer(a[2],0,100),B=a[1]+integer(a[3],0,100);int m=integer(a[4],1,30);V o{A,B,m*A/(A+B),m*A*B*(A+B+m)/(sq(A+B)*(A+B+1))};for(int k=0;k<=m;k++)o.push_back(std::exp(lchoose(m,k)+lbeta(A+k,B+m-k)-lbeta(A,B)));return o;
    }
    if(name=="gamma-poisson-predictive"){
        check(a.size()==6&&a[0]>=.1&&a[0]<=100&&a[1]>=.1&&a[1]<=100&&a[3]>=0&&a[3]<=100&&a[4]>0&&a[4]<=20);double A=a[0]+integer(a[2],0,100),B=a[1]+a[3],t=a[4];int K=integer(a[5],1,50);V o{A,B,t*A/B,t*A/B+t*t*A/(B*B)};double s=0;for(int k=0;k<=K;k++){double p=std::exp(std::lgamma(A+k)-std::lgamma(A)-std::lgamma(k+1)+A*std::log(B/(B+t))+k*std::log(t/(B+t)));o.push_back(p);s+=p;}o.push_back(std::max(0.0,1-s));return o;
    }
    if(name=="normal-predictive"){
        check(a.size()==6&&a[1]>0&&a[2]>0);int n=integer(a[3],1,1000);double v=1/(1/a[1]+n/a[2]),m=v*(a[0]/a[1]+n*a[4]/a[2]),s=a[2]+v;return {m,v,s,-.5*(std::log(2*pi()*s)+sq(a[5]-m)/s)};
    }
    if(name=="dirichlet-predictive"){
        int k=integer(a[0],2,8);check(a.size()==1+3u*k);V A(k),m(k);double s=0;int N=0;for(int j=0;j<k;j++){check(a[1+j]>=.1&&a[1+j]<=100);A[j]=a[1+j]+integer(a[1+k+j],0,50);m[j]=integer(a[1+2*k+j],0,50);s+=A[j];N+=int(m[j]);}double L=std::lgamma(N+1)+std::lgamma(s)-std::lgamma(s+N);for(int j=0;j<k;j++)L+=std::lgamma(A[j]+m[j])-std::lgamma(A[j])-std::lgamma(m[j]+1);V o{L};for(double x:A)o.push_back(N*x/s);for(double x:A){double p=x/s;o.push_back(N*p*(1-p)*(s+N)/(s+1));}return o;
    }
    if(name=="beta-model-evidence"){
        check(a.size()==6&&a[0]>=.1&&a[0]<=100&&a[1]>=.1&&a[1]<=100);int s=integer(a[2],0,100),f=integer(a[3],0,100),t=integer(a[4],0,100),u=integer(a[5],0,100);double A=a[0],B=a[1],z=lbeta(A,B),m0=lbeta(A+s+t,B+f+u)-z,m1=lbeta(A+s,B+f)+lbeta(A+t,B+u)-2*z;return {m0,m1,m1-m0};
    }
    if(name=="prequential-beta"){
        check(a.size()>=3&&a[0]>=.1&&a[0]<=100&&a[1]>=.1&&a[1]<=100);int n=integer(a[2],1,100);check(a.size()==3u+n);double A=a[0],B=a[1],s=0;V p;for(int i=0;i<n;i++){int y=integer(a[3+i],0,1);double q=A/(A+B);p.push_back(q);s+=y?std::log(q):std::log1p(-q);A+=y;B+=1-y;}V o{s,lbeta(A,B)-lbeta(a[0],a[1]),A/(A+B)};o.insert(o.end(),p.begin(),p.end());return o;
    }
    if(name=="dft-parseval"){
        int n=integer(a[0],2,128);check(a.size()==1u+n);V x(a.begin()+1,a.end()),o;double m=0,s=0;for(double v:x)m+=v*v/n;for(int k=0;k<n;k++){auto z=dft(x,k);double p=std::norm(z)/sq(n);o.push_back(p);s+=p;}o.push_back(m);o.push_back(s);return o;
    }
    if(name=="cross-phase"){
        check(a.size()>=2);int n=integer(a[0],2,128),k=integer(a[1],0,n-1);check(a.size()==2+2u*n);V x(a.begin()+2,a.begin()+2+n),y(a.begin()+2+n,a.end());auto X=dft(x,k),Y=dft(y,k);double p=std::norm(X)/sq(n),q=std::norm(Y)/sq(n);check(p>1e-20&&q>1e-20);auto c=X*std::conj(Y)/sq(n);return {p,q,c.real(),c.imag(),std::atan2(c.imag(),c.real())};
    }
    if(name=="welch-coherence"){
        check(a.size()>=4);int n=integer(a[0],4,128),m=integer(a[1],2,n),h=integer(a[2],1,m),k=integer(a[3],0,m-1);check(a.size()==4+2u*n);double p=0,q=0;std::complex<double>c=0;int J=0;for(int i=0;i+m<=n;i+=h){V x(a.begin()+4+i,a.begin()+4+i+m),y(a.begin()+4+n+i,a.begin()+4+n+i+m);auto X=dft(x,k)/double(m),Y=dft(y,k)/double(m);p+=std::norm(X);q+=std::norm(Y);c+=X*std::conj(Y);J++;}p/=J;q/=J;c/=J;check(p>1e-20&&q>1e-20);return {p,q,c.real(),c.imag(),std::norm(c)/(p*q),double(J)};
    }
    if(name=="fir-response"){
        check(a.size()>=2);int n=integer(a[0],1,100);double w=a[1];check(a.size()==2u+n&&w>=0&&w<=pi()+1e-14);double r=0,i=0,s=0;for(int j=0;j<n;j++){double h=a[j+2];r+=h*std::cos(w*j);i-=h*std::sin(w*j);s+=h;}return {r,i,std::hypot(r,i),r*r+i*i,s};
    }
    if(name=="ar1-spectrum"){
        check(a.size()==4&&std::abs(a[0])<=.95&&a[1]>0&&a[3]>=0&&a[3]<=pi()+1e-14);int n=integer(a[2],32,2048);double p=a[0],v=a[1];auto f=[&](double w){return v/(2*pi()*(1+p*p-2*p*std::cos(w)));};double s=0;for(int j=0;j<n;j++)s+=f(2*pi()*j/n)*2*pi()/n;return {f(a[3]),s,v/(1-p*p)};
    }
    if(name=="one-sided-bands"){
        check(a.size()>=2);int n=integer(a[0],2,128),k=integer(a[1],0,n/2);check(a.size()==2u+n);V x(a.begin()+2,a.end());double dc=std::norm(dft(x,0))/sq(n),l=0,h=0;for(int j=1;j<=n/2;j++){double p=std::norm(dft(x,j))/sq(n)*(2*j==n?1:2);if(j<=k)l+=p;else h+=p;}return {dc,l,h,dc+l+h};
    }
    throw std::invalid_argument("unknown method");
}
#ifndef CONDITIONAL_PROBABILITY_LIBRARY
int main(int argc,char** argv){
    try{
        check(argc>=2);
        V a;
        for(int i=2;i<argc;i++){size_t pos=0;double x=std::stod(argv[i],&pos);check(pos==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}
        V out=probability(argv[1],a);
        std::cout<<std::setprecision(17);
        for(size_t i=0;i<out.size();i++){check(std::isfinite(out[i]));if(i)std::cout<<',';std::cout<<out[i];}
        std::cout<<'\n';
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
#endif
