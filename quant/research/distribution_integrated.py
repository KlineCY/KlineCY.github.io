"""Independent cross-method experiment references and CSV reproduction."""
import csv
import math
import sys
from distribution_funding import compute, need, integer, prob, expint

def experiment(name,a):
    need(all(math.isfinite(v) and abs(v)<=1e12 for v in a))
    if name=="clayton-tail-path":
        need(len(a)==3);t,u,p=a
        c=compute("clayton",[u,u,t]);v=compute("clayton-inverse",[u,p,t])
        return [(2-u**t)**(-1/t),c[4],v[0],p,u]
    if name=="rank-transform":
        need(len(a)>=2);n=integer(a[0],2,200);need(len(a)==2+2*n)
        x=a[2:];s=compute("spearman-ties",[n]+x)[0];k=compute("kendall-b",[n]+x)[0];c=compute("empirical-copula",[n,a[1],a[1]]+x)[0]
        return [s,s,k,k,c,c]
    if name=="pot-threshold-invariance":
        need(len(a)==6);u,p,x,b,h,q=a
        z=compute("gpd-threshold-stability",[x,b,h,0]);v=compute("pot-var-es",[u,p,x,b,q])
        need(q>1-p*z[1])
        return [v[0],v[1],v[0],v[1],p*z[1],z[0]]
    if name=="pareto-grid":
        need(len(a)==3 and 0<a[0]<1);x=a[0];n=integer(a[1],3,500);k=integer(a[2],2,n-1)
        v=[((j+.5)/n)**(-x) for j in range(n)]
        t=v[k];h=sum(math.log(z/t) for z in v[:k])/k
        return [h,t,sum(z-t for z in v[:k])/k,x*t/(1-x),k/n]
    if name=="expectile-omega":
        need(len(a)>=2);n=integer(a[0],2,500);need(len(a)==2+n)
        e=compute("expectile",a)[0];u=sum(max(v-e,0) for v in a[2:])/n;l=sum(max(e-v,0) for v in a[2:])/n;need(l>0)
        return [e,u,l,(1-a[1])/a[1],(1-a[1])/a[1],0]
    if name=="layer-telescope":
        need(len(a)>=3);n=integer(a[0],2,500);need(len(a)==3+n and 0<a[1]<a[2] and min(a[3:])>=0)
        l,h=a[1:3];x=a[3:];p=sum(min(v,l) for v in x)/n;q=sum(max(min(v,h)-l,0) for v in x)/n;r=sum(max(v-h,0) for v in x)/n;m=sum(x)/n
        return [p,q,r,m,m,q+r]
    if name=="quadrature-convergence":
        need(len(a)==4);m=compute("midpoint-exp",a);s=compute("simpson-richardson",a)
        return [m[2],m[3],abs(s[0]-s[3]),abs(s[1]-s[3]),abs(s[2]-s[3]),s[3]]
    if name=="coupon-piecewise":
        need(len(a)==4);r,n,h,c=a;n=integer(n,1,100);need(abs(r)<=.5 and 0<h<=1 and 0<=c<=1)
        t=n*h;e=c*expint(-r,0,t);d=math.exp(-r*t)
        return [e,e,d,d,e+d,e+d]
    if name=="cip-mtm-chain":
        need(len(a)==7);s,d,f,t,e,w,k=a;need(s>0 and t>0 and 0<=e<1 and w>=0 and k>0)
        F=compute("cip-basis",[s,s,d,f,t])[0];b=compute("cip-bounds",[s*(1-e),s*(1+e),d-w,d+w,f-w,f+w,t,F,F])
        return [F,b[0],b[1],(F-k)/(1+d*t),F,0]
    if name=="hedge-path":
        need(len(a)>=2);n=integer(a[0],1,100);need(len(a)==2+4*n)
        p=compute("fx-roll",a);last=(1+a[1+n])*a[1+2*n]+a[1+4*n]*(a[1+3*n]-a[1+2*n])-1
        return [p[0],p[0],p[1],p[2],last]
    if name=="arm-loan-path":
        need(len(a)>=9 and a[0]>0);n=integer(a[1],1,600);r=compute("arm-caps",a[2:]);need(len(r)<=n)
        b=a[0];payments=[];interest=[]
        for j,y in enumerate(r):
         q=y/12;left=n-j
         A=b/left if q==0 else b*q/(1-(1+q)**(-left))
         payments.append(A);interest.append(b*q);b=b+interest[-1]-A
        return [max(0,b),a[0]-b,sum(interest),sum(payments),r[0],r[-1],max(payments)]
    if name=="credit-reserve-chain":
        need(len(a)>=5 and a[0]>0);n=integer(a[4],1,100);need(len(a)==5+4*n and 0<=a[1]<=a[2])
        B,r,k,t=a[:4];ds,ps,gs,es=[a[5+j*n:5+(j+1)*n] for j in range(4)]
        D=P=L=rec=un=dist=absorb=0
        for j,(d,p,g,e) in enumerate(zip(ds,ps,gs,es)):
         need(d>=0 and p>=0 and d+p<=20 and 0<t<=10 and prob(g) and e>=0)
         b=B*math.exp(-t*sum(ds[i]+ps[i] for i in range(j)))
         exit=b*(-math.expm1(-(d+p)*t));default=exit*d/(d+p) if d+p else 0
         loss=default*g;D+=default;P+=exit-default;L+=loss;rec+=default-loss
         used=min(e,loss);withdraw=min(r,loss-used);un+=loss-used-withdraw
         extra=e-used;deposit=min(extra,k-r+withdraw);dist+=extra-deposit;r=r-withdraw+deposit;absorb+=used
        return [B*math.exp(-t*sum(ds[i]+ps[i] for i in range(n))),D,P,L,rec,r,un,dist,absorb]
    raise ValueError("unknown experiment")

def run(source,dest):
    with open(source,newline="") as f, open(dest,"w",newline="") as out:
        writer=csv.writer(out)
        writer.writerow(["experiment","case","inputs","outputs"])
        for row in csv.DictReader(f):
            x=list(map(float,row["inputs"].split()))
            y=experiment(row["experiment"],x)
            need(all(math.isfinite(v) for v in y))
            writer.writerow([row["experiment"],row["case"],row["inputs"],
                             " ".join(format(v,".17g") for v in y)])
if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("source CSV and destination CSV required")
    run(sys.argv[1],sys.argv[2])
