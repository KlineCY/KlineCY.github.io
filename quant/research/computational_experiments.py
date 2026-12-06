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
    if name=="cardinality-relaxation-gap":
        n=integer(a[0],1,7);ck(len(a)==3+2*n);x=B("turnover-l1-projection",a[:2]+a[3:3+n]);y=B("cardinality-trade-tracking",a);c=sum((v-u)**2 for v,u in zip(x[:n],a[3:3+n]));d=sum((v-u)**2 for v,u in zip(y[3:],a[3:3+n]))
        return [c,d,d-c,y[2],y[1]]
    if name=="expert-likelihood-wealth":
        m=integer(a[0],2,20);T=integer(a[1],1,100);ck(len(a)==2+T+T*m);y=[integer(v,0,1) for v in a[2:2+T]];q=a[2+T:];ck(all(.25<=v<=.75 for v in q));L=[-sum(math.log(q[t*m+j] if y[t] else 1-q[t*m+j]) for t in range(T)) for j in range(m)];v=min(L);l=v-math.log(sum(math.exp(v-z) for z in L)/m);W=math.exp(T*math.log(2)-l);return [l,W,0.,l-v,l-v]
    if name=="binary-rank-fisher-equivalence":
        ck(len(a)==3);n=integer(a[0],1,9);u=integer(a[1],0,n);v=integer(a[2],0,n);f=B("fisher-conditional-test",[u,n-u,v,n-v]);d=(u-v)/n;A=.5+.5*d;return [n*n*A,A,f[3],f[3],d,0.]
    if name=="bond-yield-greek-reconciliation":
        ck(len(a)==6 and -.19<a[5]<.49);x=B("regular-coupon-clean-dirty",a);h=1e-4;u=bond(a[:5]+[a[5]+h])[0];v=bond(a[:5]+[a[5]-h])[0];return [a[5],x[0],x[1],x[2],x[5],(v-u)/2,x[4],(u+v-2*x[0])/(x[0]*h*h)]
    if name=="normalized-information-update":
        n=integer(a[0],2,40);ck(len(a)==5+2*n);x=a[1:1+n];p=a[1+n:1+2*n];pmf(p);z,w,u,v=a[-4:];ck(w>=0);m=dot(x,p);q=dot([t*t for t in x],p);A=[[1,m],[m,q]];c=[u,v];f=[1,z];x0,L=chol(A,c);N=[[A[i][j]+w*f[i]*f[j] for j in range(2)] for i in range(2)];x1,K=chol(N,c);b=dot(c,x0);d=dot(c,x1);return [b,d,(1+w)*d,b-d,math.exp(K-L),0.]
    if name=="binomial-coverage-ledger":
        ck(len(a)==2);n=integer(a[0],1,30);p=a[1];ck(0<=p<=1);C=W=L=M=0.
        for k in range(n+1):
         f=math.comb(n,k)*p**k*(1-p)**(n-k);x=B("clopper-pearson-interval",[n,k,.05]);m=k/n;z=1.95996398454*math.sqrt(m*(1-m)/n);l=max(0,m-z);u=min(1,m+z);C+=f*(x[1]-1e-12<=p<=x[2]+1e-12);W+=f*(l-1e-12<=p<=u+1e-12);L+=f*x[3];M+=f*(u-l)
        return [C,W,L,M,C-.95]
    if name=="venue-fee-vs-price-priority":
        n=integer(a[0],1,6);Q=integer(a[1],0,30);ck(len(a)==2+3*n);p=a[2:2+n];f=a[2+n:2+2*n];u=[integer(v,0,6) for v in a[2+2*n:]];ck(all(x<y for x,y in zip(p,p[1:])));x=B("depth-sweep-ledger",[n,Q,1e9]+p+u)[:n];y=B("fee-adjusted-venue-routing",a)[:n];T=min(Q,sum(u));cost=lambda z:sum(v*(p[i]+f[i]) for i,v in enumerate(z));c=cost(x);d=min(cost(z) for z in itertools.product(*(range(v+1) for v in u)) if sum(z)==T);ck(abs(cost(y)-d)<1e-8)
        return [c,d,c-d,T]+x+y
    if name=="rts-tridiagonal-precision":
        n=integer(a[0],2,30);f,q,r,m,p=a[1:6];ck(abs(f)<=.5 and p<=q and len(a)==6+2*n);y=a[6:6+n];mask=a[6+n:];A,b=precision(f,q,r,m,p,y,mask);z,L=chol(A,b);v=[chol(A,[float(i==j) for i in range(n)])[0][j] for j in range(n)];return z+v+[0.,0.,L]
    raise ValueError('unknown experiment')
