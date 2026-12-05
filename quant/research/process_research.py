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
    raise ValueError("unknown method")
if __name__=="__main__":
    try:
        o=compute(sys.argv[1],list(map(float,sys.argv[2:])))
        need(all(math.isfinite(x) for x in o))
        print(",".join(format(x,".17g") for x in o))
    except (ValueError,IndexError,OverflowError,ZeroDivisionError) as e:
        print(e,file=sys.stderr)
        sys.exit(1)
