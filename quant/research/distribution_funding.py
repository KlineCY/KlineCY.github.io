"""Independent numerical and analytic references for the distribution/funding curriculum."""
import math
import statistics
import sys

def need(x):
    if not x:
        raise ValueError("input outside documented domain")
def integer(x,lo,hi):
    need(lo<=x<=hi and x==int(x))
    return int(x)
def prob(x):
    return 0<=x<=1
def expint(k,a,b):
    return b-a if k==0 else math.exp(k*a)*math.expm1(k*(b-a))/k
def compute(name,a):
    need(len(a)>0 and all(math.isfinite(v) and abs(v)<=1e12 for v in a))
    if name=="spearman-ties":
        n=integer(a[0],2,200); need(len(a)==1+2*n)
        x,y=a[1:1+n],a[1+n:]
        def rank(z): return [1+sum(w<t for w in z)+.5*(sum(w==t for w in z)-1) for t in z]
        r,s=rank(x),rank(y); m=(n+1)/2
        v=sum((x-m)**2 for x in r); w=sum((x-m)**2 for x in s)
        need(v>0 and w>0)
        return [sum((x-m)*(y-m) for x,y in zip(r,s))/math.sqrt(v*w),v,w]
    if name=="kendall-b":
        n=integer(a[0],2,200); need(len(a)==1+2*n)
        p=[((a[1+i]>a[1+j])-(a[1+i]<a[1+j]),(a[1+n+i]>a[1+n+j])-(a[1+n+i]<a[1+n+j])) for i in range(n) for j in range(i+1,n)]
        nx=sum(x*x for x,y in p); ny=sum(y*y for x,y in p); need(nx*ny>0)
        return [sum(x*y for x,y in p)/math.sqrt(nx*ny),sum(x*y==1 for x,y in p),sum(x*y==-1 for x,y in p),sum(x==0 and y!=0 for x,y in p),sum(x!=0 and y==0 for x,y in p),sum(x==0 and y==0 for x,y in p)]
    if name=="empirical-copula":
        n=integer(a[0],2,200); need(len(a)==3+2*n and prob(a[1]) and prob(a[2]))
        def obs(x,t): return {i for i,v in enumerate(x) if (sum(w<v for w in x)+(sum(w==v for w in x)+1)/2)/(n+1)<=t}
        x=obs(a[3:3+n],a[1]);y=obs(a[3+n:],a[2])
        p,q=len(x)/n,len(y)/n
        return [len(x&y)/n,p,q,1-len(set(range(n))-x)/n+q-1 if p+q>1 else 0,min(p,q)]
    if name=="tail-overlap":
        n=integer(a[0],2,200); t=a[1];need(len(a)==2+2*n and 0<t<.5 and all(prob(x) for x in a[2:]))
        x,y=a[2:2+n],a[2+n:]
        lo={i for i,v in enumerate(x) if v<=t};hi={i for i,v in enumerate(x) if v>1-t};need(lo and hi)
        l=len(lo&{i for i,v in enumerate(y) if v<=t});h=len(hi&{i for i,v in enumerate(y) if v>1-t})
        return [l/n,l/len(lo),h/n,h/len(hi)]
    if name=="clayton":
        need(len(a)==3);u,v,t=a;need(.01<=u<=.99 and .01<=v<=.99 and .05<=t<=10)
        C=math.exp(-math.log(u**(-t)+v**(-t)-1)/t)
        return [C,(1+t)*C**(2*t+1)/(u*v)**(t+1),(C/u)**(t+1),1-2/(t+2),math.exp(-math.log(2)/t)]
    if name=="clayton-inverse":
        need(len(a)==3);u,p,t=a;need(.01<=u<=.99 and .01<=p<=.99 and .05<=t<=10)
        def f(v): return (1+u**t*(v**(-t)-1))**(-1-1/t)
        l,h=0.,1.
        for _ in range(100):
         m=(l+h)/2
         if f(m)<p: l=m
         else: h=m
        v=(l+h)/2
        return [v,f(v)]
    if name=="hill":
        n=integer(a[0],2,500);need(len(a)==2+n);k=integer(a[1],1,n-1);x=sorted(a[2:],reverse=True);need(min(x)>0)
        t=x[k];s=math.fsum(math.log(v)-math.log(t) for v in x[:k])/k;need(s>0)
        return [s,1/s,t]
    if name=="mean-excess":
        n=integer(a[0],2,500);need(len(a)==2+n);x=[v-a[1] for v in a[2:] if v>a[1]];need(len(x)>=2)
        m=statistics.mean(x)
        return [len(x),len(x)/n,m,statistics.stdev(x)]
    if name=="gpd-quantile":
        need(len(a)==4);x,b,z,p=a;need(-.5<=x<=.9 and b>0 and z>=0 and 1+x*z/b>0 and 0<p<1)
        def sf(v): return math.exp(-v/b) if x==0 else (1+x*v/b)**(-1/x)
        l=0.;h=-b/x if x<0 else b
        if x>=0:
         while sf(h)>1-p: h*=2
        for _ in range(100):
         m=(l+h)/2
         if sf(m)>1-p: l=m
         else: h=m
        q=(l+h)/2
        return [1-sf(z),sf(z),q,1-sf(q)]
    if name=="pot-var-es":
        need(len(a)==5);u,p,x,b,q=a;need(0<p<=1 and 1-p<q<1 and -.5<=x<=.9 and b>0)
        z=(p/(1-q))**x
        v=u+b*math.log(p/(1-q)) if x==0 else u+b*(z-1)/x
        # ES is the integral of the extrapolated quantile over tail probability.
        es=u+b*(math.log(p/(1-q))+1) if x==0 else u+b/x*(z/(1-x)-1)
        return [v,es,es-v]
    if name=="gpd-moments":
        n=integer(a[0],2,500);need(len(a)==1+n and min(a[1:])>=0)
        m=statistics.mean(a[1:]);v=statistics.pvariance(a[1:]);need(m>0 and v>0)
        x=(v-m*m)/(2*v);b=m*(1-x);need(1+x*max(a[1:])/b>0)
        return [x,b,m,v]
    if name=="gpd-threshold-stability":
        need(len(a)==4);x,b,h,z=a;need(-.5<=x<=.9 and b>0 and h>=0 and z>=0 and 1+x*(h+z)/b>0)
        bh=b+x*h
        def sf(s,v): return math.exp(-v/s) if x==0 else (1+x*v/s)**(-1/x)
        p=sf(b,h);q=sf(bh,z)
        return [bh,p,sf(b,h+z),p*q]
    if name=="partial-moments":
        n=integer(a[0],2,500);need(len(a)==2+n)
        t=a[1];x=a[2:];l=sum((t-v) for v in x if v<t)/n;need(l>0)
        m=statistics.mean(x);u=sum(v-t for v in x if v>t)/n
        return [u,l,sum((t-v)**2 for v in x if v<t)/n,u/l,m]
    if name=="expectile":
        n=integer(a[0],2,500);need(len(a)==2+n and 0<a[1]<1);t=a[1];x=sorted(a[2:])
        for k in range(n+1):
         den=(1-t)*k+t*(n-k)
         e=((1-t)*sum(x[:k])+t*sum(x[k:]))/den
         if (k==0 or e>=x[k-1]-1e-12) and (k==n or e<=x[k]+1e-12): break
        return [e,sum((t if v>=e else 1-t)*(v-e) for v in x)/n,sum((t if v>=e else 1-t)*(v-e)**2 for v in x)/n]
    if name=="spectral-power":
        n=integer(a[0],2,500);need(len(a)==2+n and 1<=a[1]<=20);p=a[1];x=sorted(a[2:])
        return [x[-1]-sum((x[i]-x[i-1])*(i/n)**p for i in range(1,n)),1,(1/n)**p,1-((n-1)/n)**p]
    if name=="stop-loss":
        n=integer(a[0],2,500);need(len(a)==2+n and a[1]>=0 and min(a[2:])>=0)
        d=a[1];x=sorted(a[2:]);levels=[d]+sorted({v for v in x if v>d})
        p=sum((b-a)*sum(v>a for v in x)/n for a,b in zip(levels,levels[1:]));k=sum(v>d for v in x)
        return [p,k/n,p*n/k if k else 0,statistics.mean(x)-p]
    if name=="layer-premium":
        n=integer(a[0],2,500);need(len(a)==3+n and a[1]>=0 and a[2]>0 and min(a[3:])>=0)
        d,w=a[1:3];x=a[3:];z=[d]+sorted({v for v in x if d<v<d+w})+[d+w]
        p=sum((r-l)*sum(v>l for v in x)/n for l,r in zip(z,z[1:]))
        return [p,w-p,sum(v>=d+w for v in x)/n,sum(v>d for v in x)/n]
    if name=="stochastic-dominance":
        n=integer(a[0],2,200);need(len(a)==1+2*n);x=a[1:1+n];y=a[1+n:];d=[sum(v<=t for v in x)-sum(v<=t for v in y) for t in set(x+y)]
        return [max(d)/n,min(d)/n,int(min(d)>=0),int(max(d)<=0)]
    if name=="midpoint-exp":
        need(len(a)==4);k,l,r,n=a;n=integer(n,1,10000);need(abs(k)<=5 and -3<=l<r<=3)
        e=expint(k,l,r)
        def f(m):
         h=(r-l)/m
         return r-l if k==0 else h*math.exp(k*(l+h/2))*math.expm1(k*(r-l))/math.expm1(k*h)
        q=f(n)
        return [q,e,abs(q-e),abs(f(2*n)-e)]
    if name=="simpson-richardson":
        need(len(a)==4);k,l,r,n=a;n=integer(n,2,10000);need(n%2==0 and abs(k)<=5 and -3<=l<r<=3)
        def trap(m):
         h=(r-l)/m
         return h*(.5*(math.exp(k*l)+math.exp(k*r))+math.fsum(math.exp(k*(l+i*h)) for i in range(1,m)))
        def simp(m): return (4*trap(m)-trap(m//2))/3
        q,qq=simp(n),simp(2*n)
        return [q,qq,qq+(qq-q)/15,expint(k,l,r)]
    if name=="legendre3":
        need(len(a)==8 and -3<=a[0]<a[1]<=3 and all(abs(v)<=100 for v in a[2:]))
        l,r=a[:2];e=sum(c*(r**(j+1)-l**(j+1))/(j+1) for j,c in enumerate(a[2:]))
        return [e,e,0]
    if name=="hermite3":
        need(len(a)==3);m,s,k=a;need(abs(m)<=3 and 0<=s<=2 and abs(k)<=2)
        q=math.exp(k*m)*(2+math.cosh(math.sqrt(3)*k*s))/3;e=math.exp(k*m+(k*s)**2/2)
        return [q,e,abs(q-e)]
    if name=="chebyshev":
        need(len(a)==2);n=integer(a[0],1,200);m=integer(a[1],0,20)
        q=math.pi/n*math.fsum(math.cos((j+.5)*math.pi/n)**m for j in range(n))
        e=0 if m%2 else math.pi*math.comb(m,m//2)/2**m
        return [q,e,abs(q-e)]
    if name=="coupon-integral":
        n=integer(a[0],1,100);need(len(a)==3+n and 0<a[1]<=1 and 0<=a[-1]<=1 and all(abs(x)<=.5 for x in a[2:-1]))
        h=a[1];r=a[2:-1];d=[math.exp(-h*sum(r[:i])) for i in range(n+1)]
        s=a[-1]*sum(h*d[i] if v==0 else (d[i]-d[i+1])/v for i,v in enumerate(r))
        return [s+d[-1],s,d[-1],n*h]
    if name=="cross-quotes":
        need(len(a)==6);b1,s1,b2,s2,b3,s3=a;need(0<b1<=s1 and 0<b2<=s2 and 0<b3<=s3)
        return [b1*b2,s1*s2,((1/s1)/s2)*b3,((1/s3)*b2)*b1]
    if name=="cip-basis":
        need(len(a)==5);s,f,rd,rf,t=a;need(s>0 and f>0 and t>0 and 1+rd*t>0 and 1+rf*t>0)
        # A foreign liability of 1 generates s domestic units now.
        cost=f*(1+rf*t);z=(cost-s)/(s*t)
        return [s*(1+rd*t)/(1+rf*t),f-s,z,z-rd]
    if name=="cip-bounds":
        need(len(a)==9);sb,sa,dl,db,fl,fr,t,fb,fa=a
        need(0<sb<=sa and 0<fb<=fa and dl<=db and fl<=fr and t>0 and min(1+dl*t,1+db*t,1+fl*t,1+fr*t)>0)
        l=sb*(1+dl*t)/(1+fr*t);h=sa*(1+db*t)/(1+fl*t)
        return [l,h,(fb-h)*(1+fl*t)/sa,(l-fa)*(1+fr*t)/sb]
    if name=="forward-mtm":
        need(len(a)==5 and min(a)>0);q,k,s,d,f=a;F=s*f/d
        return [q*d*(F-k),F,q*s*f,q*k*d]
    if name=="foreign-hedge":
        need(len(a)==5);s,v,r,f,h=a;need(s>0 and v>0 and f>0 and r>=-1 and 0<=h<=2)
        remaining=1+r-h;hedged=(remaining*v+h*f)/s-1;un=(1+r)*v/s-1
        return [un,hedged-un,hedged,remaining]
    if name=="fx-roll":
        n=integer(a[0],1,100);need(len(a)==2+4*n and a[1]>0)
        w=a[1];rs,ss,fs,hs=[a[2+j*n:2+(j+1)*n] for j in range(4)]
        g=[]
        for r,s,f,h in zip(rs,ss,fs,hs):
         need(r>=-1 and s>0 and f>0 and 0<=h<=1)
         z=(1+r)*s+h*(f-s);need(z>=0);g.append(z)
        return [w*math.prod(g),w*math.prod((1+r)*s for r,s in zip(rs,ss)),w*min([1]+[math.prod(g[:i]) for i in range(1,n+1)])]
    if name=="psa-age":
        need(len(a)==3);t=integer(a[0],1,600);n=integer(a[1],1,600);p=a[2];need(0<=p<=10)
        c=[p*min(.002*j,.06) for j in range(t,t+n)];s=[1-(1-v)**(1/12) for v in c]
        return [c[0],c[-1],s[0],s[-1],math.prod(1-v for v in s)]
    if name=="arm-caps":
        need(7<=len(a)<=106);r0,c1,c2,cl,f,m=a[:6];need(0<=r0<=1 and c1>=0 and c2>=0 and 0<=cl<=1 and 0<=f<=r0 and abs(m)<=1 and all(abs(v)<=1 for v in a[6:]))
        r=r0;out=[]
        for i,x in enumerate(a[6:]):
         c=c1 if i==0 else c2
         r=r+min(c,max(-c,x+m-r));r=min(r0+cl,max(f,r0-cl,r));out.append(r)
        return out
    if name=="arm-recast":
        need(len(a)==4 and a[0]>0 and 0<=a[2]<=1);B=a[0];n=integer(a[1],1,600);k=integer(a[3],0,n);r=a[2]/12
        def ann(m): return m if r==0 else -math.expm1(-m*math.log1p(r))/r
        A=B/ann(n);b=A*ann(n-k)
        return [A,b,B-b,k*A-(B-b)]
    if name=="competing-exits":
        need(len(a)==5);d,p,t,b,g=a;need(d>=0 and p>=0 and d+p<=20 and 0<t<=10 and b>0 and prob(g))
        l=d+p;S=b*math.exp(-l*t);exit=b-S;D=exit*d/l if l else 0;P=exit-D
        return [S,D,P,D*g,D*(1-g)]
    if name=="reserve-waterfall":
        need(len(a)==4 and min(a)>=0 and a[0]<=a[3]);r,e,l,k=a
        x=l-max(l-e,0);un=max(l-e-r,0);y=l-x-un
        end=min(k,max(r-max(l-e,0),0)+max(e-l,0))
        dep=end-(r-y)
        return [x,y,un,dep,end,e-x-dep]
    if name=="servicing-strip":
        need(len(a)==6 and a[0]>0 and a[2]>=0 and a[3]>=0 and prob(a[4]) and -.1<=a[5]<=1)
        B,n,f,c,p,y=a;n=integer(n,1,600);q=(1-p)**(1/12)
        w=math.fsum(B*(n-t+1)/n*q**(t-1)*(1+y/12)**(-t)/12 for t in range(1,n+1))
        return [f*w,c*w,(f-c)*w,B]
    raise ValueError("unknown method")

if __name__=="__main__":
    try:
        out=compute(sys.argv[1],list(map(float,sys.argv[2:])))
        need(all(math.isfinite(v) for v in out))
        print(",".join(format(v,".17g") for v in out))
    except (ValueError,IndexError,OverflowError,ZeroDivisionError) as exc:
        print(exc,file=sys.stderr)
        sys.exit(1)
