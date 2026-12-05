"""Analytic and independent cross-model experiment references."""
import cmath
import math
from conditional_probability import probability,need,integer,prob,pmf,entropy
from conditional_markets import markets_compute,stripatoms

def experiment(name,a):
    need(len(a)>0 and all(math.isfinite(v) and abs(v)<=1e9 for v in a))
    if name=="unit-exposure-equivalence":
        n=integer(a[0],1,10);need(len(a)==1+n and all(prob(x) for x in a[1:]));p=a[1:];m=sum(p);v=sum(x*(1-x) for x in p)
        return [0,m,m,v,v,1]
    if name=="rare-count-approximation":
        need(len(a)==2);n=integer(a[0],1,12);l=a[1];need(0<=l<=min(n,8));q=l/n
        b=[math.comb(n,k)*q**k*(1-q)**(n-k) for k in range(n+1)];p=[math.exp(-l)*l**k/math.factorial(k) for k in range(n+1)];tail=max(0,1-sum(p));return [(sum(abs(x-y) for x,y in zip(b,p))+tail)/2,l,l,l*(1-q),l,tail]
    if name=="tilted-bernoulli-factor":
        n=integer(a[0],1,12);t=a[1];need(len(a)==2+n and abs(t)<=2 and all(prob(x) for x in a[2:]));z=[1-p+p*math.exp(t) for p in a[2:]];q=[p*math.exp(t)/v for p,v in zip(a[2:],z)];L=sum(math.log(v) for v in z);m=sum(q);v=sum(p*(1-p) for p in q)
        return [0,L,L,m,m,v,v]
    if name=="js-mi-equivalence":
        n=integer(a[0],2,10);need(len(a)==1+2*n);p=a[1:1+n];q=a[1+n:];pmf(p);pmf(q);m=[(x+y)/2 for x,y in zip(p,q)];h=entropy(m);c=(entropy(p)+entropy(q))/2;return [h-c,h-c,h,c,h-c]
    if name=="conditional-information-chain":
        r=integer(a[0],2,6);c=integer(a[1],2,6);z=integer(a[2],2,6);p=a[3:];need(c*z<=10 and len(p)==r*c*z);pmf(p)
        X=[sum(p[k*r*c+i*c+j] for k in range(z) for j in range(c)) for i in range(r)];Z=[sum(p[k*r*c:(k+1)*r*c]) for k in range(z)]
        XZ=[sum(p[k*r*c+i*c+j] for j in range(c)) for k in range(z) for i in range(r)];YZ=[sum(p[k*r*c+i*c+j] for i in range(r)) for k in range(z) for j in range(c)]
        I=entropy(X)+entropy(YZ)-entropy(p);B=entropy(X)+entropy(Z)-entropy(XZ);C=entropy(XZ)+entropy(YZ)-entropy(Z)-entropy(p)
        return [I,B,C,B+C,0]
    if name=="markov-information-flow":
        need(len(a)==3);p,q=a[:2];h=integer(a[2],1,20);need(0<p<=1 and 0<q<=1);x=q/(p+q);y=p/(p+q);H=entropy([x,y]);R=[[1.,0.],[0.,1.]];T=[[1-p,p],[q,1-q]]
        for _ in range(h): R=[[sum(R[i][k]*T[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
        s=x*entropy(T[0])+y*entropy(T[1]);I=H-s;J=H-x*entropy(R[0])-y*entropy(R[1])
        return [s,H,I,I,J]
    if name=="beta-plugin-variance":
        need(len(a)==5);m=integer(a[4],1,12);b=probability("beta-predictive",a);p=b[0]/(b[0]+b[1]);q=[math.comb(m,k)*p**k*(1-p)**(m-k) for k in range(m+1)];v=m*p*(1-p);d=m*(m-1)*p*(1-p)/(b[0]+b[1]+1)
        return [m*p,m*p,v+d,v,d,d,sum(abs(x-y) for x,y in zip(b[4:],q))/2]
    if name=="gamma-plugin-variance":
        need(len(a)==6);K=integer(a[5],1,40);b=probability("gamma-poisson-predictive",a);m=b[2];need(m<=8);q=[math.exp(-m)*m**k/math.factorial(k) for k in range(K+1)];tail=max(0,1-sum(q));d=m*a[4]/b[1]
        return [m,m,m+d,m,d,(sum(abs(x-y) for x,y in zip(b[4:5+K],q))+abs(b[-1]-tail))/2]
    if name=="prequential-model-factor":
        need(len(a)>=4);n=integer(a[2],1,50);m=integer(a[3],1,50);need(len(a)==4+n+m);y=[integer(v,0,1) for v in a[4:]];s=sum(y[:n]);t=sum(y[n:]);b=probability("beta-model-evidence",[a[0],a[1],s,n-s,t,m-t])
        return [b[0],b[0],b[1],b[1],b[2]]
    if name=="fir-parseval-chain":
        n=integer(a[0],2,128);m=integer(a[1],1,n);need(len(a)==2+n+m);x=a[2:2+n];h=a[2+n:];v=[]
        for k in range(n):
         z=cmath.exp(-2j*math.pi*k/n);X=sum(u*z**i for i,u in enumerate(x));H=sum(u*z**i for i,u in enumerate(h));v.append(abs(X*H)**2/n**2)
        return [sum(v),sum(v),0,v[0]]
    if name=="phase-shift-energy":
        need(len(a)==3);n=integer(a[0],4,128);k=integer(a[1],1,(n-1)//2);d=integer(a[2],0,n-1);w=2*math.pi*k*d/n
        return [.25,.25,math.cos(w),math.sin(w),math.cos(w),math.sin(w),.16+.5,.16+.5]
    if name=="coherence-scale-invariance":
        n=integer(a[0],4,128);need(len(a)==6+2*n and a[4]!=0 and a[5]!=0);p=probability("welch-coherence",a[:4]+a[6:]);c=math.hypot(p[2],p[3])
        return [p[4],p[4],p[0],p[0],p[1],p[1],c,c]
    if name=="digital-atom-recovery":
        n=integer(a[0],3,40);i=integer(a[1],1,n-2);need(len(a)==4+2*n);al,D=a[2:4];k=a[4:4+n];c=a[4+n:];q=stripatoms(k,c,D);r=markets_compute("call-quantile-es",[n,al,D]+k+c)
        return [q[i],q[i],sum(q[i+1:]),sum(q[i:]),r[0],r[1],sum(x*y for x,y in zip(q,k))]
    if name=="implied-variance-repricing":
        n=integer(a[0],3,40);need(len(a)==2+2*n);D=a[1];k=a[2:2+n];c=a[2+n:];q=stripatoms(k,c,D);F=sum(x*y for x,y in zip(k,q));m=sum(x*x*y for x,y in zip(k,q));v=sum(y*(x-F)**2 for x,y in zip(k,q))
        return [F,m,m,v,v,0]
    if name=="parity-payoff-chain":
        n=integer(a[0],3,40);need(len(a)==2+3*n);D=a[1];k=a[2:2+n];c=a[2+n:2+2*n];g=a[2+2*n:];q=stripatoms(k,c,D);F=sum(x*y for x,y in zip(k,q));v=D*sum(x*y for x,y in zip(q,g));return [D,D,F,F,v,v,0]
    if name=="float-cap-active-share":
        n=integer(a[0],2,100);need(len(a)==2+4*n);c=a[1];p,q,f,r=[a[2+j*n:2+(j+1)*n] for j in range(4)];v=[x*y*z for x,y,z in zip(p,q,f)];need(min(v)>0);b=[x/sum(v) for x in v];w=markets_compute("capped-proportional-weights",[n,c]+v)[:n];B=sum(x*y for x,y in zip(b,r));R=sum(x*y for x,y in zip(w,r))
        return [sum(x*x for x in b),sum(x*x for x in w),sum(max(x-y,0) for x,y in zip(w,b)),B,R,R-B]
    if name=="index-event-return":
        n=integer(a[0],1,100);need(len(a)==2+4*n and a[1]>0);x,y,r,g=[a[2+j*n:2+(j+1)*n] for j in range(4)];need(min(x+y)>=0 and sum(x)>0 and sum(y)>0 and min(r)>=-1 and min(g)>=0);I=sum(x)/a[1];w=[v/sum(y) for v in y];R=sum(u*v for u,v in zip(w,r));G=sum(u*v for u,v in zip(w,g))
        return [I,I,I*(1+R),R,R+G,G]
    if name=="rebalance-cost-covariance":
        n=integer(a[0],2,100);c=a[1];need(len(a)==2+3*n and 0<=c<=1);w,x,y=[a[2+j*n:2+(j+1)*n] for j in range(3)];pmf(w);need(min(x+y)>=-1);g=sum(p*(1+r) for p,r in zip(w,x));h=sum(p*(1+r) for p,r in zip(w,y));need(g>0);H=sum(p*(1+r)*(1+s) for p,r,s in zip(w,x,y));T=sum(abs(p*(1+r)/g-p) for p,r in zip(w,x))/2;cov=sum(p*(1+r-g)*(1+s-h) for p,r,s in zip(w,x,y))
        return [H,g*h,g*(1-c*T)*h,T,-cov,-cov]
    if name=="book-trade-cost":
        n=integer(a[0],1,100);need(len(a)==4+2*n and a[3]>0);M,Q,F=a[1:4];z=markets_compute("depth-elasticity",[n,M,Q]+a[4:]);v=z[1];r=2*(v-F)/M;p=2*(F-M)/M
        return [z[0],v,z[3],z[2],r+p,r,p]
    if name=="roll-direction-model":
        need(len(a)==3);m,c,n=a;n=integer(n,6,200);need(n%2==0 and m>c>0)
        return [2*c,4*c,-4*c*c,2*c,2]
    if name=="liquidity-unit-scaling":
        n=integer(a[0],2,200);s=a[1];need(len(a)==2+5*n and s>0);p=markets_compute("time-weighted-spread",[n]+a[2:2+3*n]);b=markets_compute("amihud-aggregation",[n]+a[2+3*n:])
        return [p[0],s*p[0],p[1],p[1],b[0],b[0]/s,b[0]/s]
    if name=="ate-regret-chain":
        need(len(a)==7 and a[6]>=0);b=markets_compute("randomized-ate-bounds",a[:6]);l=b[0]-a[6];u=b[1]-a[6];x=max(0,-l);y=max(0,u);p=y/(x+y) if x+y else 0
        return [b[0],b[1],l,u,p,x*y/(x+y) if x+y else 0]
    if name=="missing-sensitivity-nesting":
        N=integer(a[0],1,1000);n=integer(a[1],1,N);need(len(a)==6+n);L,U,dl,du=a[2:6];x=a[6:];need(L<=U and all(L<=v<=U for v in x) and dl<=du);p=n/N;m=sum(x)/n;l=max(L,m+dl);u=min(U,m+du);need(l<=u)
        return [p*m+(1-p)*L,p*m+(1-p)*U,p*m+(1-p)*l,p*m+(1-p)*u,(1-p)*(U-L),(1-p)*(u-l)]
    if name=="lee-affine-equivariance":
        n=integer(a[0],1,200);m=integer(a[1],1,200);need(len(a)==6+n+m and a[4]>0);p=markets_compute("lee-fractional-trim",a[:4]+a[6:]);l=a[4]*p[0];u=a[4]*p[1]
        return [p[0],p[1],l,u,l,u,p[5]]
    raise ValueError("unknown experiment")
