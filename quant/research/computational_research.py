import math,itertools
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
    raise ValueError('unknown model')
