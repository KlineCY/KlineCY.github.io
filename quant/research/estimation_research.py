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
    raise ValueError('unknown model')
