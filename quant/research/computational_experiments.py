from computational_research import *
from computational_research import compute as B
def experiment(name,a):
    ck(len(a)>0 and all(math.isfinite(v) and abs(v)<=1e9 for v in a))
    if name=="precision-minimum-risk":
        n=integer(a[0],2,60);t,h=a[1:];ck(t>=0 and h>=0);d=[2*t+1+h*(i%3) for i in range(n)];b=[-t]*(n-1);x=B("tridiagonal-ldlt",[n]+d+b+[1]*n)[:n];v=1/sum(x);w=[v*z for z in x];m=[dot(row,w) for row in dense(d,b)]
        return w+[dot(w,m),v,max(abs(z-v) for z in m),0.]
    if name=="continuous-integer-budget":
        n=integer(a[0],1,8);ck(len(a)==2+3*n);u=a[2:2+n];y=a[2+n:2+2*n];w=a[2+2*n:];x=B("weighted-box-budget",a[:2]+y+w+[0]*n+u)[:n];k=B("separable-integer-lots",a)[:n];f=lambda z:sum(v*(p-q)**2 for v,p,q in zip(w,z,y));c,d=f(x),f(k)
        return x+k+[c,d,d-c,sum(k)-a[1]]
    if name=="equal-cost-quadrature":
        n=integer(a[1],1,1000);x=B("simpson-error-ledger",[a[0],2*n,*a[2:]]);y=B("gauss-legendre-panel",a);z=primitive(int(a[0]),a[3])-primitive(int(a[0]),a[2])
        return [z,x[0],y[0],abs(x[0]-z),abs(y[0]-z),abs(x[2]-z)]
    if name=="equal-sample-design-variance":
        N=integer(a[0],2,15);n=integer(a[1],1,N);y=a[2:];ck(len(y)==N);T=sum(y);s=sum((v-T/N)**2 for v in y);x=N*N/n*(1-n/N)*s/(N-1);z=N/n*s;w=(N-n)/n*sum(v*v for v in y)
        return [T,x,z,w,z-x,w-x]
    if name=="default-tail-importance-tilt":
        n=integer(a[0],2,12);k=integer(a[1],1,n);t=a[2];p=a[3:];ck(len(p)==n and 0<=t<=3 and all(.001<v<.999 for v in p));f=B("heterogeneous-default-count",[n]+p)[:n+1];z=sum(v*math.exp(t*j) for j,v in enumerate(f));q=[v*math.exp(t*j)/z for j,v in enumerate(f)];m=sum(f[k:]);v=m*(1-m);w=max(0,sum(f[j]**2/q[j] for j in range(k,n+1))-m*m);ess=1/sum(u*u/v for u,v in zip(f,q))
        return [m,v,w,0,ess,v-w]
    if name=="regime-tail-posterior-attribution":
        n=integer(a[0],2,12);k=integer(a[1],1,n);w=a[2];p=a[3:3+n];q=a[3+n:];ck(len(q)==n and 0<=w<=1);T=R=0.;u=[0.]*n
        for path in itertools.product((0,1),repeat=n):
         if sum(path)<k:continue
         x=w*math.prod(v if b else 1-v for v,b in zip(p,path));y=(1-w)*math.prod(v if b else 1-v for v,b in zip(q,path));T+=x+y;R+=x
         for i,b in enumerate(path):u[i]+=b*(x+y)
        m=B("two-regime-default-count",a);return [T,m[2*n+3],R/T]+[v/T for v in u]+[sum(u)/T]
    if name=="hazard-rmst-approximation":
        T=a[0];t,y,d=surv(a[1:]);ck(0<=T<=t[-1]);s=1.;h=0.;v=0.;last=0.;M=N=0.
        for u,r,e in zip(t,y,d):
         if u>T:break
         M+=(u-last)*s;N+=(u-last)*math.exp(-h);s*=1-e/r;h+=e/r
         if e<r:v+=e/(r*(r-e))
         last=u
        M+=(T-last)*s;N+=(T-last)*math.exp(-h)
        return [M,N,N-M,s,math.exp(-h),s*s*v,h]
    if name=="bridge-midpoint-tower":
        ck(len(a)==4);x,y,s,T=a;ck(0<x<=1 and 0<y<=1 and .1<=s<=.8 and .1<=T<=2);m=(x+y)/2;v=s*math.sqrt(T)/2;l=max(-10,-m/v);u=10.;h=(u-l)/2048
        def f(z):
         q=max(0,m+v*z);return normal(z)*(-math.expm1(-4*x*q/(s*s*T)))*(-math.expm1(-4*y*q/(s*s*T)))
        r=math.sqrt(.6);z=math.fsum(h/2*(5/9*f(l+(i+.5-r/2)*h)+8/9*f(l+(i+.5)*h)+5/9*f(l+(i+.5+r/2)*h)) for i in range(2048));p=B("bridge-crossing-probability",a)[1]
        return [p,z,z-p,Phi(-10)]
    raise ValueError('unknown experiment')
