import math,itertools,datetime,calendar
from fractions import Fraction
def ck(b):
    if not b: raise ValueError("outside domain")
def integer(x,l,h):
    ck(l<=x<=h and x==int(x));return int(x)
def dot(x,y): return math.fsum(a*b for a,b in zip(x,y))
def pmf(p): ck(len(p)>0 and all(0<=v<=1 for v in p) and abs(sum(p)-1)<1e-10)
def tri(a):
    n=integer(a[0],2,80);ck(len(a)==3*n);d=a[1:1+n];b=a[1+n:2*n];r=a[2*n:];ck(all(d[i]>(abs(b[i-1]) if i else 0)+(abs(b[i]) if i<n-1 else 0)+1e-12 for i in range(n)));return n,d,b,r
def dense(d,b): return [[d[i] if i==j else b[min(i,j)] if abs(i-j)==1 else 0 for j in range(len(d))] for i in range(len(d))]
def chol(A,r):
    n=len(A);L=[[0.]*n for _ in A]
    for i in range(n):
        for j in range(i+1):
            v=A[i][j]-dot(L[i][:j],L[j][:j]);L[i][j]=math.sqrt(v) if i==j else v/L[j][j]
    y=[]
    for i in range(n):y.append((r[i]-dot(L[i][:i],y))/L[i][i])
    x=[0.]*n
    for i in range(n-1,-1,-1):x[i]=(y[i]-sum(L[j][i]*x[j] for j in range(i+1,n)))/L[i][i]
    return x,2*sum(math.log(L[i][i]) for i in range(n))
def res(d,b,r,x): return max(abs(dot(row,x)-v) for row,v in zip(dense(d,b),r))
def fun(k,x): return [1,x*x,x**4,math.exp(x),math.sin(x)][k]
def primitive(k,x): return [x,x**3/3,x**5/5,math.exp(x),-math.cos(x)][k]
def deriv(k,x): return [0,2*x,4*x**3,math.exp(x),math.cos(x)][k]
def pb_enum(p):
    ck(all(0<=v<=1 for v in p));f=[0.]*(len(p)+1)
    for bits in itertools.product((0,1),repeat=len(p)):f[sum(bits)]+=math.prod(v if b else 1-v for v,b in zip(p,bits))
    return f
def surv(a):
    n=integer(a[0],1,200);ck(len(a)==1+2*n);t=a[1:1+n];d=a[1+n:];ck(min(t)>=0 and all(x in (0,1) for x in d));u=sorted(set(t));return u,[sum(x>=z for x in t) for z in u],[sum(v for x,v in zip(t,d) if x==z) for z in u]
def Phi(x):return .5*math.erfc(-x/math.sqrt(2))
def normal(x):return math.exp(-x*x/2)/math.sqrt(2*math.pi)
def integrate(f,l,u):
    if l>=u:return 0.
    n=8192;h=(u-l)/n
    return h/3*(f(l)+f(u)+math.fsum((4 if j%2 else 2)*f(l+j*h) for j in range(1,n)))
def ranks2(x):
    return [2*sum(v<u for v in x)+sum(v==u for v in x)+1 for u in x]
def bond(a):
    ck(len(a)==6);F,c,m,n,A,y=a;m=integer(m,1,12);n=integer(n,1,120);ck(F>0 and 0<=c<=.2 and m in (1,2,4,12) and 0<=A<1 and -.2<=y<=.5);z=1+y/m;t=[(j+1-A)/m for j in range(n)];v=[(F*c/m+(F if j==n-1 else 0))*math.exp(-m*t[j]*math.log(z)) for j in range(n)]
    return [math.fsum(v),-math.fsum(u*w/z for u,w in zip(t,v)),math.fsum(u*(u+1/m)*w/z**2 for u,w in zip(t,v))]
def precision(f,q,r,m,p,y,mask):
    n=len(y);A=[[0.]*n for _ in range(n)];b=[0.]*n;A[0][0]=1/p;b[0]=m/p
    for i in range(n):
        if i:
            A[i-1][i-1]+=f*f/q;A[i][i]+=1/q;A[i-1][i]-=f/q;A[i][i-1]-=f/q
        if mask[i]:A[i][i]+=1/r;b[i]+=y[i]/r
    return A,b
def hmm_input(a):
    n=integer(a[0],1,12);ck(len(a)==6+n and all(0<v<1 for v in a[1:6]));p=a[1];P=[[a[2],1-a[2]],[a[3],1-a[3]]];e=a[4:6];y=[integer(v,-1,1) for v in a[6:]];return n,p,P,e,y
def hw(path,p,P,e,y):
    return (p if path[0] else 1-p)*math.prod(P[i][j] for i,j in zip(path,path[1:]))*math.prod(1 if v<0 else e[j] if v else 1-e[j] for j,v in zip(path,y))
def compute(name,a):
    ck(len(a)>0 and all(math.isfinite(v) and abs(v)<=1e9 for v in a))
    if name=="tridiagonal-ldlt":
        n,d,b,r=tri(a);x,L=chol(dense(d,b),r)
        return x+[L,res(d,b,r,x)]
    if name=="tridiagonal-pcg":
        n,d,b,r=tri(a);x,L=chol(dense(d,b),r)
        return x+[res(d,b,r,x),-.5*dot(r,x)]
    if name=="jacobi-error-bound":
        k=integer(a[0],1,200);n,d,b,r=tri(a[1:]);A=dense(d,b);G=[[-A[i][j]/d[i] if i!=j else 0 for j in range(n)] for i in range(n)];q=max(sum(map(abs,row)) for row in G);x=[0.]*n
        for _ in range(k):
         y=[r[i]/d[i]+dot(G[i],x) for i in range(n)];e=max(abs(u-v) for u,v in zip(y,x));x=y
        z,L=chol(A,r)
        return x+[res(d,b,r,x),q,q*e/(1-q),max(abs(u-v) for u,v in zip(x,z))]
    if name=="tridiagonal-inverse-diagonal":
        n,d,b,r=tri(a);A=dense(d,b);x=[]
        for i in range(n):
         y,L=chol(A,[float(j==i) for j in range(n)]);x.append(y[i])
        return x+[sum(x),L]
    if name=="weighted-isotonic-pava":
        n=integer(a[0],1,100);ck(len(a)==1+2*n);y=a[1:1+n];w=a[1+n:];ck(min(w)>0)
        x=[max(min(sum(w[l]*y[l] for l in range(j,k+1))/sum(w[j:k+1]) for k in range(i,n)) for j in range(i+1)) for i in range(n)]
        return x+[sum(v*(u-z)**2 for v,u,z in zip(w,x,y)),max([0]+[u-v for u,v in zip(x,x[1:])]),sum(v*(u-z) for v,u,z in zip(w,x,y))]
    if name=="weighted-box-budget":
        n=integer(a[0],1,80);B=a[1];ck(len(a)==2+4*n);y,w,l,u=[a[2+j*n:2+(j+1)*n] for j in range(4)];ck(min(w)>0 and all(v<=z for v,z in zip(l,u)) and sum(l)-1e-12<=B<=sum(u)+1e-12)
        f=lambda v:[min(z,max(t,s-v/q)) for s,q,t,z in zip(y,w,l,u)]
        cuts=sorted(set([q*(s-t) for s,q,t in zip(y,w,l)]+[q*(s-t) for s,q,t in zip(y,w,u)]));x=f(cuts[0])
        for c,d in zip(cuts,cuts[1:]):
         p=f(c);r=f(d);s=sum(p);t=sum(r)
         if t-1e-12<=B<=s+1e-12:
          v=c if s==t else c+(d-c)*(s-B)/(s-t);x=f(v);break
        else:
         if abs(B-sum(l))<1e-10:x=l
        return x+[.5*sum(q*(s-t)**2 for q,s,t in zip(w,x,y)),sum(x)-B]
    if name=="turnover-l1-projection":
        n=integer(a[0],1,100);R=a[1];y=a[2:];ck(len(y)==n and R>=0);lo=0.;hi=max(map(abs,y));f=lambda t:sum(max(0,abs(v)-t) for v in y)
        if f(0)<=R:hi=0
        else:
         for _ in range(100):
          m=(lo+hi)/2
          if f(m)>R:lo=m
          else:hi=m
        t=hi;x=[math.copysign(max(0,abs(v)-t),v) for v in y]
        return x+[sum(map(abs,x)),sum((v-w)**2 for v,w in zip(x,y)),t]
    if name=="two-halfspace-dykstra":
        ck(len(a)==5 and abs(a[2])<=.8);x,y,c,b,d=a;s=math.sqrt(1-c*c);h=max(0,c*x+s*y-d);v=[(x,y),(min(x,b),y),(x-h*c,y-h*s),(b,(d-c*b)/s)];u,z=min((p for p in v if p[0]<=b+1e-12 and c*p[0]+s*p[1]<=d+1e-12),key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
        return [u,z,(u-x)**2+(z-y)**2,max(0,u-b,c*u+s*z-d)]
    if name=="simpson-error-ledger":
        ck(len(a)==4);k=integer(a[0],0,4);n=integer(a[1],2,2000);l,u=a[2:];ck(n%2==0 and -3<=l<u<=3)
        def f(m):
         h=(u-l)/m;return sum(h*(fun(k,l+j*h)+4*fun(k,l+(j+1)*h)+fun(k,l+(j+2)*h))/3 for j in range(0,m,2))
        x=f(n);y=f(2*n);z=y+(y-x)/15;e=primitive(k,u)-primitive(k,l)
        return [x,y,z,e,x-e,y-e,z-e]
    if name=="gauss-legendre-panel":
        ck(len(a)==4);k=integer(a[0],0,4);n=integer(a[1],1,1000);l,u=a[2:];ck(-3<=l<u<=3);h=(u-l)/(2*n)
        def calc(nodes,w):return math.fsum(h*v*fun(k,l+(2*i+1+t)*h) for i in range(n) for t,v in zip(nodes,w))
        x=calc([-1/math.sqrt(3),1/math.sqrt(3)],[1,1]);y=calc([-math.sqrt(.6),0,math.sqrt(.6)],[5/9,8/9,5/9]);z=primitive(k,u)-primitive(k,l)
        return [x,y,z,x-z,y-z]
    if name=="chebyshev-barycentric":
        ck(len(a)==3);k=integer(a[0],0,4);n=integer(a[1],1,30);x=a[2];ck(abs(x)<=1);z=[math.cos(math.pi*j/n) for j in range(n+1)];t=fun(k,x);p=math.fsum(fun(k,u)*math.prod((x-v)/(u-v) for j,v in enumerate(z) if i!=j) for i,u in enumerate(z))
        return [p,t,p-t]
    if name=="richardson-first-derivative":
        ck(len(a)==3);k=integer(a[0],0,4);x,h=a[1:];ck(abs(x)<=2 and 1e-4<=h<=.5);f=lambda h:(fun(k,x+h)-fun(k,x-h))/(2*h);p=f(h);q=f(h/2);r=q+(q-p)/3;t=deriv(k,x)
        return [p,q,r,t,p-t,q-t,r-t]
    if name=="srs-exact-total":
        N=integer(a[0],2,15);n=integer(a[1],1,N);y=a[2:];ck(len(y)==N);T=sum(y);z=[N*sum(v)/n for v in itertools.combinations(y,n)];V=N*N/n*(1-n/N)*sum((v-T/N)**2 for v in y)/(N-1)
        return [T,sum(z)/len(z),sum((v-T)**2 for v in z)/len(z),V]
    if name=="stratified-integer-allocation":
        H=integer(a[0],2,5);n=integer(a[1],H,60);ck(len(a)==2+2*H);N=[integer(v,1,12) for v in a[2:2+H]];s=a[2+H:];ck(min(s)>0 and n<=sum(N));v=[(u*w)**2 for u,w in zip(N,s)];f=lambda x:sum(z*(1/k-1/m) for z,k,m in zip(v,x,N));best=min(f(x) for x in itertools.product(*(range(1,m+1) for m in N)) if sum(x)==n);x=[1]*H;u=x[:]
        for _ in range(n-H):
         j=-1;b=-1
         for i in range(H):
          if x[i]<N[i] and v[i]/(x[i]*(x[i]+1))>b+1e-12:j=i;b=v[i]/(x[i]*(x[i]+1))
         x[j]+=1;u[next(i for i in range(H) if u[i]<N[i])]+=1
        ck(abs(f(x)-best)<1e-8)
        return x+[best,f(u)-best]
    if name=="hansen-hurwitz-exact":
        N=integer(a[0],1,100);m=integer(a[1],1,10000);ck(len(a)==2+2*N);y=a[2:2+N];p=a[2+N:];pmf(p);ck(min(p)>0);T=sum(y);v=sum(z*z/w for z,w in zip(y,p))-T*T;u=N*sum(z*z for z in y)-T*T
        return [T,v,v/m,u/m,(u-v)/m]
    if name=="bernoulli-ht-total":
        N=integer(a[0],1,100);ck(len(a)==1+3*N);y,p,z=[a[1+j*N:1+(j+1)*N] for j in range(3)];ck(all(0<w<=1 and i in (0,1) and (w<1 or i==1) for w,i in zip(p,z)));t=[u/w for u,w in zip(y,p)];v=[w*(u-s)**2+(1-w)*s*s for u,w,s in zip(t,p,y)]
        return [sum(y),dot(t,z),sum(v),sum(i*w/p0 for i,w,p0 in zip(z,v,p)),sum(z)]
    if name=="finite-control-variate":
        n=integer(a[0],2,100);ck(len(a)==1+3*n);p,x,y=[a[1+j*n:1+(j+1)*n] for j in range(3)];pmf(p);m=dot(p,x);v=dot(p,y);A=dot(p,[z*z for z in x])-m*m;B=dot(p,[z*z for z in y])-v*v;C=dot(p,[u*w for u,w in zip(x,y)])-m*v;ck(B>1e-12);W=max(0,A-C*C/B)
        return [m,A,C/B,W,A-W]
    if name=="finite-antithetic-efficiency":
        n=integer(a[0],2,100);x=a[1:];ck(len(x)==n);m=sum(x)/n;v=sum((u-m)**2 for u in x)/n;c=sum((u-m)*(w-m) for u,w in zip(x,x[::-1]))/n;w=sum(((u+z)/2-m)**2 for u,z in zip(x,x[::-1]))/n;q=sum(((u+z)/2-m)**2 for u in x for z in x)/(n*n)
        return [m,v,c,w,q,q-w]
    if name=="finite-importance-proposal":
        n=integer(a[0],1,100);ck(len(a)==1+3*n);p,q,f=[a[1+j*n:1+(j+1)*n] for j in range(3)];pmf(p);pmf(q);ck(min(q)>0);m=dot(p,f);r=[u/v for u,v in zip(p,q)];v=dot(p,[z*z for z in f])-m*m;w=dot(q,[(u*z)**2 for u,z in zip(r,f)])-m*m;s=dot(p,[abs(z) for z in f]);e=dot(q,[u*u for u in r])
        return [m,max(0,v),max(0,w),max(0,s*s-m*m),e,1/e]
    if name=="stratified-mc-variance":
        H=integer(a[0],2,20);ck(len(a)==1+4*H);w,m,v,n=[a[1+j*H:1+(j+1)*H] for j in range(4)];pmf(w);ck(min(w)>0 and min(v)>0);n=[integer(x,1,10000) for x in n];M=dot(w,m);V=dot(w,v);B=dot(w,[x*x for x in m])-M*M;N=sum(n);s=sum(p*p*u/k for p,u,k in zip(w,v,n));q=dot(w,[math.sqrt(x) for x in v])**2/N
        return [M,V,B,(V+B)/N,s,(V+B)/N-s,q]
    if name=="heterogeneous-default-count":
        n=integer(a[0],1,16);p=a[1:];ck(len(p)==n);f=pb_enum(p);m=sum(i*v for i,v in enumerate(f));v=sum((i-m)**2*w for i,w in enumerate(f))
        return f+[m,v,sum(f)]
    if name=="default-tail-attribution":
        n=integer(a[0],1,16);k=integer(a[1],1,n);p=a[2:];ck(len(p)==n and all(0<v<1 for v in p));q=0.;x=[0.]*n;M=0.
        for b in itertools.product((0,1),repeat=n):
         c=sum(b)
         if c>=k:
          w=math.prod(v if z else 1-v for v,z in zip(p,b));q+=w;M+=c*w
          for i,z in enumerate(b):x[i]+=z*w
        ck(q>1e-14)
        return [q]+[u/q for u in x]+[M/q,sum(p)]
    if name=="beta-binomial-default-mixture":
        ck(len(a)==3);n=integer(a[0],1,100);u,v=a[1:];ck(.2<=u<=100 and .2<=v<=100);B=lambda x,y:math.lgamma(x)+math.lgamma(y)-math.lgamma(x+y);f=[math.exp(math.log(math.comb(n,k))+B(u+k,v+n-k)-B(u,v)) for k in range(n+1)];s=sum(f);f=[v/s for v in f];m=sum(i*v for i,v in enumerate(f));w=sum((i-m)**2*v for i,v in enumerate(f));p=u/(u+v)
        return f+[m,w,n*p*(1-p),1/(u+v+1),sum(f)]
    if name=="two-regime-default-count":
        n=integer(a[0],1,12);k=integer(a[1],1,n);w=a[2];ck(len(a)==3+2*n and 0<=w<=1);p=a[3:3+n];q=a[3+n:];f=pb_enum(p);g=pb_enum(q);r=[w*u+(1-w)*v for u,v in zip(p,q)];h=pb_enum(r);z=[w*u+(1-w)*v for u,v in zip(f,g)];M=sum(r);V=w*sum(u*(1-u) for u in p)+(1-w)*sum(u*(1-u) for u in q);B=w*(1-w)*(sum(p)-sum(q))**2
        return z+h+[sum(z[k:]),sum(h[k:]),M,V+B,sum(u*(1-u) for u in r),B]
    if name=="kaplan-meier-greenwood":
        t,y,d=surv(a);S=[];W=[]
        for i in range(len(t)):
         s=math.prod(1-b/u for u,b in zip(y[:i+1],d[:i+1]));z=sum(b/(u*(u-b)) for u,b in zip(y[:i+1],d[:i+1]) if u>b)
         S.append(s);W.append(s*s*z if s else 0.)
        return [len(t)]+t+y+d+S+W
    if name=="nelson-aalen-hazard":
        t,y,d=surv(a);r=[v/u for u,v in zip(y,d)];H=list(itertools.accumulate(r));W=list(itertools.accumulate(v/u**2 for u,v in zip(y,d)));S=[math.prod(1-v for v in r[:i+1]) for i in range(len(r))]
        return [len(t)]+t+H+W+[math.exp(-x) for x in H]+S
    if name=="restricted-mean-survival":
        T=a[0];t,y,d=surv(a[1:]);ck(0<=T<=t[-1]);cuts=sorted(set([0,T]+[x for x in t if x<T]));S=lambda z:math.prod(1-v/u for x,u,v in zip(t,y,d) if x<=z);E=lambda z:math.exp(-sum(v/u for x,u,v in zip(t,y,d) if x<=z));M=sum((v-u)*S((u+v)/2) for u,v in zip(cuts,cuts[1:]));N=sum((v-u)*E((u+v)/2) for u,v in zip(cuts,cuts[1:]))
        return [M,N,S(T),E(T)]
    if name=="two-sample-logrank":
        n=integer(a[0],2,200);ck(len(a)==1+3*n);t,d,g=[a[1+j*n:1+(j+1)*n] for j in range(3)];ck(min(t)>=0 and all(x in (0,1) for x in d+g) and 0<sum(g)<n);O=E=V=0.
        for u in sorted(set(t)):
         r=[i for i,x in enumerate(t) if x>=u];z=[i for i,x in enumerate(t) if x==u and d[i]];Y=len(r);Y1=sum(g[i] for i in r);D=len(z);O+=sum(g[i] for i in z);p=Y1/Y;E+=D*p
         if Y>1: V+=D*p*(1-p)*(Y-D)/(Y-1)
        ck(V>1e-12)
        return [O,E,O-E,V,(O-E)**2/V]
    if name=="bridge-crossing-probability":
        ck(len(a)==4);x,y,s,t=a;ck(abs(x)<=3 and abs(y)<=3 and .05<=s<=2 and .01<=t<=5);z=-2*x*y/(s*s*t) if min(x,y)>0 else 0
        return [math.exp(z),-math.expm1(z),z]
    if name=="bridge-path-payoff":
        n=integer(a[0],1,200);s,T,D,K=a[1:5];x=a[5:];ck(len(x)==n+1 and .05<=s<=2 and .01<=T<=5 and 0<D<=1 and K>=0 and max(map(abs,x))<=3);disc=float(min(x)>0);p=math.exp(sum(math.log(-math.expm1(-2*u*v*n/(s*s*T))) for u,v in zip(x,x[1:]))) if disc else 0.;v=D*max(0,math.exp(x[-1])-K)
        return [disc,p,v,v*p,v*(1-p),v*(disc-p)]
    if name=="drifted-first-passage":
        ck(len(a)==4);x,m,s,T=a;ck(0<x<=2 and abs(m)<=.3 and .15<=s<=1 and .1<=T<=3);v=s*math.sqrt(T);mu=x+m*T;lo=max(-12.,-mu/v);p=Phi(mu/v);S=integrate(lambda z:normal(z)*(-math.expm1(-2*x*max(0,mu+v*z)/(s*s*T))),lo,12.)
        return [S,1-S,p,p-S]
    if name=="down-out-call-reflection":
        ck(len(a)==6);x,K,r,q,s,T=a;ck(0<x<=1 and 1<=K<=3 and 0<=r<=.1 and 0<=q<=.1 and .15<=s<=1 and .1<=T<=2);m=x+(r-q-s*s/2)*T;v=s*math.sqrt(T);lo=max(-12.,(math.log(K)-m)/v);D=math.exp(-r*T);f=lambda z:normal(z)*max(0,math.exp(m+v*z)-K);C=D*integrate(f,lo,12.);O=D*integrate(lambda z:f(z)*(-math.expm1(-2*x*max(0,m+v*z)/(s*s*T))),lo,12.)
        return [C,O,C-O,0.]
    if name=="lot-selection-knapsack":
        n=integer(a[0],1,16);B=integer(a[1],0,400);ck(len(a)==2+2*n);c=[integer(x,1,100) for x in a[2:2+n]];r=[integer(x,-100,100) for x in a[2+n:]];best=(0,0,0)
        for m in range(1<<n):
         b=sum(c[i] for i in range(n) if m>>i&1)
         if b<=B:best=max(best,(sum(r[i] for i in range(n) if m>>i&1),-b,-m))
        v,b,m=best;m=-m
        return [v,-b]+[(m>>i)&1 for i in range(n)]
    if name=="separable-integer-lots":
        n=integer(a[0],1,8);L=integer(a[1],0,48);ck(len(a)==2+3*n);u=[integer(x,0,6) for x in a[2:2+n]];y=a[2+n:2+2*n];w=[integer(x,1,20) for x in a[2+2*n:]];ck(L<=sum(u) and all(abs(x)<=20 and 2*x==math.floor(2*x) for x in y));dp={0:(0,())}
        for U,Y,W in zip(u,y,w):
         nd={}
         for b,(v,x) in dp.items():
          for k in range(min(U,L-b)+1):
           cand=(v+W*(k-Y)**2,x+(-k,));j=b+k
           if j not in nd or cand<nd[j]:nd[j]=cand
         dp=nd
        z,x=dp[L];return [-v for v in x]+[z,0]
    if name=="cardinality-trade-tracking":
        n=integer(a[0],1,7);B=integer(a[1],0,21);K=integer(a[2],0,n);ck(len(a)==3+2*n);y=[integer(v,-6,6) for v in a[3:3+n]];u=[integer(v,0,3) for v in a[3+n:]];z=min((sum((q-abs(t))**2 for q,t in zip(x,y)),sum(x),sum(v>0 for v in x),x) for x in itertools.product(*(range(v+1) for v in u)) if sum(x)<=B and sum(v>0 for v in x)<=K)
        return list(z[:3])+[math.copysign(v,t) for v,t in zip(z[3],y)]
    if name=="capacity-one-assignment":
        n=integer(a[0],1,8);ck(len(a)==1+n*n);c=[integer(v,-100,100) for v in a[1:]];z,x=min((sum(c[i*n+j] for i,j in enumerate(p)),p) for p in itertools.permutations(range(n)));L=sum(min(c[i*n:(i+1)*n]) for i in range(n))
        return [z]+list(x)+[L,z-L]
    if name=="hedge-static-regret":
        m=integer(a[0],2,20);T=integer(a[1],1,200);e=a[2];ck(.01<=e<=5 and len(a)==3+m*T and all(0<=x<=1 for x in a[3:]));L=[0.]*m;v=0.
        def weights(L):
         b=min(L);w=[math.exp(-e*(z-b)) for z in L];s=sum(w);return [z/s for z in w]
        for t in range(T):
         x=a[3+t*m:3+(t+1)*m];v+=dot(weights(L),x);L=[u+w for u,w in zip(L,x)]
        b=min(L)
        return [v,b,v-b,math.log(m)/e+e*T/8]+weights(L)
    if name=="fixed-share-path-mixture":
        m=integer(a[0],2,4);T=integer(a[1],1,7);e,al=a[2:4];ck(.1<=e<=3 and .01<=al<=.9 and len(a)==4+m*T and all(0<=v<=1 for v in a[4:]));M=lambda i,j:(1-al if i==j else 0)+al/m;L=[a[4+t*m:4+(t+1)*m] for t in range(T)];v=0.;w=[1/m]*m
        for t in range(T):
         v+=dot(w,L[t]);s=[w[j]*math.exp(-e*L[t][j]) for j in range(m)];z=sum(s);w=[sum(s[i]*M(i,j) for i in range(m))/z for j in range(m)]
        terms=[]
        for path in itertools.product(range(m),repeat=T):
         p=math.prod(M(i,j) for i,j in zip(path,path[1:]))/m;l=sum(L[t][j] for t,j in enumerate(path));terms.append((p*math.exp(-e*l),l-math.log(p)/e))
        Z=-math.log(math.fsum(x for x,y in terms))/e;b=min(y for x,y in terms)
        return [v,Z,b,b-Z,min(sum(row[j] for row in L) for j in range(m))]+w
    if name=="specialist-logloss":
        m=integer(a[0],2,20);T=integer(a[1],1,100);ck(len(a)==2+T+T*m);y=[integer(v,0,1) for v in a[2:2+T]];l=[-math.log(m)]*m;L=0.;r=[0.]*m
        for t,b in enumerate(y):
         q=a[2+T+t*m:2+T+(t+1)*m];ck(all(v==-1 or .01<=v<=.99 for v in q));active=[j for j in range(m) if q[j]!=-1];ck(active);p={j:q[j] if b else 1-q[j] for j in active};s=max(l[j] for j in active);g=sum(math.exp(l[j]-s)*p[j] for j in active)/sum(math.exp(l[j]-s) for j in active);L-=math.log(g)
         for j in active:
          v=math.log(p[j])-math.log(g);l[j]+=v;r[j]+=v
        return [L]+r+[math.exp(x) for x in l]+[max(0,max(r)-math.log(m))]
    if name=="expert-account-wealth":
        m=integer(a[0],2,20);T=integer(a[1],1,100);ck(len(a)==2+m*T and all(.5<=v<=1.5 for v in a[2:]));x=[math.prod(a[2+t*m+j] for t in range(T)) for j in range(m)];W=sum(x)/m
        return [W]+x+[math.log(max(x)/W),math.log(m),0]
    if name=="exact-signed-rank":
        n=integer(a[0],1,18);ck(len(a)==1+n);d=[x for x in a[1:] if x!=0];ck(bool(d));r=ranks2(list(map(abs,d)));R=sum(r);W=sum(v for v,x in zip(r,d) if x>0);p=sum(abs(2*sum(v*b for v,b in zip(r,z))-R)>=abs(2*W-R) for z in itertools.product((0,1),repeat=len(r)))/2**len(r)
        return [len(d),W/2,R/4,p,sum(v*v for v in r)/16]
    if name=="exact-rank-sum":
        n=integer(a[0],1,17);m=integer(a[1],1,18-n);N=n+m;ck(len(a)==2+N);x=a[2:];r=ranks2(x);W=sum(r[:n]);center=n*(N+1);p=sum(abs(sum(z)-center)>=abs(W-center) for z in itertools.combinations(r,n))/math.comb(N,n);U=sum((u>v)+.5*(u==v) for u in x[:n] for v in x[n:]);V=n*m/(N*(N-1))*sum((v/2-(N+1)/2)**2 for v in r)
        return [U,U/(n*m),p,V]
    if name=="kendall-tau-b-ledger":
        n=integer(a[0],2,200);ck(len(a)==1+2*n);x=a[1:1+n];y=a[1+n:];pair=sorted(zip(x,y));choose=lambda s:sum(c*(c-1)//2 for c in [sum(z==u for z in s) for u in set(s)]);Z=choose(pair);X=choose(x)-Z;Y=choose(y)-Z;D=sum(a<c and b>d for i,(a,b) in enumerate(pair) for c,d in pair[i+1:]);C=n*(n-1)//2-X-Y-Z-D;q=math.sqrt((C+D+X)*(C+D+Y))
        return [C,D,X,Y,Z,(C-D)/q if q else 0]
    if name=="spearman-permutation-exact":
        n=integer(a[0],3,8);ck(len(a)==1+2*n);x=[v-n-1 for v in ranks2(a[1:1+n])];y=[v-n-1 for v in ranks2(a[1+n:])];A=sum(v*v for v in x);B=sum(v*v for v in y);ck(A>0 and B>0);C=sum(u*v for u,v in zip(x,y));P=set(itertools.permutations(y));p=sum(abs(sum(u*v for u,v in zip(x,z)))>=abs(C) for z in P)/len(P)
        return [C/math.sqrt(A*B),p,len(P)]
    if name=="contract-daycount-fractions":
        ck(len(a)==6);y,m,d,Y,M,D=[int(v) for v in a];ck(all(v==int(v) for v in a) and 1900<=y<=2100 and 1900<=Y<=2100);l=datetime.date(y,m,d);u=datetime.date(Y,M,D);ck(l<=u);n=(u-l).days;v=0.
        for k in range(y,Y+1):
         p=max(l,datetime.date(k,1,1));q=min(u,datetime.date(k+1,1,1));v+=max(0,(q-p).days)/(366 if calendar.isleap(k) else 365)
        return [n,n/360,n/365,v,(360*(Y-y)+30*(M-m)+min(D,30)-min(d,30))/360]
    if name=="regular-coupon-clean-dirty":
        P,d1,d2=bond(a);AI=a[0]*a[1]*a[4]/a[2]
        return [P,AI,P-AI,-d1/P,d2/P,-d1*1e-4]
    if name=="coupon-bond-yield-inversion":
        ck(len(a)==6 and a[5]>0);P=a[5];l=-.2;h=.5;ck(bond(a[:5]+[h])[0]-1e-8<=P<=bond(a[:5]+[l])[0]+1e-8);y=0.
        for _ in range(100):
         v,d,c=bond(a[:5]+[y])
         if abs(v-P)<1e-12*max(1,P):break
         if v>P:l=y
         else:h=y
         z=y-(v-P)/d;y=z if l<z<h else (l+h)/2
        v,d,c=bond(a[:5]+[y])
        return [y,v,v-P,-d/v,c/v]
    if name=="coupon-bond-forward-carry":
        ck(len(a)>=5);C,A,B,D=a[:4];n=integer(a[4],0,100);ck(C>=0 and A>=0 and B>=0 and 0<D<=2 and len(a)==5+2*n);c=a[5:5+n];d=a[5+n:];ck(all(x>=0 for x in c) and all(0<x<=2 for x in d));S=C+A;p=dot(c,d);ck(S>=p);f=S/D;g=sum(x*y/D for x,y in zip(c,d));F=f-g
        return [S,p,F,F-B,f,g,0]
    if name=="design-information-metrics":
        n=integer(a[0],2,100);ck(len(a)==3+2*n);x=a[1:n+1];w=a[n+1:2*n+1];pmf(w);m=dot(x,w);d=sum(v*(z-m)**2 for z,v in zip(x,w));ck(d>1e-12);t=d+m*m;c,e=a[-2:];h=[1+(z-m)**2/d for z in x];return [d,1+(1+m*m)/d,2*d/(1+t+math.hypot(1-t,2*m)),c*c+(e-m*c)**2/d,max(h),dot(h,w)]
    if name=="endpoint-d-optimal-design":
        ck(len(a)==4);n=integer(a[0],2,200);l,h,q=a[1:];ck(l<h and 0<q<1);o=(h-l)**2/4;d=q*(1-q)*(h-l)**2;return [d,o,math.sqrt(4*q*(1-q)),max(1/q,1/(1-q)),2,o-d]
    if name=="integer-endpoint-design":
        ck(len(a)==3);n=integer(a[0],2,200);l,h=a[1:];ck(l<h);k=n//2;o=(h-l)**2/4;d=k*(n-k)/n**2*(h-l)**2;return [k,n-k,d,o,math.sqrt(d/o)]
    if name=="rank-one-information-update":
        ck(len(a)==7);A,B,C,x,w,c,e=a;d=A*C-B*B;ck(A>0 and d>1e-12 and w>=0);f=[1,x];z,_=chol([[A,B],[B,C]],f);u,_=chol([[A,B],[B,C]],[c,e]);v=dot([c,e],u);h=dot(f,z);r=w*dot([c,e],z)**2/(1+w*h);return [d,d*(1+w*h),v,v-r,r,r]
    if name=="clopper-pearson-interval":
        ck(len(a)==3);n=integer(a[0],1,200);k=integer(a[1],0,n);al=a[2];ck(0<al<1)
        def tail(p,lo,hi):return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(lo,hi+1))
        L=0.;U=1.
        if k:
         l,h=0.,1.
         for _ in range(70):
          m=(l+h)/2
          if tail(m,k,n)<al/2:l=m
          else:h=m
         L=(l+h)/2
        if k<n:
         l,h=0.,1.
         for _ in range(70):
          m=(l+h)/2
          if tail(m,0,k)>al/2:l=m
          else:h=m
         U=(l+h)/2
        return [k/n,L,U,U-L]
    if name=="fisher-conditional-test":
        ck(len(a)==4);A,B,C,D=[integer(x,0,200) for x in a];n=A+B+C+D;r=A+B;c=A+C;ck(0<n<=200);p={j:math.comb(c,j)*math.comb(n-c,r-j) for j in range(max(0,r+c-n),min(r,c)+1)};z=math.comb(n,r);return [p[A]/z,sum(v for j,v in p.items() if j<=A)/z,sum(v for j,v in p.items() if j>=A)/z,sum(v for v in p.values() if v<=p[A])/z,r*c/n]
    if name=="mcnemar-exact-pairs":
        ck(len(a)==2);b,c=[integer(v,0,100) for v in a];n=b+c;return [n,b-c,min(1,2*sum(math.comb(n,j) for j in range(min(b,c)+1))/2**n),max(0,abs(b-c)-1)**2/n] if n else [0,0,1,0]
    if name=="multiple-testing-adjustments":
        n=integer(a[0],1,200);p=a[1:];ck(len(p)==n and all(0<=v<=1 for v in p));ix=sorted(range(n),key=lambda i:p[i]);H=sum(1/j for j in range(1,n+1));h=[0.]*n;b=h.copy();y=h.copy()
        for i,k in enumerate(ix):
         h[k]=min(1,max((n-j)*p[ix[j]] for j in range(i+1)));b[k]=min(1,min(n*p[ix[j]]/(j+1) for j in range(i,n)));y[k]=min(1,H*b[k])
        return h+b+y
    if name=="depth-sweep-ledger":
        n=integer(a[0],1,100);Q,L=a[1:3];ck(Q>=0 and L>=0 and len(a)==3+2*n);p=a[3:3+n];v=a[3+n:];ck(min(p)>0 and min(v)>=0 and all(x<y for x,y in zip(p,p[1:])));u=[v if x<=L else 0 for x,v in zip(p,v)];s=[0]+list(itertools.accumulate(u));x=[min(Q,b)-min(Q,a) for a,b in zip(s,s[1:])];z=sum(x);C=dot(x,p)
        return x+[z,Q-z,C,C/z if z else 0,C-z*p[0]]
    if name=="fifo-queue-event-ledger":
        n=integer(a[0],1,100);A,O,B=[integer(x,0,100) for x in a[1:4]];ck(len(a)==4+2*n);q=[0]*A+[1]*O+[2]*B;F=0;v=[]
        for i in range(n):
         t=integer(a[4+2*i],0,3);z=integer(a[5+2*i],0,100);r=0
         if t==0:q.extend([2]*z)
         elif t in (1,2):
          p=0 if t==1 else 2;ck(q.count(p)>=z)
          for _ in range(z):q.remove(p)
         else:F+=q[:z].count(1);r=max(0,z-len(q));q=q[z:]
         v.extend([q.count(0),q.count(1),q.count(2),F,r])
        return v
    if name=="fee-adjusted-venue-routing":
        n=integer(a[0],1,8);Q=integer(a[1],0,40);ck(len(a)==2+3*n);p=a[2:2+n];f=a[2+n:2+2*n];v=[integer(x,0,6) for x in a[2+2*n:]];ck(all(x>0 and x+y>0 for x,y in zip(p,f)));q=sorted((p[i]+f[i],i) for i in range(n) for _ in range(v[i]))[:Q];x=[sum(i==j for _,j in q) for i in range(n)];P=dot(x,p);F=dot(x,f)
        return x+[sum(x),Q-sum(x),P+F,P,F]
    if name=="fifo-prorata-allocation":
        n=integer(a[0],1,50);Q=integer(a[1],0,100);v=[integer(x,0,100) for x in a[2:]];ck(len(v)==n);T=min(Q,sum(v));s=[0]+list(itertools.accumulate(v));x=[min(T,b)-min(T,a) for a,b in zip(s,s[1:])];z=[Fraction(T*u,sum(v)) for u in v] if sum(v) else [Fraction(0)]*n;y=[int(u) for u in z];k=T-sum(y)
        for i in sorted(range(n),key=lambda i:-(z[i]-y[i]))[:k]:y[i]+=1
        return x+y+[T,Q-T,sum(abs(a-b) for a,b in zip(x,y))]
    if name=="scalar-rts-batch-posterior":
        n=integer(a[0],1,30);ck(len(a)==6+2*n);f,q,r,m,p=a[1:6];ck(abs(f)<=1 and .01<=q<=10 and .01<=r<=10 and .01<=p<=10 and all(v in (0,1) for v in a[6+n:]));y=a[6:6+n];mask=a[6+n:];M=[];P=[]
        for k in range(1,n+1):
         A,b=precision(f,q,r,m,p,y[:k],mask[:k]);z,_=chol(A,b);u,_=chol(A,[float(i==k-1) for i in range(k)]);M.append(z[-1]);P.append(u[-1])
        A,b=precision(f,q,r,m,p,y,mask);z,_=chol(A,b);v=[chol(A,[float(i==j) for i in range(n)])[0][j] for j in range(n)]
        return M+P+z+v
    if name=="smoothed-transition-moments":
        n=integer(a[0],2,30);ck(len(a)==6+2*n);f,q,r,m,p=a[1:6];ck(abs(f)<=1 and .01<=q<=10 and .01<=r<=10 and .01<=p<=10 and all(v in (0,1) for v in a[6+n:]));y=a[6:6+n];mask=a[6+n:];A,b=precision(f,q,r,m,p,y,mask);z,_=chol(A,b);C=[chol(A,[float(i==j) for i in range(n)])[0] for j in range(n)];c=[C[i][i+1] for i in range(n-1)];e=[(z[i+1]-f*z[i])**2+C[i+1][i+1]+f*f*C[i][i]-2*f*c[i] for i in range(n-1)]
        return c+e+[sum(e),sum((x-u)**2+C[i][i] for i,(x,u,v) in enumerate(zip(y,z,mask)) if v)]
    if name=="binary-hmm-forward-backward":
        n,p,P,e,y=hmm_input(a);f=[];s=[0.]*n;x=[0.]*(4*(n-1))
        for t in range(1,n+1):
         z=[(path,hw(path,p,P,e,y[:t])) for path in itertools.product((0,1),repeat=t)];w=sum(v for _,v in z);f.append(sum(v for path,v in z if path[-1])/w)
        for path,v in z:
         for i,j in enumerate(path):s[i]+=v*j/w
         for i,(j,k) in enumerate(zip(path,path[1:])):x[4*i+2*j+k]+=v/w
        return [math.log(w)]+f+s+x
    if name=="hmm-viterbi-posterior":
        n,p,P,e,y=hmm_input(a);z=[(path,hw(path,p,P,e,y)) for path in itertools.product((0,1),repeat=n)];w=sum(v for _,v in z);m=max(v for _,v in z);path=min(path for path,v in z if math.log(v)>=math.log(m)-1e-12);v=hw(path,p,P,e,y);s=[int(sum(v*path[i] for path,v in z)/w>.5+1e-12) for i in range(n)]
        return list(path)+s+[math.log(v),v/w,hw(s,p,P,e,y)/w,sum(i!=j for i,j in zip(path,s))]
    raise ValueError('unknown model')
