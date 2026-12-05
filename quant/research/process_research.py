"""Independent reference computations for stochastic processes and statistical research."""
import math
import cmath
import itertools
import sys

def need(x):
    if not x:
        raise ValueError("outside documented domain")
def integer(x,l,r):
    need(l<=x<=r and x==int(x))
    return int(x)
def prob(x):
    return 0<=x<=1
def pmf(p):
    need(len(p)>0 and all(prob(x) for x in p) and abs(sum(p)-1)<1e-10)
def paircent(x,y,z):
    n=len(x);out=[0.]*6
    for i in range(n):
        for j in range(i+1,n):
            a=x[i]-x[j];b=y[i]-y[j];c=z[i]-z[j]
            for k,v in enumerate((a*a,b*b,c*c,a*c,b*c,a*b)): out[k]+=v/n
    return out
def quadset(A,B,C,l,u):
    roots=[]
    if abs(A)<1e-14:
        if abs(B)>1e-14: roots=[-C/B]
    else:
        D=B*B-4*A*C
        if D>=-1e-14:
            s=math.sqrt(max(0,D));q=-.5*(B+math.copysign(s,B))
            roots=[q/A,C/q] if q else [-B/(2*A)]
    cuts=sorted([l,u]+[v for v in roots if l<v<u]);z=[]
    for x in cuts:
        if not z or x-z[-1]>1e-12: z.append(x)
    f=lambda x:A*x*x+B*x+C
    pieces=[]
    for i,x in enumerate(z):
        if f(x)<=1e-10: pieces.append([x,x])
        if i+1<len(z) and f((x+z[i+1])/2)<=0: pieces.append([x,z[i+1]])
    merged=[]
    for a,b in pieces:
        if merged and a<=merged[-1][1]+1e-10: merged[-1][1]=max(merged[-1][1],b)
        else: merged.append([a,b])
    return [len(merged)]+[x for v in merged for x in v]
def eye(n):
    return [float(i==j) for i in range(n) for j in range(n)]
def matmul(a,b,n):
    return [sum(a[i*n+k]*b[k*n+j] for k in range(n)) for i in range(n) for j in range(n)]
def transition(p,n):
    need(len(p)==n*n)
    for i in range(n): pmf(p[i*n:(i+1)*n])
    need(p[-n:]==[0]*(n-1)+[1])
def compute(name,a):
    need(len(a)>0 and all(math.isfinite(x) and abs(x)<=1e9 for x in a))
    if name=="poisson-exposure-scale":
        n=integer(a[0],1,100);need(len(a)==1+3*n);k=[integer(x,0,1000) for x in a[1:1+n]];u=a[1+n:1+2*n];v=a[1+2*n:];need(min(u+v)>0);e=[x*y for x,y in zip(u,v)];S=sum(k);E=sum(e);t=S/E
        L=sum((x*math.log(t*y) if x else 0)-t*y-math.lgamma(x+1) for x,y in zip(k,e))
        return [t,L,S,S,E/t if t else 0]
    if name=="hawkes-rescaled-gaps":
        need(len(a)>=6);mu,al,b,h,T=a[:5];n=integer(a[5],0,200);t=a[6:];need(len(t)==n and mu>0 and 0<=al<b and h>=0 and T>0 and all(x<y for x,y in zip([0]+t,t+[T])))
        def C(u): return mu*u+h*(-math.expm1(-b*u))/b+sum(al*(-math.expm1(-b*(u-v)))/b for v in t if v<u)
        c=[C(x) for x in [0]+t+[T]];L=sum(math.log(mu+h*math.exp(-b*u)+sum(al*math.exp(-b*(u-v)) for v in t[:i])) for i,u in enumerate(t));H=h*math.exp(-b*T)+sum(al*math.exp(-b*(T-v)) for v in t)
        return [c[-1],L-c[-1],H]+[y-x for x,y in zip(c,c[1:])]
    if name=="hawkes-conditional-forecast":
        need(len(a)==5);m,al,b,h,T=a;need(m>0 and 0<=al<b and h>=0 and T>=0);d=b-al;H=al*m/d;r=-math.expm1(-d*T);end=m+h+(H-h)*r
        count=(m+h)*T+(H-h)*(T-r/d)
        return [m+H,end,count,m+h,(m+h)*T]
    if name=="hawkes-amplitude-information":
        need(len(a)>=5);m,al,b,T=a[:4];n=integer(a[4],0,200);t=a[5:];need(len(t)==n and m>0 and 0<=al<b and T>0 and all(x<y for x,y in zip([0]+t,t+[T])));r=[sum(math.exp(-b*(u-v)) for v in t[:i]) for i,u in enumerate(t)];z=[m+al*x for x in r];B=sum(-math.expm1(-b*(T-x))/b for x in t)
        return [sum(math.log(x) for x in z)-m*T-al*B,sum(1/x for x in z)-T,sum(x/y for x,y in zip(r,z))-B,sum(1/x**2 for x in z),sum(x/y**2 for x,y in zip(r,z)),sum((x/y)**2 for x,y in zip(r,z))]
    if name=="borel-cluster-progeny":
        need(len(a)==2 and 0<=a[0]<1);e=a[0];K=integer(a[1],1,100);p=[math.exp(-e)]
        for k in range(1,K): p.append(p[-1]*e*math.exp(-e+(k-1)*math.log1p(1/k)))
        return p+[max(0.,1-sum(p)),1/(1-e),e/(1-e)**3]
    if name=="piecewise-event-compensator":
        m=integer(a[0],1,100);n=integer(a[1],0,200);need(len(a)==2+2*m+n);d=a[2:2+m];v=a[2+m:2+2*m];t=a[2+2*m:];need(min(d+v)>0);b=[0]+list(itertools.accumulate(d));need(all(x<y for x,y in zip([0]+t,t+[b[-1]])))
        def C(u): return sum(w*max(0,min(z,u-s)) for w,z,s in zip(v,d,b))
        c=[C(x) for x in [0]+t+[b[-1]]];L=sum(math.log(next(v[j] for j in range(m) if b[j]<=u<b[j+1])) for u in t)
        return [c[-1],L-c[-1]]+[y-x for x,y in zip(c,c[1:])]
    if name=="finite-mm1k":
        need(len(a)==3 and a[0]>0 and a[1]>0);l,m=a[:2];K=integer(a[2],1,100);r=l/m;need(.01-1e-14<=r<=100+1e-12);p=[r**(j-K) if r>1 else r**j for j in range(K+1)];s=sum(p);p=[x/s for x in p];L=sum(j*x for j,x in enumerate(p));eff=m*sum(p[1:])
        return p+[p[-1],eff,L,L/eff,1-p[0]]
    if name=="erlang-c-wait":
        need(len(a)==3 and a[0]>0 and a[1]>0);l,m=a[:2];c=integer(a[2],1,100);v=l/m;r=v/c;need(r<1);B=1.
        for j in range(1,c+1): B=v*B/(j+v*B)
        C=B/(1-r+r*B);w=C/(c*m-l)
        return [r,C,w,w+1/m,l*w,l*(w+1/m)]
    if name=="erlang-b-loss":
        need(len(a)==3 and a[0]>0 and a[1]>0);l,m=a[:2];c=integer(a[2],1,100);v=l/m;need(v<=1000);q=[j*math.log(v)-math.lgamma(j+1) for j in range(c+1)];b=max(q);p=[math.exp(x-b) for x in q];s=sum(p);p=[x/s for x in p];B=p[-1];L=sum(j*x for j,x in enumerate(p))
        return [B,m*L,L,L/c,l*B]
    if name=="mg1-service-moments":
        need(len(a)>=2 and a[0]>0);n=integer(a[1],1,100);need(len(a)==2+2*n);x=a[2:2+n];p=a[2+n:];pmf(p);need(min(x)>0);m=sum(a*b for a,b in zip(x,p));var=sum(q*(s-m)**2 for s,q in zip(x,p));r=a[0]*m;need(r<1);w=r*m*(1+var/m**2)/(2*(1-r))
        return [m,var+m*m,r,w,w+m,a[0]*w]
    if name=="lindley-wait-ledger":
        n=integer(a[0],1,200);need(len(a)==1+2*n);t=a[1:1+n];s=a[1+n:];need(min(t)>=0 and min(s)>0 and all(x<=y for x,y in zip(t,t[1:])));w=[0.]
        for i in range(1,n): w.append(max(0,w[-1]+s[i-1]-(t[i]-t[i-1])))
        b=[x+y for x,y in zip(t,w)];c=[x+y for x,y in zip(b,s)]
        return b+c+w+[sum(w)/n,c[-1]-sum(s),sum(s),c[-1]]
    if name=="mm1-wait-quantile":
        need(len(a)==4);l,m,t,q=a;need(0<l<m and t>=0 and 0<q<1);r=l/m;d=m-l;v=0 if q<=1-r else -math.log((1-q)/r)/d
        return [r,r*math.exp(-d*t),v,l/(m*d),-math.log1p(-q)/d]
    if name=="weighted-wasserstein1":
        n,m=integer(a[0],1,100),integer(a[1],1,100);need(len(a)==2+2*(n+m));x=a[2:2+n];p=a[2+n:2+2*n];y=a[2+2*n:2+2*n+m];q=a[2+2*n+m:];pmf(p);pmf(q)
        u=sorted(zip(x,p));v=sorted(zip(y,q));i=j=0;r=u[0][1];s=v[0][1];W=0.
        while i<n and j<m:
         z=min(r,s);W+=z*abs(u[i][0]-v[j][0]);r-=z;s-=z
         if r<=1e-15:
          i+=1;r=u[i][1] if i<n else 0
         if s<=1e-15:
          j+=1;s=v[j][1] if j<m else 0
        A=sum(t*w for t,w in u);B=sum(t*w for t,w in v);K=max(abs(sum(w for t,w in u if t<=z)-sum(w for t,w in v if t<=z)) for z in set(x+y))
        return [W,A,B,abs(A-B),K]
    if name=="weighted-wasserstein2":
        n,m=integer(a[0],1,100),integer(a[1],1,100);need(len(a)==2+2*(n+m));x=a[2:2+n];p=a[2+n:2+2*n];y=a[2+2*n:2+2*n+m];q=a[2+2*n+m:];pmf(p);pmf(q);u=sorted(zip(x,p));v=sorted(zip(y,q));U=list(itertools.accumulate(w for _,w in u));V=list(itertools.accumulate(w for _,w in v));cuts=sorted(set([0.,1.]+[min(1,max(0,t)) for t in U+V]))
        def quant(z,w,r): return next((t for (t,_),c in zip(z,w) if c>=r),z[-1][0])
        d=[(b-c,abs(quant(u,U,(c+b)/2)-quant(v,V,(c+b)/2))) for c,b in zip(cuts,cuts[1:]) if b>c+1e-15];S=sum(w*z*z for w,z in d)
        return [math.sqrt(S),S,sum(w*z for w,z in d),abs(sum(t*w for t,w in u)-sum(t*w for t,w in v)),sum(w for w,z in d)]
    if name=="energy-distance":
        n,m=integer(a[0],1,100),integer(a[1],1,100);need(len(a)==2+2*(n+m));x=a[2:2+n];p=a[2+n:2+2*n];y=a[2+2*n:2+2*n+m];q=a[2+2*n+m:];pmf(p);pmf(q)
        def E(x,p,y,q): return sum(a*b*abs(u-v) for u,a in zip(x,p) for v,b in zip(y,q))
        A=E(x,p,y,q);B=E(x,p,x,p);C=E(y,q,y,q);D=max(0,2*A-B-C)
        if D<1e-14: D=0.
        return [D,math.sqrt(D),A,B,C]
    if name=="cdf-discrepancies":
        n,m=integer(a[0],1,100),integer(a[1],1,100);need(len(a)==2+2*(n+m));x=a[2:2+n];p=a[2+n:2+2*n];y=a[2+2*n:2+2*n+m];q=a[2+2*n+m:];pmf(p);pmf(q);z=sorted(set(x+y));d=[sum(w for u,w in zip(x,p) if u<=t)-sum(w for u,w in zip(y,q) if u<=t) for t in z];h=[(sum(w for u,w in zip(x,p) if u==t)+sum(w for u,w in zip(y,q) if u==t))/2 for t in z];K=max(map(abs,d));i=next(i for i,v in enumerate(d) if abs(v)>=K-1e-12)
        return [abs(d[i]),sum(w*v*v for w,v in zip(h,d)),sum(v*v*(b-a) for v,a,b in zip(d,z,z[1:])),z[i]]
    if name=="quantile-barycenter":
        n=integer(a[0],1,200);w=a[1];need(len(a)==2+2*n and prob(w));x=sorted(a[2:2+n]);y=sorted(a[2+n:]);z=[w*u+(1-w)*v for u,v in zip(x,y)];C=sum(w*(t-u)**2+(1-w)*(t-v)**2 for t,u,v in zip(z,x,y))/n;m=sum(z)/n
        return z+[C,m,sum((v-m)**2 for v in z)/n]
    if name=="wasserstein-robust-mean":
        n=integer(a[0],1,100);L,U,e=a[1:4];need(len(a)==4+2*n and L<=U and e>=0);x=a[4:4+n];p=a[4+n:];pmf(p);need(all(L<=v<=U for v in x));m=sum(v*w for v,w in zip(x,p));l=sum((v-L)*w for v,w in zip(x,p));u=sum((U-v)*w for v,w in zip(x,p));r=min(1,e/l) if l>0 else 0;s=min(1,e/u) if u>0 else 0
        return [m,m-r*l,m+s*u,r*l,s*u]
    if name=="empirical-cf":
        n=integer(a[0],1,100);t=a[1];need(len(a)==2+2*n);x=a[2:2+n];p=a[2+n:];pmf(p);z=sum(w*cmath.exp(1j*t*v) for v,w in zip(x,p));m=sum(w*v for v,w in zip(x,p))
        return [z.real,z.imag,abs(z),m,sum(w*(v-m)**2 for v,w in zip(x,p))]
    if name=="lattice-inverse-cf":
        n=integer(a[0],1,100);K=integer(a[1],2,128);need(len(a)==2+2*n);x=[integer(v,-1000,1000) for v in a[2:2+n]];p=a[2+n:];pmf(p);o=[sum(w for v,w in zip(x,p) if v%K==r) for r in range(K)]
        return o+[sum(o),0]
    if name=="cf-independent-sum":
        n,m,K=integer(a[0],1,100),integer(a[1],1,100),integer(a[2],2,128);need(len(a)==3+2*(n+m));x=[integer(v,-1000,1000) for v in a[3:3+n]];p=a[3+n:3+2*n];y=[integer(v,-1000,1000) for v in a[3+2*n:3+2*n+m]];q=a[3+2*n+m:];pmf(p);pmf(q);o=[0.]*K
        for u,w in zip(x,p):
         for v,z in zip(y,q): o[(u+v)%K]+=w*z
        return o+[sum(o),0]
    if name=="cf-compound-poisson-mod":
        need(len(a)>=3);l=a[0];n=integer(a[1],1,20);K=integer(a[2],2,64);need(0<=l<=10 and len(a)==3+2*n);x=[integer(v,0,100) for v in a[3:3+n]];p=a[3+n:];pmf(p);v=[1.]+[0.]*(K-1);w=math.exp(-l);o=[w*z for z in v]
        for j in range(1,101):
         v=[sum(q*v[(r-s)%K] for s,q in zip(x,p)) for r in range(K)];w*=l/j;o=[u+w*z for u,z in zip(o,v)]
        return o+[sum(o),0,l*sum(v*q for v,q in zip(x,p)),l*sum(v*v*q for v,q in zip(x,p))]
    if name=="cf-cumulant-small-t":
        n=integer(a[0],1,100);h=a[1];need(1e-4<=h<=.2 and len(a)==2+2*n);x=a[2:2+n];p=a[2+n:];pmf(p);need(all(abs(h*v)<=.5 for v in x));m=sum(v*w for v,w in zip(x,p));v=sum(w*(z-m)**2 for z,w in zip(x,p));u=sum(w*math.sin(h*z)/h for z,w in zip(x,p));z=-2*sum(w*q*math.sin(h*(u-v)/2)**2 for u,w in zip(x,p) for v,q in zip(x,p));s=-math.log1p(z)/h**2
        return [u,s,m,v,u-m,s-v]
    if name=="cf-frequency-discrepancy":
        n,m,K=integer(a[0],1,100),integer(a[1],1,100),integer(a[2],1,50);need(len(a)==3+2*(n+m+K));b=3+2*n+2*m;x=a[3:3+n];p=a[3+n:3+2*n];y=a[3+2*n:3+2*n+m];q=a[3+2*n+m:b];t=a[b:b+K];w=a[b+K:];pmf(p);pmf(q);pmf(w)
        def C(x,p,y,q,t): return sum(a*b*math.cos(t*(u-v)) for u,a in zip(x,p) for v,b in zip(y,q))
        v=[max(0,C(x,p,x,p,z)+C(y,q,y,q,z)-2*C(x,p,y,q,z)) for z in t];v=[0 if z<1e-14 else z for z in v];D=sum(z*q for z,q in zip(v,w))
        return [D,math.sqrt(D),math.sqrt(max(v)),sum(u*p for u,p in zip(x,p))-sum(v*q for v,q in zip(y,q))]
    if name=="single-iv-ratio":
        n=integer(a[0],4,200);need(len(a)==1+3*n);x=a[1:1+n];y=a[1+n:1+2*n];z=a[1+2*n:];xx,yy,zz,xz,yz,xy=paircent(x,y,z);need(zz>1e-12 and abs(xz)>1e-12);s=xx-xz*xz/zz;need(s>1e-12);p=xz/zz;b=yz/xz
        return [b,(sum(y)-b*sum(x))/n,p,yz/zz,xz*xz/zz*(n-2)/s,0]
    if name=="anderson-rubin-statistic":
        n=integer(a[0],4,200);t=a[1];need(len(a)==2+3*n);x=a[2:2+n];y=a[2+n:2+2*n];z=a[2+2*n:];w=[v-t*u for u,v in zip(x,y)];xx,ww,zz,xz,wz,xw=paircent(x,w,z);need(zz>1e-12);s=ww-wz*wz/zz;e=xx-xz*xz/zz;need(s>1e-12 and e>1e-12)
        return [wz*wz/zz*(n-2)/s,wz/zz,s/(n-2),xz*xz/zz*(n-2)/e]
    if name=="anderson-rubin-set":
        n=integer(a[0],4,200);c,l,h=a[1:4];need(len(a)==4+3*n and c>0 and l<h);x=a[4:4+n];y=a[4+n:4+2*n];z=a[4+2*n:];xx,yy,zz,xz,yz,xy=paircent(x,y,z);need(zz>1e-12);u=xx-xz*xz/zz;v=yy-yz*yz/zz;w=xy-xz*yz/zz;need(u>1e-12 and v>1e-12 and u*v-w*w>1e-12)
        def f(t):
         r=[b-t*a for a,b in zip(x,y)];R=sum(r)/n;Z=sum(z)/n;s=sum((a-Z)*(b-R) for a,b in zip(z,r));q=sum((b-R-s/zz*(a-Z))**2 for a,b in zip(z,r))
         return (n-2)*s*s/zz-c*q
        C=f(0);A=(f(1)+f(-1))/2-C;B=(f(1)-f(-1))/2;s=max(abs(A),abs(B),abs(C),1e-30);A/=s;B/=s;C/=s
        return quadset(A,B,C,l,h)+[A,B,C]
    if name=="fieller-ratio-set":
        need(len(a)==8);y,x,v,w,c,k,l,h=a;need(v>0 and w>0 and v*w>c*c and k>0 and l<h)
        def f(t): return (y-t*x)**2-k*(v-2*t*c+t*t*w)
        C=f(0);A=(f(1)+f(-1))/2-C;B=(f(1)-f(-1))/2;s=max(abs(A),abs(B),abs(C),1e-30);A/=s;B/=s;C/=s
        return quadset(A,B,C,l,h)+[A,B,C]
    if name=="two-instrument-strength":
        n=integer(a[0],5,200);need(len(a)==1+3*n);x=a[1:1+n];u=a[1+n:1+2*n];v=a[1+2*n:];A,C,S,p,r,D=paircent(u,v,x);need(A>0 and C>0 and A*C-D*D>1e-12 and S>1e-12);k=D/A;Q=C-D*k;c=(r-k*p)/Q;b=p/A-k*c;m=(sum(x)-b*sum(u)-c*sum(v))/n;e=sum((x0-m-b*u0-c*v0)**2 for x0,u0,v0 in zip(x,u,v));need(e>1e-12);hi=(A+C+math.sqrt((A-C)**2+4*D*D))/2;lo=(A*C-D*D)/hi;E=b*p+c*r
        return [b,c,m,E/S,E*(n-3)/(2*e),lo,hi,hi/lo,e/(n-3)]
    if name=="iv-direct-effect-bound":
        need(len(a)==4);y,x,l,u=a;need(abs(x)>1e-8 and l<=u);b=y/x;m=(y-(l+u)/2)/x;w=(u-l)/(2*abs(x))
        return [b,m-w,m+w,2*w,-1/x]
    if name=="gmm-moment-basis":
        need(len(a)==8);g,h,d,e,u,v,w,t=a;need(u>0 and w>0 and u*w>v*v and d*d+e*e>1e-12 and abs(t)<=10);G=u*d*d+2*v*d*e+w*e*e;B=u*d*g+v*(d*h+e*g)+w*e*h;b=B/G;x=g-d*b;y=h-e*b;J=u*x*x+2*v*x*y+w*y*y
        return [b,b,J,J,0,0]
    if name=="credit-migration-power":
        n=integer(a[0],2,8);h=integer(a[1],0,100);i=integer(a[2],0,n-1);P=a[3:];need(len(P)==n*n);transition(P,n);v=[float(j==i) for j in range(n)]
        for _ in range(h): v=[sum(v[k]*P[k*n+j] for k in range(n)) for j in range(n)]
        return v+[v[-1],sum(v)]
    if name=="credit-first-default":
        n=integer(a[0],2,8);h=integer(a[1],1,100);i=integer(a[2],0,n-2);P=a[3:];need(len(P)==n*n);transition(P,n);need(all(P[j*n+n-1]<=.95 for j in range(n-1)));v=[float(j==i) for j in range(n)];f=[];q=[];S=1.;E=0.
        for _ in range(h):
         E+=S;F=sum(v[j]*P[j*n+n-1] for j in range(n-1));w=[sum(v[k]*P[k*n+j] for k in range(n)) for j in range(n)];f.append(F);q.append(F/S);v=w;S=sum(v[:-1])
        return f+q+[S,1-S,E]
    if name=="credit-absorption-time":
        n=integer(a[0],2,6);i=integer(a[1],0,n-2);P=a[2:];need(len(P)==n*n);transition(P,n);m=n-1;need(all(P[j*n+n-1]>=.05-1e-12 for j in range(m)));M=[];V=[]
        for j in range(m):
         v=[float(k==j) for k in range(m)];s=t=0.
         for h in range(2000):
          S=sum(v);s+=S;t+=(2*h+1)*S;v=[sum(v[k]*P[k*n+l] for k in range(m)) for l in range(m)]
         M.append(s);V.append(max(0,t-s*s))
        return M+V+[M[i],V[i]]
    if name=="credit-recovery-cashflow":
        n=integer(a[0],2,8);h=integer(a[1],1,100);i=integer(a[2],0,n-2);d,r=a[3:5];P=a[5:];need(len(P)==n*n and 0<d<=1 and prob(r));transition(P,n);m=n-1;B=[1.]*m;R=[0.]*m;S=[1.]*m
        for _ in range(h):
         B=[d*sum(P[j*n+k]*B[k] for k in range(m)) for j in range(m)]
         R=[d*(P[j*n+m]*r+sum(P[j*n+k]*R[k] for k in range(m))) for j in range(m)]
         S=[sum(P[j*n+k]*S[k] for k in range(m)) for j in range(m)]
        return [B[i]+R[i],B[i],R[i],S[i],1-S[i]]
    if name=="default-odds-stress":
        n=integer(a[0],2,8);s=a[1];P=a[2:];need(len(P)==n*n and 0<=s<=100);transition(P,n);q=[];u=[];v=[]
        for i in range(n-1):
         row=P[i*n:(i+1)*n];p=row[-1];need(p<1);o=s*p/(1-p);r=o/(1+o);q.extend([x/(1-p)*(1-r) for x in row[:-1]]+[r]);u.append(p);v.append(r)
        return q+P[-n:]+u+v
    if name=="credit-generator-uniformization":
        n=integer(a[0],2,6);t=a[1];Q=a[2:];need(len(Q)==n*n and t>=0);need(all(abs(sum(Q[i*n:(i+1)*n]))<1e-10 and all((v<=0 if i==j else v>=0) and (i!=n-1 or v==0) for j,v in enumerate(Q[i*n:(i+1)*n])) for i in range(n)));nu=max(-Q[i*n+i] for i in range(n));need(nu*t<=20+1e-12);scale=max(0,math.ceil(math.log2(max(1,nu*t*4))));A=[x*t/2**scale for x in Q];I=eye(n);o=I[:];term=I[:]
        for k in range(1,60):
         term=[v/k for v in matmul(term,A,n)];o=[x+y for x,y in zip(o,term)]
        for _ in range(scale): o=matmul(o,o,n)
        return o+[max(abs(sum(o[i*n:(i+1)*n])-1) for i in range(n)),max(0,-min(o))]
    if name=="bernoulli-sprt-path":
        need(len(a)>=5);p,q,l,u=a[:4];n=integer(a[4],1,500);need(len(a)==5+n and 0<p<1 and 0<q<1 and p!=q and l<0<u);y=[integer(v,0,1) for v in a[5:]];S=list(itertools.accumulate(y));x=math.log(q/p);v=math.log((1-q)/(1-p));path=[s*x+(i+1-s)*v for i,s in enumerate(S)];j=next((i for i,z in enumerate(path) if z<=l+1e-12 or z>=u-1e-12),None)
        return [0,0,path[-1]]+path if j is None else [j+1,1 if path[j]>=u-1e-12 else -1,path[j]]+path
    if name=="sprt-finite-crossing":
        need(len(a)==6);p,q,r,l,u=a[:5];n=integer(a[5],1,16);need(0<p<1 and 0<q<1 and 0<r<1 and p!=q and l<0<u);x=math.log(q/p);y=math.log((1-q)/(1-p));lo=hi=remain=E=0.;st=[0.]*n
        for bits in itertools.product((0,1),repeat=n):
         k=sum(bits);w=r**k*(1-r)**(n-k);s=0;hit=0
         for i,b in enumerate(bits):
          s+=b;z=s*x+(i+1-s)*y
          if z<=l+1e-12 or z>=u-1e-12:
           hit=i+1;st[i]+=w
           if z>=u-1e-12: hi+=w
           else: lo+=w
           break
         if not hit: remain+=w
         E+=w*(hit if hit else n)
        return [lo,hi,remain,E]+st
    if name=="beta-mixture-eprocess":
        need(len(a)>=4);p,A,B=a[:3];n=integer(a[3],1,500);need(len(a)==4+n and 0<p<1 and .1<=A<=100 and .1<=B<=100);y=[integer(v,0,1) for v in a[4:]];s=list(itertools.accumulate(y));f=lambda x,z:math.lgamma(x)+math.lgamma(z)-math.lgamma(x+z);base=f(A,B)
        o=[f(A+k,B+i+1-k)-base-k*math.log(p)-(i+1-k)*math.log1p(-p) for i,k in enumerate(s)];M=max([0]+o)
        return o+[M,math.exp(-M),(A+s[-1])/(A+B+n)]
    if name=="bounded-betting-mixture":
        need(len(a)>=3);m=a[0];n=integer(a[1],1,200);K=integer(a[2],1,20);need(0<m<1 and len(a)==3+n+2*K);x=a[3:3+n];l=a[3+n:3+n+K];w=a[3+n+K:];pmf(w);need(all(prob(v) for v in x) and all(0<=v<=.99/m for v in l));L=[math.log(v) if v>0 else -math.inf for v in w];o=[]
        for v in x:
         L=[z+math.log1p(b*(v-m)) for z,b in zip(L,l)];M=max(L);o.append(M+math.log(sum(math.exp(z-M) for z in L)))
        M=max([0]+o)
        return o+[M,math.exp(-M)]
    if name=="hoeffding-spending-cs":
        al=a[0];n=integer(a[1],1,500);x=a[2:];need(0<al<1 and len(x)==n and all(prob(v) for v in x));m=[sum(x[:i])/i for i in range(1,n+1)];e=[math.sqrt(math.log(2*i*(i+1)/al)/(2*i)) for i in range(1,n+1)];l=[max(0,u-v) for u,v in zip(m,e)];h=[min(1,u+v) for u,v in zip(m,e)];L=max(l);U=min(h)
        return l+h+[L,U,int(L<=U),al*(1-1/(n+1))]
    if name=="bernoulli-cusum":
        p,q,h=a[:3];n=integer(a[3],1,500);need(0<p<1 and 0<q<1 and p!=q and h>0 and len(a)==4+n);y=[integer(v,0,1) for v in a[4:]];s=[0]+list(itertools.accumulate(math.log(q/p) if v else math.log((1-q)/(1-p)) for v in y));o=[v-min(s[:i+1]) for i,v in enumerate(s[1:],1)];t=next((i+1 for i,v in enumerate(o) if v>=h-1e-12),0)
        return o+[t,o[-1],max(o)]
    if name=="forecast-likelihood-eprocess":
        n=integer(a[0],1,500);need(len(a)==1+3*n);y=[integer(v,0,1) for v in a[1:1+n]];p=a[1+n:1+2*n];q=a[1+2*n:];need(all(0<v<1 for v in p+q));f=lambda p:list(itertools.accumulate(-math.log(v) if b else -math.log1p(-v) for b,v in zip(y,p)));L=f(p);Q=f(q);o=[x-z for x,z in zip(L,Q)];M=max([0]+o)
        return o+[M,math.exp(-M),L[-1],Q[-1]]
    if name=="weighted-discrete-crps":
        n=integer(a[0],1,100);y=a[1];need(len(a)==2+2*n);x=a[2:2+n];p=a[2+n:];pmf(p);A=sum(w*abs(v-y) for v,w in zip(x,p));B=sum(w*q*abs(v-u) for v,w in zip(x,p) for u,q in zip(x,p));S=max(0,A-B/2)
        return [S,A,B,S]
    if name=="multivariate-energy-score":
        n=integer(a[0],1,100);d=integer(a[1],1,10);b=a[2];need(0<b<2 and len(a)==3+d+n+n*d);y=a[3:3+d];w=a[3+d:3+d+n];pmf(w);k=3+d+n;x=[a[k+i*d:k+(i+1)*d] for i in range(n)];A=sum(p*math.dist(v,y)**b for p,v in zip(w,x));B=sum(p*q*math.dist(v,u)**b for p,v in zip(w,x) for q,u in zip(w,x))
        return [A-B/2,A,B]
    if name=="variogram-score":
        n=integer(a[0],1,100);d=integer(a[1],2,10);b=a[2];K=d*(d-1)//2;k=3+d+n;need(0<b<=2 and len(a)==k+n*d+K);y=a[3:3+d];p=a[3+d:k];w=a[k+n*d:];pmf(p);pmf(w);pairs=list(itertools.combinations(range(d),2));x=[a[k+i*d:k+(i+1)*d] for i in range(n)];f=lambda v:[abs(v[i]-v[j])**b for i,j in pairs];z=list(zip(*(f(v) for v in x)));E=[sum(u*v for u,v in zip(p,row)) for row in z];S=[q*(u-v)**2 for q,u,v in zip(w,f(y),E)]
        return [sum(S)]+E+S
    if name=="ranked-probability-score":
        K=integer(a[0],2,100);j=integer(a[1],0,K-1);p=a[2:];need(len(p)==K);pmf(p);v=[(sum(p[:k+1])-int(j<=k))**2 for k in range(K-1)];S=sum(w*abs(k-j) for k,w in enumerate(p))-.5*sum(u*w*abs(i-k) for i,u in enumerate(p) for k,w in enumerate(p));B=sum((w-int(i==j))**2 for i,w in enumerate(p))
        return [S,S/(K-1)]+v+[B]
    if name=="brier-group-decomposition":
        G=integer(a[0],1,100);need(len(a)==1+3*G);p=a[1:1+G];n=[integer(v,1,10000) for v in a[1+G:1+2*G]];s=[integer(v,0,k) for v,k in zip(a[1+2*G:],n)];need(all(prob(v) for v in p));N=sum(n);w=[v/N for v in n];r=[u/v for u,v in zip(s,n)];o=sum(u*v for u,v in zip(w,r));R=sum(v*(x-y)**2 for v,x,y in zip(w,p,r));D=sum(v*(x-o)**2 for v,x in zip(w,r));U=o*(1-o);B=R+sum(v*x*(1-x) for v,x in zip(w,r))
        return [B,R,D,U,R-D+U,o]
    if name=="weighted-interval-score":
        K=integer(a[0],1,50);y,m=a[1:3];need(len(a)==3+3*K);al=a[3:3+K];l=a[3+K:3+2*K];u=a[3+2*K:];need(all(0<v<1 for v in al) and all(x<y for x,y in zip(al,al[1:])) and all(x<=m<=z for x,z in zip(l,u)) and all(x<=y for x,y in zip(l,l[1:])) and all(x>=y for x,y in zip(u,u[1:])));T=[.5]+[x/2 for x in al]+[1-x/2 for x in al];q=[m]+l+u;P=sum(max(t*(y-v),(t-1)*(y-v)) for t,v in zip(T,q))/(K+.5);W=sum(t*(z-x)/2 for t,x,z in zip(al,l,u))/(K+.5);L=sum(max(0,x-y) for x in l)/(K+.5);U=sum(max(0,y-z) for z in u)/(K+.5)
        return [P,P,W,L,U]+[int(x<=y<=z) for x,z in zip(l,u)]
    if name=="randomized-discrete-pit":
        n=integer(a[0],1,100);y,u=a[1:3];need(len(a)==3+2*n and prob(u));x=a[3:3+n];p=a[3+n:];pmf(p);z=sorted(zip(x,p));l=sum(v for w,v in z if w<y);m=sum(v for w,v in z if w==y);h=l+m
        return [l,h,m,l+u*m,h]
    raise ValueError("unknown method")
if __name__=="__main__":
    try:
        o=compute(sys.argv[1],list(map(float,sys.argv[2:])))
        need(all(math.isfinite(x) for x in o))
        print(",".join(format(x,".17g") for x in o))
    except (ValueError,IndexError,OverflowError,ZeroDivisionError) as e:
        print(e,file=sys.stderr)
        sys.exit(1)
