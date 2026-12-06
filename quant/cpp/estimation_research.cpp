#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using V=std::vector<double>;
namespace estimation {
void ck(bool b){if(!b)throw std::invalid_argument("outside domain");}
int integer(double x,int l,int h){ck(x>=l&&x<=h&&std::floor(x)==x);return int(x);}
double sq(double x){return x*x;}
double sum(const V& x){return std::accumulate(x.begin(),x.end(),0.);}
double dot(const V& x,const V& y){return std::inner_product(x.begin(),x.end(),y.begin(),0.);}
double maxabs(const V& x){double m=0;for(double v:x)m=std::max(m,std::abs(v));return m;}
V pack(V x,const V& y){x.insert(x.end(),y.begin(),y.end());return x;}
double median(V x){ck(!x.empty());size_t n=x.size()/2;std::nth_element(x.begin(),x.begin()+n,x.end());double v=x[n];return x.size()%2?v:(v+*std::max_element(x.begin(),x.begin()+n))/2;}
double huber(double x,double k){double z=std::abs(x);return z<=k?x*x/2:k*z-k*k/2;}
struct Mom{int n=0;double x=0,y=0,xx=0,yy=0,xy=0;void add(double u,double v){n++;double dx=u-x,dy=v-y;x+=dx/n;y+=dy/n;xx+=dx*(u-x);yy+=dy*(v-y);xy+=dx*(v-y);}};
Mom merge(const Mom& a,const Mom& b){Mom m;m.n=a.n+b.n;double w=double(b.n)/m.n,z=double(a.n)*b.n/m.n,dx=b.x-a.x,dy=b.y-a.y;m.x=a.x+w*dx;m.y=a.y+w*dy;m.xx=a.xx+b.xx+z*dx*dx;m.yy=a.yy+b.yy+z*dy*dy;m.xy=a.xy+b.xy+z*dx*dy;return m;}
V compute(const std::string& name,const V& a){
ck(!a.empty());
if(name=="merge-centered-covariance"){
ck(a.size()>=2);int n=integer(a[0],3,200),k=integer(a[1],1,n-1);ck(a.size()==2+2u*n);Mom u,v,w;for(int i=0;i<n;i++){double x=a[2+i],y=a[2+n+i];ck(std::abs(x)<=1e6&&std::abs(y)<=1e6);w.add(x,y);if(i<k)u.add(x,y);else v.add(x,y);}auto m=merge(u,v);ck(m.xx>1e-12&&m.yy>1e-12);return {m.x,m.y,m.xx/(n-1),m.yy/(n-1),m.xy/(n-1),m.xy/std::sqrt(m.xx*m.yy),m.xy-w.xy};
}
if(name=="reliability-weighted-covariance"){
int n=integer(a[0],2,200);ck(a.size()==1+3u*n);double W=0,Q=0,x=0,y=0,A=0,B=0,C=0;for(int i=0;i<n;i++){double u=a[1+i],v=a[1+n+i],w=a[1+2*n+i];ck(w>=0);if(w==0)continue;double dx=u-x,dy=v-y,Wn=W+w;A+=W*w/Wn*dx*dx;B+=W*w/Wn*dy*dy;C+=W*w/Wn*dx*dy;x+=w/Wn*dx;y+=w/Wn*dy;W=Wn;Q+=w*w;}ck(W>0&&Q<W*W);double z=1-Q/(W*W);return {x,y,A/W,B/W,C/W,A/(W*z),B/(W*z),C/(W*z),1/(1-z)};
}
if(name=="leave-one-covariance-downdate"){
int n=integer(a[0],4,100);ck(a.size()==1+2u*n);Mom m;for(int i=0;i<n;i++)m.add(a[1+i],a[1+n+i]);ck(m.xx>1e-12&&m.yy>1e-12);double r=m.xy/std::sqrt(m.xx*m.yy),z=0;V v{r};for(int i=0;i<n;i++){double x=a[1+i]-m.x,y=a[1+n+i]-m.y,f=double(n)/(n-1),A=m.xx-f*x*x,B=m.yy-f*y*y,C=m.xy-f*x*y;ck(A>1e-12&&B>1e-12);double q=C/std::sqrt(A*B);v.push_back(q);z=std::max(z,std::abs(q-r));}v.push_back(z);return v;
}
if(name=="householder-weighted-regression"){
int n=integer(a[0],4,100);ck(a.size()==1+4u*n);std::vector<V> M(n,V(4));for(int i=0;i<n;i++){double w=a[1+3*n+i];ck(w>0);double s=std::sqrt(w);M[i]={s,s*a[1+i],s*a[1+n+i],s*a[1+2*n+i]};}for(int j=0;j<3;j++){double h=0;for(int i=j;i<n;i++)h=std::hypot(h,M[i][j]);ck(h>1e-8);V v(n);for(int i=j;i<n;i++)v[i]=M[i][j];v[j]+=std::copysign(h,v[j]);double q=dot(v,v);for(int k=j;k<4;k++){double t=0;for(int i=j;i<n;i++)t+=v[i]*M[i][k];t*=2/q;for(int i=j;i<n;i++)M[i][k]-=t*v[i];}}V b(3);for(int i=2;i>=0;i--){double r=M[i][3];for(int j=i+1;j<3;j++)r-=M[i][j]*b[j];b[i]=r/M[i][i];}double s=0;V g(3);for(int i=0;i<n;i++){V x{1,a[1+i],a[1+n+i]};double e=a[1+2*n+i]-dot(x,b),w=a[1+3*n+i];s+=w*e*e;for(int j=0;j<3;j++)g[j]+=w*e*x[j];}return pack(b,{s,maxabs(g),std::abs(M[0][0]),std::abs(M[1][1]),std::abs(M[2][2])});
}
if(name=="huber-location-breakpoints"){
ck(a.size()>=2);int n=integer(a[0],3,199);double k=a[1];ck(n%2==1&&k>0&&a.size()==2u+n);V x(a.begin()+2,a.end()),b;for(double v:x){b.push_back(v-k);b.push_back(v+k);}std::sort(b.begin(),b.end());auto f=[&](double t){double s=0;for(double v:x)s+=std::clamp(v-t,-k,k);return s;};double t=b.front();for(size_t i=1;i<b.size();i++){double u=f(b[i-1]),v=f(b[i]);if(u>=0&&v<=0){t=u==v?b[i-1]:b[i-1]+(b[i]-b[i-1])*u/(u-v);break;}}double L=0,c=0;for(double v:x){L+=huber(v-t,k);c+=std::abs(v-t)>k+1e-9;}return {t,sum(x)/n,median(x),L,f(t),c};
}
if(name=="huber-ridge-irls"){
ck(a.size()>=3);int n=integer(a[0],4,60);double k=a[1],l=a[2];ck(k>=.1&&k<=5&&l>=.2&&l<=10&&a.size()==3+2u*n);V x(a.begin()+3,a.begin()+3+n),y(a.begin()+3+n,a.end());ck(maxabs(x)<=3&&maxabs(y)<=30);auto fit=[&](const V& w){double A=l+sum(w),B=dot(w,x),C=l,D=dot(w,y),E=0;for(int i=0;i<n;i++){C+=w[i]*x[i]*x[i];E+=w[i]*x[i]*y[i];}double d=A*C-B*B;return V{(C*D-B*E)/d,(A*E-B*D)/d};};V b=fit(V(n,1)),r=b;double G=0,L=0,c=0;for(int it=0;it<10000;it++){V w(n);double g=l*b[0],h=l*b[1];L=.5*l*dot(b,b);c=0;for(int i=0;i<n;i++){double e=y[i]-b[0]-b[1]*x[i],q=std::clamp(e,-k,k);g-=q;h-=q*x[i];w[i]=std::abs(e)<=k?1:k/std::abs(e);L+=huber(e,k);c+=std::abs(e)>k+1e-8;}G=std::max(std::abs(g),std::abs(h));if(G<1e-10)break;if(it==9999)throw std::invalid_argument("convergence");b=fit(w);}return {b[0],b[1],L,G,r[0],r[1],c};
}
if(name=="theil-sen-robust-slope"){
int n=integer(a[0],3,100);ck(a.size()==1+2u*n);V x(a.begin()+1,a.begin()+1+n),y(a.begin()+1+n,a.end()),z;for(int i=0;i<n;i++)for(int j=0;j<i;j++)if(x[i]!=x[j])z.push_back((y[i]-y[j])/(x[i]-x[j]));ck(!z.empty());double b=median(z);V r;Mom m;for(int i=0;i<n;i++){r.push_back(y[i]-b*x[i]);m.add(x[i],y[i]);}ck(m.xx>0);double u=median(r),v=m.xy/m.xx,w=m.y-v*m.x,A=0,B=0;for(int i=0;i<n;i++){A+=std::abs(y[i]-u-b*x[i]);B+=std::abs(y[i]-w-v*x[i]);}return {u,b,w,v,double(z.size()),A,B};
}
if(name=="deming-errors-in-variables"){
ck(a.size()>=2);int n=integer(a[0],3,100);double d=a[1];ck(d>0&&a.size()==2+2u*n);Mom m;for(int i=0;i<n;i++)m.add(a[2+i],a[2+n+i]);double A=m.xx,B=m.yy,C=m.xy;ck(std::abs(C)>1e-8&&A>0);double z=B-d*A,h=std::hypot(z,2*std::sqrt(d)*C),b=z>=0?(z+h)/(2*C):2*d*C/(h-z),r=C/A;auto f=[&](double x){return (B-2*x*C+x*x*A)/(d+x*x);};return {m.y-b*m.x,b,r,f(b),f(r),C*b*b-z*b-d*C};
}
throw std::invalid_argument("unknown model");
}
}
#ifndef ESTIMATION_LIBRARY
int main(int argc,char** argv){try{estimation::ck(argc>=2);V a;for(int i=2;i<argc;i++){size_t p=0;double x=std::stod(argv[i],&p);estimation::ck(p==std::string(argv[i]).size()&&std::isfinite(x)&&std::abs(x)<=1e9);a.push_back(x);}V o=estimation::compute(argv[1],a);std::cout<<std::setprecision(17);for(size_t i=0;i<o.size();i++){estimation::ck(std::isfinite(o[i]));if(i)std::cout<<',';std::cout<<o[i];}std::cout<<'\n';}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
#endif
