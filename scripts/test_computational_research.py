import csv,json,math,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]/"quant/research"
sys.path.insert(0,str(R))
from computational_research import compute
D=json.loads((R/"computational-cases.json").read_text())
def close(a,b):
    assert math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,rel_tol=2e-7,abs_tol=2e-8),(a,b)
def same(a,b):
    assert len(a)==len(b),(len(a),len(b))
    for x,y in zip(a,b):close(x,y)
def le(x,y):
    assert x<=y+2e-8*max(1,abs(x),abs(y)),(x,y)
def inv(name,a,b):
    if name=="tridiagonal-ldlt":close(b[-1],0)
    elif name=="tridiagonal-pcg":close(b[-2],0);le(b[-1],0)
    elif name=="jacobi-error-bound":le(0,b[-3]);assert b[-3]<1;le(b[-1],b[-2])
    elif name=="tridiagonal-inverse-diagonal":close(sum(b[:-2]),b[-2]);assert min(b[:-2])>0
    elif name=="weighted-isotonic-pava":close(b[-1],0);close(b[-2],0);le(0,b[-3])
    elif name=="weighted-box-budget":
        n=int(a[0]);close(sum(b[:n]),a[1]);close(b[-1],0)
        for i in range(n):le(a[2+2*n+i],b[i]);le(b[i],a[2+3*n+i])
    elif name=="turnover-l1-projection":close(b[-3],sum(map(abs,b[:-3])));le(b[-3],a[1]);le(0,b[-1])
    elif name=="two-halfspace-dykstra":close(b[-1],0);le(0,b[-2])
    elif name=="simpson-error-ledger":same([b[i]-b[3] for i in range(3)],b[4:])
    elif name=="gauss-legendre-panel":same([b[0]-b[2],b[1]-b[2]],b[3:])
    elif name=="chebyshev-barycentric":close(b[0]-b[1],b[2])
    elif name=="richardson-first-derivative":same([b[i]-b[3] for i in range(3)],b[4:])
    elif name=="srs-exact-total":close(b[0],b[1]);close(b[2],b[3])
    elif name=="stratified-integer-allocation":
        H=int(a[0]);close(sum(b[:H]),a[1]);le(0,b[-1]);le(0,b[-2])
    elif name=="hansen-hurwitz-exact":close(b[1]/a[1],b[2]);close(b[3]-b[2],b[4])
    elif name=="bernoulli-ht-total":le(0,b[2]);le(0,b[3]);close(b[4],sum(a[1+2*int(a[0]):]))
    elif name=="finite-control-variate":le(0,b[3]);le(b[3],b[1]);close(b[1]-b[3],b[4])
    elif name=="finite-antithetic-efficiency":close(b[3],(b[1]+b[2])/2);close(b[4],b[1]/2);close(b[4]-b[3],b[5])
    elif name=="finite-importance-proposal":le(b[3],b[2]);le(0,b[1]);le(1,b[4]);close(b[4]*b[5],1)
    elif name=="stratified-mc-variance":le(b[6],b[4]);close(b[3]-b[4],b[5])
    elif name=="heterogeneous-default-count":
        n=int(a[0]);close(sum(b[:n+1]),1);close(b[-3],sum(a[1:]));close(b[-2],sum(p*(1-p) for p in a[1:]))
    elif name=="default-tail-attribution":
        n=int(a[0]);close(sum(b[1:n+1]),b[-2]);le(a[1],b[-2]);le(b[-2],n)
    elif name=="beta-binomial-default-mixture":
        n=int(a[0]);close(sum(b[:n+1]),1);close(b[-4],b[-3]*(1+(n-1)*b[-2]))
    elif name=="two-regime-default-count":
        n=int(a[0]);close(sum(b[:n+1]),1);close(sum(b[n+1:2*n+2]),1);close(b[-6],sum(b[int(a[1]):n+1]));close(b[-5],sum(b[n+1+int(a[1]):2*n+2]))
    elif name=="kaplan-meier-greenwood":
        k=int(b[0]);s=b[1+3*k:1+4*k];assert all(x>=y-1e-8 for x,y in zip(s,s[1:]));le(0,min(s));le(max(s),1)
    elif name=="nelson-aalen-hazard":
        k=int(b[0]);assert all(u>=v-1e-8 for u,v in zip(b[1+3*k:1+4*k],b[1+4*k:1+5*k]))
    elif name=="restricted-mean-survival":le(0,b[0]);le(b[0],b[1]);le(b[1],a[0]);le(b[2],b[3])
    elif name=="two-sample-logrank":close(b[2],b[0]-b[1]);close(b[4],b[2]**2/b[3])
    elif name=="bridge-crossing-probability":close(b[0]+b[1],1)
    elif name=="bridge-path-payoff":le(b[1],b[0]);close(b[3]+b[4],b[2]);le(0,b[5])
    elif name=="drifted-first-passage":close(b[0]+b[1],1);close(b[3],b[2]-b[0]);le(0,b[3])
    elif name=="down-out-call-reflection":close(b[1]+b[2],b[0]);le(0,b[1]);le(0,b[2])
    elif name=="lot-selection-knapsack":
        n=int(a[0]);close(b[1],sum(x*y for x,y in zip(b[2:],a[2:2+n])));close(b[0],sum(x*y for x,y in zip(b[2:],a[2+n:])));le(b[1],a[1])
    elif name=="separable-integer-lots":close(b[-1],0);close(sum(b[:-2]),a[1]);le(0,b[-2])
    elif name=="cardinality-trade-tracking":
        n=int(a[0]);close(b[0],sum((x-y)**2 for x,y in zip(a[3:3+n],b[3:])));close(b[1],sum(map(abs,b[3:])));close(b[2],sum(x!=0 for x in b[3:]));le(b[1],a[1]);le(b[2],a[2])
    elif name=="capacity-one-assignment":
        n=int(a[0]);assert sorted(b[1:1+n])==list(range(n));close(b[0],sum(a[1+i*n+int(j)] for i,j in enumerate(b[1:1+n])));le(0,b[-1])
    elif name=="hedge-static-regret":close(b[2],b[0]-b[1]);le(b[2],b[3]);close(sum(b[4:]),1)
    elif name=="fixed-share-path-mixture":le(b[1],b[2]);close(b[3],b[2]-b[1]);close(sum(b[5:]),1)
    elif name=="specialist-logloss":
        m=int(a[0]);close(sum(b[1+m:1+2*m]),1);close(b[-1],0)
        for u,v in zip(b[1:1+m],b[1+m:1+2*m]):close(u,math.log(m*v))
    elif name=="expert-account-wealth":le(b[-3],b[-2]);close(b[-1],0)
    elif name=="exact-signed-rank":le(0,b[3]);le(b[3],1);le(0,b[4])
    elif name=="exact-rank-sum":le(0,b[1]);le(b[1],1);le(0,b[2]);le(b[2],1)
    elif name=="kendall-tau-b-ledger":close(sum(b[:5]),a[0]*(a[0]-1)/2);le(abs(b[-1]),1)
    elif name=="spearman-permutation-exact":le(abs(b[0]),1);le(0,b[1]);le(b[1],1)
    elif name=="contract-daycount-fractions":close(b[0],b[1]*360);close(b[0],b[2]*365)
    elif name=="regular-coupon-clean-dirty":close(b[0]-b[1],b[2]);close(b[-1],b[0]*b[3]*1e-4);le(0,b[4])
    elif name=="coupon-bond-yield-inversion":close(b[1],a[5]);close(b[2],0)
    elif name=="coupon-bond-forward-carry":close(b[2]-a[2],b[3]);close(b[4]-b[5],b[2]);close(b[-1],0)
    elif name=="design-information-metrics":close(b[-1],2);le(2,b[-2])
    elif name=="endpoint-d-optimal-design":le(b[0],b[1]);close(b[4],2);close(b[-1],b[1]-b[0])
    elif name=="integer-endpoint-design":close(b[0]+b[1],a[0]);le(b[2],b[3])
    elif name=="rank-one-information-update":close(b[4],b[5]);le(0,b[4]);le(b[0],b[1])
    elif name=="clopper-pearson-interval":le(0,b[1]);le(b[1],b[0]);le(b[0],b[2]);le(b[2],1);close(b[3],b[2]-b[1])
    elif name=="fisher-conditional-test":le(0,b[3]);le(b[3],1);close(b[1]+b[2]-b[0],1)
    elif name=="mcnemar-exact-pairs":close(b[0],sum(a));le(0,b[2]);le(b[2],1)
    elif name=="multiple-testing-adjustments":
        n=int(a[0])
        for i in range(n):le(a[1+i],b[i]);le(a[1+i],b[n+i]);le(b[n+i],b[2*n+i]);le(b[2*n+i],1)
    elif name=="depth-sweep-ledger":
        n=int(a[0]);close(sum(b[:n]),b[n]);close(b[n]+b[n+1],a[1]);le(0,b[-1])
    elif name=="fifo-queue-event-ledger":
        n=int(a[0]);assert len(b)==5*n and min(b)>=0
        for i in range(n):close(b[5*i+1]+b[5*i+3],a[2])
    elif name=="fee-adjusted-venue-routing":
        n=int(a[0]);close(sum(b[:n]),b[n]);close(b[n]+b[n+1],a[1]);close(b[-3],b[-2]+b[-1])
    elif name=="fifo-prorata-allocation":
        n=int(a[0]);close(sum(b[:n]),b[-3]);close(sum(b[n:2*n]),b[-3]);close(b[-3]+b[-2],a[1])
    elif name=="scalar-rts-batch-posterior":
        n=int(a[0]);close(b[n-1],b[3*n-1]);close(b[2*n-1],b[4*n-1])
        for i in range(n):le(0,b[3*n+i]);le(b[3*n+i],b[n+i])
    elif name=="smoothed-transition-moments":
        n=int(a[0]);close(sum(b[n-1:2*n-2]),b[-2]);le(0,b[-1])
    elif name=="binary-hmm-forward-backward":
        n=int(a[0]);close(b[n],b[2*n])
        for t in range(n-1):
            z=b[1+2*n+4*t:1+2*n+4*(t+1)];close(sum(z),1);close(z[2]+z[3],b[1+n+t]);close(z[1]+z[3],b[2+n+t])
    elif name=="hmm-viterbi-posterior":
        n=int(a[0]);le(b[-2],b[-3]);le(b[-3],1);close(b[-1],sum(x!=y for x,y in zip(b[:n],b[n:2*n])))
    else: raise AssertionError(name)
def main():
    publish=len(sys.argv)==3 and sys.argv[1]=="--publish"
    groups=list(dict.fromkeys(m["g"] for m in D));assert len(D)==len({m["id"] for m in D})
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/"comp"
        if not publish:subprocess.run([sys.argv[1],"-std=c++17","-O2","-Wall","-Wextra","-Werror",str(R.parent/"cpp/computational_research.cpp"),"-o",str(exe)],check=True)
        total=coords=0
        for g in groups:
            if publish and g!=sys.argv[2]:continue
            grid=list(csv.DictReader((R/f"computational-{g}-inputs.csv").open()));pos=0
            for m in D:
                if m["g"]!=g:continue
                name=m["id"];result=R/f"computational-{name}-results.csv";saved=list(csv.DictReader(result.open())) if result.exists() else []
                if m['g'] not in ('book','smoothing'):assert saved
                if saved:assert len(saved)==len(m["cases"])
                for i,a in enumerate(m["cases"],1):
                    try:
                        row=grid[pos];pos+=1;assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a)
                        v=compute(name,a);inv(name,a,v)
                        if not publish:
                            w=list(map(float,subprocess.check_output([str(exe),name,*map(str,a)],text=True).strip().split(",")));same(w,v);inv(name,a,w)
                        if saved:
                            row=saved[i-1];assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a);same(list(map(float,row["outputs"].split())),v)
                        if publish:print("COMP_RESULT|"+json.dumps([name,i,a,v],separators=(",",":"),allow_nan=False),flush=True)
                    except Exception as e:raise AssertionError((name,i,a,str(e))) from e
                    total+=1;coords+=len(v)
                if not publish:
                    for args in ([],["nan"],["inf"],["0xgarbage"]):
                        assert subprocess.run([str(exe),name,*args],capture_output=True).returncode!=0
                    print(name,len(m["cases"]),"scenarios",flush=True)
            assert pos==len(grid)
        print(total,"scenarios",coords,"output coordinates")
if __name__=="__main__":main()
