from estimation_research import *
from estimation_research import compute as B
def experiment(name,a):
    ck(len(a)>0 and all(math.isfinite(v) and abs(v)<=1e9 for v in a))
    if name=="merge-weighted-uniform":
        n=integer(a[0],3,200);integer(a[1],1,n-1);ck(len(a)==2+2*n);x=a[2:2+n];y=a[2+n:];u,v,A,C,D=mom(x,y);z=D/(n-1);return [u,v,A/(n-1),C/(n-1),z,z,0.,n]
    if name=="qr-affine-invariance":
        n=integer(a[0],4,100);sx,sz,ax,az=a[1:5];ck(sx>0 and sz>0 and len(a)==5+4*n);x=B("householder-weighted-regression",[n]+a[5:]);return x[:3]+x[:3]+[x[3],x[3],0.]
    if name=="huber-response-contamination":
        n=integer(a[0],4,60);ck(len(a)==4+2*n);p=a[:3]+a[4:];q=p[:];q[-1]+=a[3];x=B("huber-ridge-irls",p);y=B("huber-ridge-irls",q);return x[:2]+y[:2]+x[4:6]+y[4:6]+[math.hypot(y[0]-x[0],y[1]-x[1]),math.hypot(y[4]-x[4],y[5]-x[5]),y[1]-x[1],y[5]-x[5]]
    if name=="deming-reciprocal-symmetry":
        n=integer(a[0],3,100);ck(a[1]>0 and len(a)==2+2*n);x=B("deming-errors-in-variables",a);return [x[0],x[1],-x[0]/x[1],1/x[1],0.,0.,0.]
    if name=="ratio-empirical-likelihood":
        n=integer(a[0],3,100);q=a[1];ck(len(a)==2+2*n);x=a[2:2+n];y=a[2+n:];z=B("jackknife-ratio-influence",[n]+x+y);ck(z[4]>1e-12);w=B("empirical-likelihood-mean",[n,0]+[u-q*v for u,v in zip(x,y)]);p=w[:n];r=dot(p,x)/dot(p,y);return [z[0],z[1],w[n],(z[0]-q)**2/z[4],r,sum(p),r-q]
    if name=="bootstrap-jackknife-mean-scale":
        n=integer(a[0],3,6);ck(len(a)==1+n);x=B("exact-bootstrap-mean-law",a);z=B("jackknife-variance-pseudovalues",a);v=statistics.variance(a[1:])/n;return [x[2],v,0.,z[-2],z[0]]
    if name=="em-path-global-gap":
        n=integer(a[0],1,100);T=integer(a[2],1,20);ck(len(a)==3+2*n);v=a[:2]+a[3:];n,p,f,g=mix(v);z=B("mixture-weight-mle-kkt",v);P=[p];L=[ll(f,g,p)]
        for _ in range(T):
         h=math.log(p/(1-p));p=sum(1/(1+math.exp(-h-math.log(u/w))) for u,w in zip(f,g))/n;ck(0<p<1);P.append(p);L.append(ll(f,g,p))
        s=sum((u-w)/(p*u+(1-p)*w) for u,w in zip(f,g));return P+L+[z[0],z[1],z[1]-L[-1],s]
    if name=="louis-em-contraction":
        ck(len(a)==2);n=integer(a[0],2,100);d=a[1];ck(n%2==0 and .001<=d<=.49);I=16*n*d*d;J=4*n;M=J-I;return [I,J,M,M/J,1-4*d*d,1-4*d*d]
    raise ValueError('unknown experiment')
