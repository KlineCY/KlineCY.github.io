import math
from process_research import compute as P

def run(name,a):
    if name=="clock-to-forecast":
        p=P("hawkes-rescaled-gaps",a[:5]+a[6:]);q=P("hawkes-conditional-forecast",[a[0],a[1],a[2],p[2],a[5]]);no=a[0]*a[5]-p[2]*math.expm1(-a[2]*a[5])/a[2]
        return [p[0],p[1],p[2],q[0],q[2],no,q[2]-no]
    if name=="likelihood-information-ledger":
        p=P("hawkes-amplitude-information",a);q=P("hawkes-rescaled-gaps",a[:3]+[0]+a[3:])
        return [p[0],q[1],*p[1:],p[3]*p[5]-p[4]**2,p[0]-q[1]]
    if name=="cluster-count-dispersion":
        k=int(a[2]);p=P("borel-cluster-progeny",a[1:3]);m,v=p[k+1:];r=a[0]*m;s=a[0]*(v+m*m);q=P("hawkes-conditional-forecast",[a[0],a[1],1,a[0]*a[1]/(1-a[1]),a[3]])
        return [m,v,p[k],r,s,s/r,q[2],q[2]-r*a[3]]
    if name=="capacity-one-equivalence":
        p=P("finite-mm1k",a);q=P("erlang-b-loss",a)
        return [p[2],q[0],p[3],q[1],p[5],p[2]-q[0],p[3]-q[1]]
    if name=="service-variance-benchmark":
        p=P("mg1-service-moments",a);q=P("mm1-wait-quantile",[a[0],1/p[0],1,.5]);c=p[1]/p[0]**2-1;r=p[3]/q[3];v=(1+c)/2
        return [p[0],c,p[3],q[3],r,v,r-v]
    if name=="pooling-wait-loss":
        p=P("erlang-c-wait",a);b=P("erlang-b-loss",a);q=P("mm1-wait-quantile",[a[0]/a[2],a[1],1,.5])
        return [p[0],p[1],p[2],q[3],q[3]-p[2],b[0],b[4]]
    if name=="metric-order-chain":
        p=P("weighted-wasserstein1",a);q=P("weighted-wasserstein2",a);e=P("energy-distance",a);d=P("cdf-discrepancies",a)
        return [p[3],p[0],q[0],d[0],e[0],2*d[2],2*d[0]*p[0],e[0]-2*d[2]]
    if name=="barycenter-mixture-variance":
        n=int(a[0]);w=a[1];x=a[2:2+n];y=a[2+n:];m=(w*sum(x)+(1-w)*sum(y))/n;s=(w*sum(v*v for v in x)+(1-w)*sum(v*v for v in y))/n;p=P("quantile-barycenter",a);q=P("weighted-wasserstein2",[n,n]+x+[1/n]*n+y+[1/n]*n);mv=s-m*m;bv=p[n+2];r=w*(1-w)*q[1]
        return [m,p[n+1],mv,bv,mv-bv,r,mv-bv-r]
    if name=="robust-mean-attainment":
        n=int(a[0]);p=P("wasserstein-robust-mean",a);x=a[4:4+n];w=a[4+n:];o=[];d=[]
        for edge in a[1:3]:
            gap=abs(edge-p[0]);t=min(1,a[3]/gap) if gap else 0;q=P("weighted-wasserstein1",[n,n+1]+x+w+x+[edge]+[(1-t)*v for v in w]+[t]);o.append(q[2]);d.append(q[0])
        return p[:3]+o+d+[max(abs(o[0]-p[1]),abs(o[1]-p[2]))]
    if name=="compound-alias-budget":
        n,k=int(a[1]),int(a[2]);q=P("cf-compound-poisson-mod",a);x=list(map(int,a[3:3+n]));w=a[3+n:];v=[1.]+[0.]*(k-1);p=[0.]*k;r=math.exp(-a[0])
        for j in range(k):
            p=[u+r*z for u,z in zip(p,v)];v=[sum(t*v[i-s] for s,t in zip(x,w) if s<=i) for i in range(k)];r*=a[0]/(j+1)
        m=sum(p);d=sum(q[i]-p[i] for i in range(k))
        return [q[k],m,1-m,d,max(0,max(p[i]-q[i] for i in range(k))),d-(1-m)]
    if name=="independent-sum-ledger":
        n,m,k=map(int,a[:3]);p=P("cf-independent-sum",a);x=[a[3+i]+a[3+2*n+j] for i in range(n) for j in range(m)];w=[a[3+n+i]*a[3+2*n+m+j] for i in range(n) for j in range(m)];q=P("lattice-inverse-cf",[n*m,k]+x+w);d=[p[i]-q[i] for i in range(k)]
        return [p[k],q[k],max(map(abs,d)),sum(v*v for v in d)/k,p[k+1]]
    if name=="translation-invariance":
        b=a[1:];c=b[:];n,m=map(int,b[:2])
        for i in list(range(3,3+n))+list(range(3+2*n,3+2*n+m)): c[i]+=a[0]
        p=P("cf-frequency-discrepancy",b);q=P("cf-frequency-discrepancy",c);u=b[:2]+b[3:3+2*n+2*m];v=c[:2]+c[3:3+2*n+2*m];x=P("weighted-wasserstein1",u);y=P("weighted-wasserstein1",v);r=P("weighted-wasserstein2",u);s=P("weighted-wasserstein2",v)
        return [p[0],q[0],x[0],y[0],r[0],s[0],max(abs(p[0]-q[0]),abs(x[0]-y[0]),abs(r[0]-s[0]))]
    raise ValueError("unknown experiment")
