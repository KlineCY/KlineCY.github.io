import math,itertools,statistics
def ck(b):
    if not b:raise ValueError("outside domain")
def integer(x,l,h):
    ck(l<=x<=h and x==int(x));return int(x)
def dot(x,y):return math.fsum(u*v for u,v in zip(x,y))
def maxabs(x):return max(map(abs,x))
def median(x):return statistics.median(x)
def huber(x,k):return x*x/2 if abs(x)<=k else k*abs(x)-k*k/2
def mom(x,y):
    u=math.fsum(x)/len(x);v=math.fsum(y)/len(y);a=[z-u for z in x];b=[z-v for z in y];return u,v,dot(a,a),dot(b,b),dot(a,b)
def corr(x,y):
    u,v,A,B,C=mom(x,y);ck(A>1e-12 and B>1e-12);return C/math.sqrt(A*B)
def solve(A,h):
    n=len(A);L=[[0.]*n for _ in A]
    for i in range(n):
        for j in range(i+1):
            v=A[i][j]-dot(L[i][:j],L[j][:j]);L[i][j]=math.sqrt(v) if i==j else v/L[j][j]
    y=[]
    for i in range(n):y.append((h[i]-dot(L[i][:i],y))/L[i][i])
    x=[0.]*n
    for i in range(n-1,-1,-1):x[i]=(y[i]-sum(L[j][i]*x[j] for j in range(i+1,n)))/L[i][i]
    return x,L
def mix(a):
    n=integer(a[0],1,100);p=a[1];ck(len(a)==2+2*n and .01<=p<=.99 and all(.001<=v<=1 for v in a[2:]));return n,p,a[2:2+n],a[2+n:]
def ll(f,g,p):return math.fsum(math.log(p*u+(1-p)*v) for u,v in zip(f,g))
def compute(name,a):
    ck(len(a)>0 and all(math.isfinite(v) and abs(v)<=1e9 for v in a))
    if name=="merge-centered-covariance":
        n=integer(a[0],3,200);k=integer(a[1],1,n-1);ck(len(a)==2+2*n);x=a[2:2+n];y=a[2+n:];ck(max(map(abs,x+y))<=1e6);u,v,A,B,C=mom(x,y);ck(A>1e-12 and B>1e-12);return [u,v,A/(n-1),B/(n-1),C/(n-1),C/math.sqrt(A*B),0.]
    if name=="reliability-weighted-covariance":
        n=integer(a[0],2,200);ck(len(a)==1+3*n);x,y,w=[a[1+j*n:1+(j+1)*n] for j in range(3)];ck(min(w)>=0 and sum(w)>0);p=[v/sum(w) for v in w];q=dot(p,p);ck(q<1);u=dot(x,p);v=dot(y,p);A=dot(p,[(t-u)**2 for t in x]);B=dot(p,[(t-v)**2 for t in y]);C=dot(p,[(s-u)*(t-v) for s,t in zip(x,y)]);return [u,v,A,B,C,A/(1-q),B/(1-q),C/(1-q),1/q]
    if name=="leave-one-covariance-downdate":
        n=integer(a[0],4,100);ck(len(a)==1+2*n);x=a[1:1+n];y=a[1+n:];defcorr=lambda x,y:corr(x,y);r=defcorr(x,y);z=[defcorr(x[:i]+x[i+1:],y[:i]+y[i+1:]) for i in range(n)];return [r]+z+[max(abs(v-r) for v in z)]
    if name=="householder-weighted-regression":
        n=integer(a[0],4,100);ck(len(a)==1+4*n);x,z,y,w=[a[1+j*n:1+(j+1)*n] for j in range(4)];ck(min(w)>0);X=[[1,u,v] for u,v in zip(x,z)];G=[[sum(q*v[i]*v[j] for q,v in zip(w,X)) for j in range(3)] for i in range(3)];h=[sum(q*v[i]*r for q,v,r in zip(w,X,y)) for i in range(3)];b,L=solve(G,h);e=[u-dot(v,b) for u,v in zip(y,X)];g=[sum(q*r*v[j] for q,r,v in zip(w,e,X)) for j in range(3)];return b+[sum(q*r*r for q,r in zip(w,e)),maxabs(g)]+[L[i][i] for i in range(3)]
    if name=="huber-location-breakpoints":
        n=integer(a[0],3,199);k=a[1];x=a[2:];ck(n%2==1 and k>0 and len(x)==n);f=lambda t:math.fsum(max(-k,min(k,v-t)) for v in x);l=min(x)-k;u=max(x)+k
        for _ in range(100):
         t=(l+u)/2
         if f(t)>0:l=t
         else:u=t
        t=(l+u)/2;return [t,sum(x)/n,median(x),sum(huber(v-t,k) for v in x),f(t),sum(abs(v-t)>k+1e-9 for v in x)]
    if name=="huber-ridge-irls":
        n=integer(a[0],4,60);k,l=a[1:3];x=a[3:3+n];y=a[3+n:];ck(len(y)==n and .1<=k<=5 and .2<=l<=10 and maxabs(x)<=3 and maxabs(y)<=30);A=n+l;B=sum(x);C=dot(x,x)+l;D=sum(y);E=dot(x,y);r=[(C*D-B*E)/(A*C-B*B),(A*E-B*D)/(A*C-B*B)];b=r[:];X=[[1]*n,x];clip=lambda t:max(-k,min(k,t))
        def grad(j,t):
         return l*t-sum(z*clip(v-t*z-b[1-j]*w) for z,v,w in zip(X[j],y,X[1-j]))
        for _ in range(10000):
         for j in (0,1):
          M=k*sum(map(abs,X[j]))/l+1;lo=-M;hi=M
          for _ in range(55):
           t=(lo+hi)/2
           if grad(j,t)<0:lo=t
           else:hi=t
          b[j]=(lo+hi)/2
         G=max(abs(grad(j,b[j])) for j in (0,1))
         if G<1e-10:break
        else:raise ValueError("convergence")
        e=[v-b[0]-b[1]*u for u,v in zip(x,y)];return b+[sum(huber(v,k) for v in e)+.5*l*dot(b,b),G]+r+[sum(abs(v)>k+1e-8 for v in e)]
    if name=="theil-sen-robust-slope":
        n=integer(a[0],3,100);ck(len(a)==1+2*n);x=a[1:1+n];y=a[1+n:];z=[(y[j]-y[i])/(x[j]-x[i]) for i,j in itertools.combinations(range(n),2) if x[j]!=x[i]];ck(z);b=statistics.median(z);u=statistics.median([v-b*w for w,v in zip(x,y)]);m,k,A,B,C=mom(x,y);ck(A>0);v=C/A;w=k-v*m;return [u,b,w,v,len(z),sum(abs(t-u-b*s) for s,t in zip(x,y)),sum(abs(t-w-v*s) for s,t in zip(x,y))]
    if name=="deming-errors-in-variables":
        n=integer(a[0],3,100);d=a[1];ck(d>0 and len(a)==2+2*n);x=a[2:2+n];y=a[2+n:];u,v,A,B,C=mom(x,y);ck(abs(C)>1e-8 and A>0);ang=.5*math.atan2(2*C/math.sqrt(d),A-B/d);b=math.sqrt(d)*math.tan(ang);r=C/A;f=lambda t:(B-2*t*C+t*t*A)/(d+t*t);return [v-b*u,b,r,f(b),f(r),C*b*b-(B-d*A)*b-d*C]
    if name=="jackknife-variance-pseudovalues":
        n=integer(a[0],3,100);x=a[1:];ck(len(x)==n and maxabs(x)<=1e6);t=statistics.variance(x);u=[statistics.variance(x[:i]+x[i+1:]) for i in range(n)];j=[n*t-(n-1)*v for v in u];q=sum(j)/n;return [t]+u+j+[q,sum((v-q)**2 for v in j)/(n*(n-1)),(n-1)*(sum(u)/n-t)]
    if name=="jackknife-ratio-influence":
        n=integer(a[0],3,100);ck(len(a)==1+2*n);x=a[1:1+n];y=a[1+n:];ck(min(y)>=.1);t=statistics.mean(x)/statistics.mean(y);u=[statistics.mean(x[:i]+x[i+1:])/statistics.mean(y[:i]+y[i+1:]) for i in range(n)];j=[n*t-(n-1)*v for v in u];q=sum(j)/n;d=sum((v-t*w)**2 for v,w in zip(x,y))/(n*(n-1)*statistics.mean(y)**2);return [t,q,(n-1)*(sum(u)/n-t),sum((v-q)**2 for v in j)/(n*(n-1)),d]+j
    if name=="empirical-likelihood-mean":
        n=integer(a[0],3,100);mu=a[1];x=a[2:];ck(len(x)==n);g=[v-mu for v in x];ck(min(g)<=-1e-6 and max(g)>=1e-6);l=-1/max(g);u=-1/min(g);t=0.
        for _ in range(200):
         d=[1+t*v for v in g];s=sum(v/w for v,w in zip(g,d));h=-sum((v/w)**2 for v,w in zip(g,d))
         if abs(s)<1e-12:break
         if s>0:l=t
         else:u=t
         z=t-s/h;t=z if l<z<u else (l+u)/2
        d=[1+t*v for v in g];p=[1/(n*v) for v in d];return p+[max(0,2*sum(math.log(v) for v in d)),t,sum(p)-1,dot(p,g)]
    if name=="exact-bootstrap-mean-law":
        n=integer(a[0],2,6);ck(len(a)==1+n);x=[integer(v,-10,10) for v in a[1:]];from collections import Counter
        f=Counter(sum(z) for z in itertools.product(x,repeat=n));N=n**n;m=sum(x)/n;c=0;L=U=None
        for s,k in sorted(f.items()):
         c+=k
         if L is None and 40*c>=N:L=s/n
         if U is None and 40*c>=39*N:U=s/n
        return [m,sum(s*k for s,k in f.items())/(n*N),sum((s/n-m)**2*k for s,k in f.items())/N,L,U,len(f)]
    if name=="poisson-exposure-profile":
        n=integer(a[0],1,100);ck(len(a)==2+2*n);k=[integer(v,0,100) for v in a[1:1+n]];e=a[1+n:1+2*n];c=a[-1];ck(min(e)>=.1 and max(e)<=100 and .1<=c<=20 and sum(k)>0);K=sum(k);E=sum(e);m=K/E;f=lambda z:2*K*(math.expm1(z)-z)
        def root(sign):
         l=0.;u=1.
         while f(sign*u)<c:u*=2
         for _ in range(120):
          z=(l+u)/2
          if f(sign*z)<c:l=z
          else:u=z
         return sign*(l+u)/2
        L=root(-1);U=root(1);return [m,E,K,K/m**2,m/math.sqrt(K),m*math.exp(L),m*math.exp(U),f(L)-c,f(U)-c]
    if name=="mixture-weight-em-step":
        n,p,f,g=mix(a);post=lambda q:[1/(1+math.exp(-(math.log(q/(1-q))+math.log(u/v)))) for u,v in zip(f,g)];r=post(p);q=sum(r)/n;v=post(q);L=ll(f,g,p);U=ll(f,g,q);Q=sum(u*math.log(q/p)+(1-u)*math.log((1-q)/(1-p)) for u in r);K=sum(u*math.log(u/w)+(1-u)*math.log((1-u)/(1-w)) for u,w in zip(r,v));return r+[q,L,U,U-L,Q,K]
    if name=="mixture-weight-mle-kkt":
        n,p,f,g=mix(a);ck(max(abs(u-v) for u,v in zip(f,g))>=.001);d=lambda q:[(u-v)/(q*u+(1-q)*v) for u,v in zip(f,g)];S=lambda q:sum(d(q));q=0. if S(0)<=0 else 1. if S(1)>=0 else p
        if 0<q<1:
         lo=0.;hi=1.
         for _ in range(100):
          v=d(q);s=sum(v)
          if abs(s)<1e-12:break
          if s>0:lo=q
          else:hi=q
          z=q+s/dot(v,v);q=z if lo<z<hi else (lo+hi)/2
        s=S(q);I=dot(d(q),d(q));L=ll(f,g,q);U=ll(f,g,p);K=max(0,s) if q==0 else max(0,-s) if q==1 else abs(s);return [q,L,s,I,U,L-U,K]
    if name=="louis-missing-information":
        n,p,f,g=mix(a);S=C=I=J=M=0.
        for u,v in zip(f,g):
         z=p*u+(1-p)*v;r=p*u/z;pr=[1-r,r];s=[-1/(1-p),1/p];h=[1/(1-p)**2,1/p**2];d=(u-v)/z;S+=d;I+=d*d;q=dot(pr,s);C+=q;J+=dot(pr,h);M+=dot(pr,[(w-q)**2 for w in s])
        return [S,C,I,J,M,J-M-I]
    raise ValueError('unknown model')
