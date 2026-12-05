"""Independent references for probability, information and time-series calculations."""
import cmath
import itertools
import math
import sys

def need(v):
    if not v:
        raise ValueError("input outside documented domain")
def integer(x,l,r):
    need(l<=x<=r and x==int(x))
    return int(x)
def prob(x):
    return 0<=x<=1
def pmf(p):
    need(len(p)>0 and all(prob(x) for x in p) and abs(sum(p)-1)<1e-10)
def entropy(p):
    return -sum(x*math.log(x) for x in p if x>0)
def lbeta(a,b):
    return math.lgamma(a)+math.lgamma(b)-math.lgamma(a+b)
def probability(name,a):
    need(len(a)>0 and all(math.isfinite(v) and abs(v)<=1e9 for v in a))
    if name=="poisson-binomial":
        n=integer(a[0],1,12);need(len(a)==1+n and all(prob(p) for p in a[1:]))
        p=a[1:];f=[0.]*(n+1)
        for bits in itertools.product((0,1),repeat=n):
         f[sum(bits)]+=math.prod(q if b else 1-q for q,b in zip(p,bits))
        return f+[sum(p),sum(q*(1-q) for q in p)]
    if name=="weighted-bernoulli":
        n=integer(a[0],1,10);need(len(a)==1+2*n)
        p=a[1:1+n];w=[integer(x,1,20) for x in a[1+n:]];need(all(prob(x) for x in p))
        f=[0.]*(sum(w)+1)
        for bits in itertools.product((0,1),repeat=n):
         f[sum(b*z for b,z in zip(bits,w))]+=math.prod(q if b else 1-q for q,b in zip(p,bits))
        return f+[sum(z*q for z,q in zip(w,p)),sum(z*z*q*(1-q) for z,q in zip(w,p))]
    if name=="compound-poisson":
        need(len(a)>=3);l=a[0];K=integer(a[1],1,40);m=integer(a[2],1,8);q=a[3:];need(len(q)==m and 0<=l<=8);pmf(q)
        prev=[1.]+[0.]*K;w=math.exp(-l);f=[w]+[0.]*K
        for n in range(1,K+1):
         prev=[sum(q[j-1]*prev[k-j] for j in range(1,min(m,k)+1)) for k in range(K+1)]
         w*=l/n
         f=[x+w*y for x,y in zip(f,prev)]
        return f+[max(0.,1-sum(f)),l*sum((j+1)*x for j,x in enumerate(q)),l*sum((j+1)**2*x for j,x in enumerate(q))]
    if name=="convolution-cdf":
        n=integer(a[0],1,30);m=integer(a[1],1,30);need(len(a)==2+n+m);x=a[2:2+n];y=a[2+n:];pmf(x);pmf(y)
        c=list(itertools.accumulate(y));F=[sum(p*(0 if k<i else c[min(k-i,m-1)]) for i,p in enumerate(x)) for k in range(n+m-1)]
        return [F[0]]+[v-u for u,v in zip(F,F[1:])]+F
    if name=="conditional-bernoulli":
        n=integer(a[0],2,12);k=integer(a[1],0,n);need(len(a)==2+n);p=a[2:];need(all(prob(x) for x in p));d=0.;v=[0.]*n
        for bits in itertools.product((0,1),repeat=n):
         if sum(bits)!=k: continue
         w=math.prod(q if b else 1-q for q,b in zip(p,bits));d+=w
         for i,b in enumerate(bits): v[i]+=b*w
        need(d>0);v=[x/d for x in v]
        return [d]+v+[sum(v)]
    if name=="exponential-tilt":
        n=integer(a[0],2,40);t=a[1];p=a[2:];need(len(p)==n and abs(t)<=2);pmf(p)
        w=[v*math.exp(t*i) for i,v in enumerate(p)];Z=sum(w);q=[v/Z for v in w];m=sum(i*v for i,v in enumerate(q));v=sum(i*i*x for i,x in enumerate(q))-m*m
        return [math.log(Z),m,v]+q+[0]
    if name=="entropy-kl":
        n=integer(a[0],2,100);need(len(a)==1+2*n);p=a[1:1+n];q=a[1+n:];pmf(p);pmf(q);need(all(x==0 or y>0 for x,y in zip(p,q)))
        h=entropy(p);c=-sum(x*math.log(y) for x,y in zip(p,q) if x)
        return [h,c,c-h,sum(abs(x-y) for x,y in zip(p,q))/2]
    if name=="js-divergence":
        n=integer(a[0],2,100);need(len(a)==1+2*n);p=a[1:1+n];q=a[1+n:];pmf(p);pmf(q)
        m=[(x+y)/2 for x,y in zip(p,q)];h=entropy(m);u=entropy(p);v=entropy(q);j=max(0.,h-(u+v)/2)
        return [j,h,u,v,math.sqrt(j)]
    if name=="mutual-information":
        r=integer(a[0],2,10);c=integer(a[1],2,10);p=a[2:];need(len(p)==r*c);pmf(p)
        x=[sum(p[i*c:(i+1)*c]) for i in range(r)];y=[sum(p[j::c]) for j in range(c)];hx,hy,h=entropy(x),entropy(y),entropy(p)
        return [hx+hy-h,hx,hy,h,h-hx,h-hy]
    if name=="conditional-mi":
        r=integer(a[0],2,6);c=integer(a[1],2,6);z=integer(a[2],2,6);p=a[3:];need(len(p)==r*c*z);pmf(p)
        b=[p[k*r*c:(k+1)*r*c] for k in range(z)];q=[sum(v) for v in b];xz=[sum(v[i*c:(i+1)*c]) for v in b for i in range(r)];yz=[sum(v[j::c]) for v in b for j in range(c)]
        h=entropy(q);x=entropy(xz)-h;y=entropy(yz)-h;j=entropy(p)-h
        return [x+y-j,x,y,j]
    if name=="coarse-kl":
        n=integer(a[0],2,100);g=integer(a[1],1,n);need(len(a)==2+3*n);p=a[2:2+n];q=a[2+n:2+2*n];labels=[integer(v,0,g-1) for v in a[2+2*n:]];pmf(p);pmf(q);need(min(q)>0)
        P=[sum(x for x,k in zip(p,labels) if k==j) for j in range(g)];Q=[sum(x for x,k in zip(q,labels) if k==j) for j in range(g)]
        e=sum(x*math.log(x/y) for x,y in zip(P,Q) if x);loss=sum(x*math.log((x/P[k])/(y/Q[k])) for x,y,k in zip(p,q,labels) if x)
        return [e+loss,e,loss]+P+Q
    if name=="markov-entropy-rate":
        need(len(a)==2 and all(0<x<=1 for x in a));p,q=a;x=q/(p+q);y=p/(p+q)
        H=entropy([x,y]);joint=entropy([x*(1-p),x*p,y*q,y*(1-q)]);h=joint-H
        return [x,y,h,H,H-h]
    if name=="beta-predictive":
        need(len(a)==5 and .1<=a[0]<=100 and .1<=a[1]<=100);A=a[0]+integer(a[2],0,100);B=a[1]+integer(a[3],0,100);m=integer(a[4],1,30)
        p=[math.prod((B+i)/(A+B+i) for i in range(m))]
        for k in range(m): p.append(p[-1]*(m-k)/(k+1)*(A+k)/(B+m-k-1))
        mu=sum(k*x for k,x in enumerate(p));var=sum((k-mu)**2*x for k,x in enumerate(p))
        return [A,B,mu,var]+p
    if name=="gamma-poisson-predictive":
        need(len(a)==6 and .1<=a[0]<=100 and .1<=a[1]<=100 and 0<=a[3]<=100 and 0<a[4]<=20);A=a[0]+integer(a[2],0,100);B=a[1]+a[3];t=a[4];K=integer(a[5],1,50)
        p=[(B/(B+t))**A]
        for k in range(K): p.append(p[-1]*(A+k)/(k+1)*t/(B+t))
        m=t*A/B
        return [A,B,m,m*(1+t/B)]+p+[max(0.,1-sum(p))]
    if name=="normal-predictive":
        need(len(a)==6 and a[1]>0 and a[2]>0);m0,v0,s,n,x,y=a;n=integer(n,1,1000)
        g=v0/(v0+s/n);m=m0+g*(x-m0);v=(s/n)*g;P=s+v
        return [m,v,P,-.5*(math.log(2*math.pi*P)+(y-m)**2/P)]
    if name=="dirichlet-predictive":
        k=integer(a[0],2,8);need(len(a)==1+3*k and all(.1<=v<=100 for v in a[1:1+k]));A=[a[1+j]+integer(a[1+k+j],0,50) for j in range(k)];m=[integer(v,0,50) for v in a[1+2*k:]];s=sum(A);N=sum(m)
        L=math.log(math.factorial(N)/math.prod(math.factorial(v) for v in m));seen=0
        for x,z in zip(A,m):
         for j in range(z): L+=math.log((x+j)/(s+seen));seen+=1
        p=[x/s for x in A]
        return [L]+[N*x for x in p]+[N*x*(1-x)*(s+N)/(s+1) for x in p]
    if name=="beta-model-evidence":
        need(len(a)==6 and .1<=a[0]<=100 and .1<=a[1]<=100);A,B=a[:2];s,f,t,u=[integer(x,0,100) for x in a[2:]]
        def ev(n,m):
         return sum(math.log((A+i)/(A+B+i)) for i in range(n))+sum(math.log((B+i)/(A+B+n+i)) for i in range(m))
        z=ev(s+t,f+u);w=ev(s,f)+ev(t,u)
        return [z,w,w-z]
    if name=="prequential-beta":
        need(len(a)>=3 and .1<=a[0]<=100 and .1<=a[1]<=100);A,B=a[:2];n=integer(a[2],1,100);need(len(a)==3+n);y=[integer(v,0,1) for v in a[3:]];s=sum(y)
        p=[(A+sum(y[:i]))/(A+B+i) for i in range(n)];L=lbeta(A+s,B+n-s)-lbeta(A,B)
        return [L,L,(A+s)/(A+B+n)]+p
    if name=="dft-parseval":
        n=integer(a[0],2,128);need(len(a)==1+n);x=a[1:];c=[sum(x[t]*x[(t+j)%n] for t in range(n))/n for j in range(n)]
        p=[sum(v*math.cos(2*math.pi*k*j/n) for j,v in enumerate(c))/n for k in range(n)]
        return p+[sum(v*v for v in x)/n,sum(p)]
    if name=="cross-phase":
        n=integer(a[0],2,128);k=integer(a[1],0,n-1);need(len(a)==2+2*n);x=a[2:2+n];y=a[2+n:]
        def cross(u,v):
         return sum(u[i]*v[j]*cmath.exp(-2j*math.pi*k*(i-j)/n) for i in range(n) for j in range(n))/n**2
        p=abs(sum(v*cmath.exp(-2j*math.pi*k*i/n) for i,v in enumerate(x)))**2/n**2;q=abs(sum(v*cmath.exp(-2j*math.pi*k*i/n) for i,v in enumerate(y)))**2/n**2;need(p>1e-20 and q>1e-20);c=cross(x,y)
        return [p,q,c.real,c.imag,cmath.phase(c)]
    if name=="welch-coherence":
        n=integer(a[0],4,128);m=integer(a[1],2,n);h=integer(a[2],1,m);k=integer(a[3],0,m-1);need(len(a)==4+2*n);x=a[4:4+n];y=a[4+n:];starts=list(range(0,n-m+1,h))
        def cross(u,v):
         return sum(sum(u[s+i]*v[s+j]*cmath.exp(-2j*math.pi*k*(i-j)/m) for i in range(m) for j in range(m)) for s in starts)/(len(starts)*m*m)
        def energy(u): return sum(abs(sum(u[s+i]*cmath.exp(-2j*math.pi*k*i/m) for i in range(m)))**2 for s in starts)/(len(starts)*m*m)
        p=energy(x);q=energy(y);need(p>1e-20 and q>1e-20);c=cross(x,y)
        return [p,q,c.real,c.imag,abs(c)**2/(p*q),len(starts)]
    if name=="fir-response":
        n=integer(a[0],1,100);w=a[1];need(len(a)==2+n and 0<=w<=math.pi+1e-14);h=a[2:];z=complex(0)
        for v in reversed(h): z=z*cmath.exp(-1j*w)+v
        return [z.real,z.imag,abs(z),abs(z)**2,sum(h)]
    if name=="ar1-spectrum":
        need(len(a)==4 and abs(a[0])<=.95 and a[1]>0 and 0<=a[3]<=math.pi+1e-14);p,v,n,w=a;n=integer(n,32,2048)
        V=v/(1-p*p);q=p**n
        return [v/(2*math.pi*abs(1-p*cmath.exp(-1j*w))**2),V*(1+q)/(1-q),V]
    if name=="one-sided-bands":
        n=integer(a[0],2,128);k=integer(a[1],0,n//2);need(len(a)==2+n);x=a[2:];p=[abs(sum(v*cmath.exp(-2j*math.pi*j*t/n) for t,v in enumerate(x)))**2/n**2 for j in range(n)]
        return [p[0],sum(p[j] for j in range(1,n) if min(j,n-j)<=k),sum(p[j] for j in range(1,n) if min(j,n-j)>k),sum(v*v for v in x)/n]
    raise ValueError("unknown method")
if __name__=="__main__":
    try:
        o=probability(sys.argv[1],list(map(float,sys.argv[2:])))
        need(all(math.isfinite(v) for v in o))
        print(",".join(format(x,".17g") for x in o))
    except (ValueError,IndexError,OverflowError,ZeroDivisionError) as e:
        print(e,file=sys.stderr)
        sys.exit(1)
