"""Independent references for option, index, market and identification models."""
import itertools
import math
import sys
from conditional_probability import need, integer, prob, pmf

def stripatoms(k,c,D):
    n=len(k)
    need(n>=3 and len(c)==n and D>0 and k[0]==0 and abs(c[-1])<=1e-10 and all(x<y for x,y in zip(k,k[1:])) and min(c)>=-1e-10)
    q=[0.]*n
    for j in range(n-1,0,-1):
        q[j]=(c[j-1]/D-sum(q[i]*(k[i]-k[j-1]) for i in range(j+1,n)))/(k[j]-k[j-1])
    q[0]=1-sum(q[1:])
    need(min(q)>=-1e-10)
    return [max(0,x) for x in q]

def markets_compute(name,a):
    need(len(a)>0 and all(math.isfinite(v) and abs(v)<=1e9 for v in a))
    if name=="call-strip-atoms":
        n=integer(a[0],3,40);need(len(a)==2+2*n);D=a[1];k=a[2:2+n];c=a[2+n:];q=stripatoms(k,c,D)
        return q+[sum(x*y for x,y in zip(k,q)),max(abs(D*sum(q[j]*max(k[j]-x,0) for j in range(n))-v) for x,v in zip(k,c))]
    if name=="digital-secant-bounds":
        n=integer(a[0],3,40);i=integer(a[1],1,n-2);need(len(a)==3+2*n);D=a[2];k=a[3:3+n];c=a[3+n:];q=stripatoms(k,c,D);l=sum(q[i+1:]);u=sum(q[i:])
        return [l,u,u-l,q[i]]
    if name=="call-power-moment":
        n=integer(a[0],3,40);r=integer(a[1],2,5);need(len(a)==3+2*n);D=a[2];k=a[3:3+n];c=a[3+n:];need(k[-1]<=1000);q=stripatoms(k,c,D);v=sum(p*x**r for p,x in zip(q,k))
        return [v,v,0]
    if name=="convex-payoff-replication":
        n=integer(a[0],3,40);need(len(a)==2+3*n);D=a[1];k=a[2:2+n];c=a[2+n:2+2*n];g=a[2+2*n:];q=stripatoms(k,c,D);v=D*sum(x*y for x,y in zip(q,g));m=[(g[i+1]-g[i])/(k[i+1]-k[i]) for i in range(n-1)]
        return [v,v,0,m[0]]+[m[i]-m[i-1] for i in range(1,n-1)]
    if name=="put-call-parity-fit":
        n=integer(a[0],2,100);need(len(a)==1+3*n);k=a[1:1+n];c=a[1+n:1+2*n];p=a[1+2*n:];need(min(k)>=0 and all(x<y for x,y in zip(k,k[1:])) and min(c+p)>=0);y=[u-v for u,v in zip(c,p)]
        pairs=[(i,j) for i in range(n) for j in range(i+1,n)];D=-sum((k[i]-k[j])*(y[i]-y[j]) for i,j in pairs)/sum((k[i]-k[j])**2 for i,j in pairs);A=sum(v+D*x for x,v in zip(k,y))/n;need(D>0 and A>0)
        r=[v-A+D*x for x,v in zip(k,y)]
        return [D,A,A/D,math.sqrt(sum(v*v for v in r)/n),max(abs(v) for v in r)]
    if name=="call-quantile-es":
        n=integer(a[0],3,40);al=a[1];D=a[2];need(len(a)==3+2*n and 0<al<1);k=a[3:3+n];c=a[3+n:];q=stripatoms(k,c,D)
        s=0;j=n-1
        for i,p in enumerate(q):
         s+=p
         if s+1e-12>=al: j=i;break
        remain=1-al;v=0
        for i in range(n-1,-1,-1):
         w=min(remain,q[i]);v+=w*k[i];remain-=w
        return [k[j],v/(1-al),sum(q[j+1:]),sum(p*x for p,x in zip(q,k))]
    if name=="float-weights":
        n=integer(a[0],2,100);need(len(a)==1+3*n);p=a[1:1+n];q=a[1+n:1+2*n];f=a[1+2*n:];need(min(p+q)>0 and all(prob(x) for x in f));m=[x*y*z for x,y,z in zip(p,q,f)];scale=max(m);need(scale>0);v=[x/scale for x in m];w=[x/sum(v) for x in v];h=sum(x*x for x in w)
        return [sum(m)]+w+[h,1/h]
    if name=="divisor-continuity":
        n=integer(a[0],1,100);need(len(a)==2+2*n and a[1]>0 and min(a[2:])>=0);x=sum(a[2:2+n]);y=sum(a[2+n:]);need(x>0 and y>0);I=x/a[1];d=y/I
        return [I,d,I,y/x-1]
    if name=="price-total-return":
        n=integer(a[0],1,100);need(len(a)==1+4*n);p,e,d,q=[a[1+j*n:1+(j+1)*n] for j in range(4)];need(min(p)>0 and min(e+d+q)>=0);b=sum(x*y for x,y in zip(p,q));need(b>0);w=[x*y/b for x,y in zip(p,q)];r=sum(z*(y/x-1) for z,x,y in zip(w,p,e));h=sum(z*y/x for z,x,y in zip(w,p,d))
        return [r,r+h,h,b,sum(x*y for x,y in zip(e,q)),sum(x*y for x,y in zip(d,q))]
    if name=="capped-proportional-weights":
        n=integer(a[0],2,100);c=a[1];x=a[2:];need(len(x)==n and c*n>=1-1e-12 and c<=1 and min(x)>0)
        w=[0.]*n;active=set(range(n));remain=1.
        while active:
         z=sum(x[i] for i in active);fixed={i for i in active if remain*x[i]/z>c+1e-12}
         if not fixed:
          for i in active: w[i]=remain*x[i]/z
          break
         for i in fixed: w[i]=c;remain-=c
         active-=fixed
        return w+[sum(w),max(w),sum(abs(v-c)<1e-10 for v in w)]
    if name=="rebalance-drift":
        n=integer(a[0],2,100);need(len(a)==1+3*n);w=a[1:1+n];x=a[1+n:1+2*n];y=a[1+2*n:];pmf(w);need(min(x+y)>=-1);v=[p*(1+r) for p,r in zip(w,x)];s=sum(v);need(s>0);d=[z/s for z in v];H=sum(z*(1+r) for z,r in zip(v,y));R=sum(s*p*(1+r) for p,r in zip(w,y))
        return [H,R,R-H,sum(max(p-z,0) for p,z in zip(w,d))]+d
    if name=="tracking-residual":
        n=integer(a[0],2,100);need(len(a)==3+3*n);b=a[1:1+n];w=a[1+n:1+2*n];r=a[1+2*n:1+3*n];rc,f=a[-2:];pmf(b);need(min(w)>=0 and sum(w)<=1+1e-12 and min(r+[rc])>=-1 and f>=0)
        p=w+[1-sum(w)];q=b+[0];v=r+[rc];B=sum(x*y for x,y in zip(q,v));parts=[(x-y)*z for x,y,z in zip(p,q,v)];delta=sum(parts)-f
        return [B,B+delta,delta,sum(parts[:-1]),parts[-1],-f]
    if name=="roll-spread":
        n=integer(a[0],4,200);need(len(a)==1+n and min(a[1:])>0);p=a[1:];d=[y-x for x,y in zip(p,p[1:])];x=d[:-1];y=d[1:];k=n-2;c=sum(u*v for u,v in zip(x,y))/k-sum(x)*sum(y)/k**2
        return [c,2*math.sqrt(max(0.,-c)),int(c<0),sum(p)/n]
    if name=="amihud-aggregation":
        n=integer(a[0],2,500);need(len(a)==1+2*n);r=a[1:1+n];v=a[1+n:];need(min(r)>=-1 and min(v)>0);z=[abs(x)/y for x,y in zip(r,v)];S=sum(v)
        return [sum(z)/n,sum(x*y/S for x,y in zip(z,v)),S,sum(abs(x) for x in r)/n]
    if name=="time-weighted-spread":
        n=integer(a[0],1,200);need(len(a)==1+3*n);b=a[1:1+n];p=a[1+n:1+2*n];d=a[1+2*n:];need(all(0<x<=y for x,y in zip(b,p)) and min(d)>=0 and sum(d)>0);s=[y-x for x,y in zip(b,p)];T=sum(d);w=[x/T for x in d]
        return [sum(x*y for x,y in zip(s,w)),sum(2*z*x/(u+v) for z,x,u,v in zip(s,w,b,p)),sum(s)/n,T]
    if name=="spread-impact-decomposition":
        n=integer(a[0],1,200);need(len(a)==1+5*n);x,m,f,q,v=[a[1+j*n:1+(j+1)*n] for j in range(5)];need(min(x+m+f+v)>0 and all(z in (-1,1) for z in q));T=sum(v);w=[2*d*z/(u*T) for d,z,u in zip(q,v,m)];r=sum(a*(b-c) for a,b,c in zip(w,x,f));p=sum(a*(b-c) for a,b,c in zip(w,f,m))
        return [r+p,r,p,0]
    if name=="signed-flow-slope":
        n=integer(a[0],3,300);need(len(a)==1+2*n);x=a[1:1+n];y=a[1+n:];pairs=[(i,j) for i in range(n) for j in range(i+1,n)];xx=sum((x[i]-x[j])**2 for i,j in pairs);yy=sum((y[i]-y[j])**2 for i,j in pairs);xy=sum((x[i]-x[j])*(y[i]-y[j]) for i,j in pairs);need(xx>0 and yy>0);b=xy/xx;c=(sum(y)-b*sum(x))/n
        return [c,b,math.sqrt(sum((v-c-b*u)**2 for u,v in zip(x,y))/n),xy*xy/(xx*yy)]
    if name=="depth-elasticity":
        n=integer(a[0],1,100);M,Q=a[1:3];need(len(a)==3+2*n and M>0 and Q>0);p=a[3:3+n];v=a[3+n:];need(min(p)>=M and all(x<y for x,y in zip(p,p[1:])) and min(v)>0);s=[0]+list(itertools.accumulate(v));x=[max(0,min(Q,s[i+1])-s[i]) for i in range(n)];z=sum(x);V=sum(u*w for u,w in zip(p,x))/z
        return [z,V,V/M-1,max(0,Q-s[-1]),max(u for u,w in zip(p,x) if w>0)]
    if name=="bounded-missing-mean":
        N=integer(a[0],1,1000);m=integer(a[1],0,N);L,U=a[2:4];x=a[4:];need(len(x)==m and L<=U and all(L<=v<=U for v in x));l=sum(x+[L]*(N-m))/N;u=sum(x+[U]*(N-m))/N
        return [l,u,(N-m)*(U-L)/N,m/N]
    if name=="randomized-ate-bounds":
        need(len(a)==6);p,m,q,z,L,U=a;need(prob(p) and prob(q) and L<=m<=U and L<=z<=U)
        T=[p*m+(1-p)*v for v in (L,U)];C=[q*z+(1-q)*v for v in (L,U)];d=[x-y for x in T for y in C]
        return [min(d),max(d),*T,*C]
    if name=="lee-fractional-trim":
        n=integer(a[0],1,200);m=integer(a[1],1,200);p,q=a[2:4];need(len(a)==4+n+m and 0<q<=p<=1);x=sorted(a[4:4+n]);y=a[4+n:];r=q/p
        def integ(l,h): return sum(v*max(0,min(h,(i+1)/n)-max(l,i/n)) for i,v in enumerate(x))/r
        L=integ(0,r);U=integ(1-r,1);C=sum(y)/m
        return [L-C,U-C,L,U,C,r]
    if name=="binary-benefit-bounds":
        need(len(a)==2 and all(prob(x) for x in a));p,q=a;tables=[(p-t,q-t,t,1-p-q+t) for t in (max(0,p+q-1),min(p,q))]
        return [min(x[0] for x in tables),max(x[0] for x in tables),min(x[1] for x in tables),max(x[1] for x in tables),p-q,min(x[2] for x in tables),max(x[2] for x in tables)]
    if name=="pattern-mixture-shift":
        need(len(a)==6);p,m,dl,du,L,U=a;need(0<p<=1 and L<=m<=U and dl<=du);l=max(L,m+dl);u=min(U,m+du);need(l<=u);v=[p*m+(1-p)*x for x in (l,u)]
        return v+[l,u,v[0]-m,v[1]-m]
    if name=="minimax-regret-interval":
        need(len(a)==3 and a[0]<=a[1] and a[2]>=0);l,u=a[0]-a[2],a[1]-a[2]
        def regret(p): return max(max(0,t)-p*t for t in (l,u))
        if l>=0 and u>0: p=1
        elif u<=0: p=0
        else:
         lo,hi=0.,1.
         for _ in range(100):
          m=(lo+hi)/2
          if -m*l<(1-m)*u: lo=m
          else: hi=m
         p=(lo+hi)/2
        return [l,u,p,regret(p),regret(0),regret(1)]
    raise ValueError("unknown method")
if __name__=="__main__":
    try:
        o=markets_compute(sys.argv[1],list(map(float,sys.argv[2:])))
        need(all(math.isfinite(v) for v in o))
        print(",".join(format(x,".17g") for x in o))
    except (ValueError,IndexError,OverflowError,ZeroDivisionError) as e:
        print(e,file=sys.stderr)
        sys.exit(1)
