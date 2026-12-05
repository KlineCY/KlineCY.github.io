import csv
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/"quant"/"research"
C=ROOT/"quant"/"cpp"
sys.path.insert(0,str(R))
from process_research import compute

D=json.loads((R/"process-research-cases.json").read_text())
GROUPS=tuple(dict.fromkeys(m["g"] for m in D))

def close(x,y):
    assert math.isfinite(x) and math.isfinite(y) and math.isclose(x,y,rel_tol=3e-8,abs_tol=1e-8),(x,y)

def same(a,b):
    assert len(a)==len(b),(len(a),len(b))
    for x,y in zip(a,b): close(x,y)

def mass(x):
    assert min(x)>=-1e-8 and max(x)<=1+1e-8
    close(sum(x),1)

def invariants(name,a,b):
    if name=="poisson-exposure-scale": close(b[2],b[3]);assert b[0]>=0 and b[4]>=0
    elif name=="hawkes-rescaled-gaps": close(sum(b[3:]),b[0]);assert min(b[3:])>0 and b[2]>=0
    elif name=="hawkes-conditional-forecast": assert min(b)>=0;assert min(b[0],b[3])-1e-8<=b[1]<=max(b[0],b[3])+1e-8
    elif name=="hawkes-amplitude-information": assert b[3]>=0 and b[5]>=0 and b[3]*b[5]-b[4]**2>=-1e-8
    elif name=="borel-cluster-progeny": mass(b[:-2]);close(b[-2],1/(1-a[0]));assert b[-1]>=0
    elif name=="piecewise-event-compensator": close(sum(b[2:]),b[0]);assert min(b[2:])>=0
    elif name=="finite-mm1k":
        K=int(a[2]);mass(b[:K+1]);close(b[K+1],b[K]);close(b[K+2],a[1]*b[-1]);close(b[K+3],b[K+2]*b[K+4])
    elif name=="erlang-c-wait": assert 0<b[0]<1 and 0<=b[1]<=1;close(b[3]-b[2],1/a[1]);close(b[5],a[0]*b[3])
    elif name=="erlang-b-loss": close(b[1]+b[4],a[0]);close(b[2],b[1]/a[1]);assert 0<=b[0]<=1 and 0<=b[3]<=1+1e-8
    elif name=="mg1-service-moments": assert 0<b[2]<1 and b[1]>=b[0]**2-1e-8;close(b[4]-b[3],b[0]);close(b[5],a[0]*b[3])
    elif name=="lindley-wait-ledger":
        n=int(a[0]);close(b[-1],b[-2]+b[-3]);close(b[-4],sum(b[2*n:3*n])/n);assert min(b[2*n:3*n])>=-1e-8
    elif name=="mm1-wait-quantile": assert 0<=b[1]<=b[0]<1 and 0<=b[2]<=b[4]+1e-8;close(b[3],b[0]/(a[1]-a[0]))
    elif name=="weighted-wasserstein1": assert b[0]>=b[3]-1e-8 and 0<=b[4]<=1+1e-8;close(b[3],abs(b[1]-b[2]))
    elif name=="weighted-wasserstein2": close(b[0]**2,b[1]);assert b[0]>=b[2]-1e-8 and b[2]>=b[3]-1e-8;close(b[4],1)
    elif name=="energy-distance": close(b[0],2*b[2]-b[3]-b[4]);close(b[1]**2,b[0]);assert b[0]>=0
    elif name=="cdf-discrepancies": assert 0<=b[0]<=1+1e-8 and min(b[1:3])>=0
    elif name=="quantile-barycenter":
        n=int(a[0]);assert all(x<=y+1e-8 for x,y in zip(b[:n],b[1:n]));assert b[n]>=0 and b[-1]>=0;close(b[-2],sum(b[:n])/n)
    elif name=="wasserstein-robust-mean": assert a[1]-1e-8<=b[1]<=b[0]<=b[2]<=a[2]+1e-8;close(b[0]-b[1],b[3]);close(b[2]-b[0],b[4]);assert max(b[3:])<=a[3]+1e-8
    elif name=="empirical-cf": close(b[2]**2,b[0]**2+b[1]**2);assert b[2]<=1+1e-8 and b[4]>=0
    elif name in ("lattice-inverse-cf","cf-independent-sum"): mass(b[:-2]);close(b[-2],1);close(b[-1],0)
    elif name=="cf-compound-poisson-mod": mass(b[:-4]);close(b[-4],1);close(b[-3],0);assert min(b[-2:])>=0
    elif name=="cf-cumulant-small-t": close(b[0]-b[2],b[4]);close(b[1]-b[3],b[5]);assert b[1]>=-1e-8 and b[3]>=0
    elif name=="cf-frequency-discrepancy": close(b[1]**2,b[0]);assert 0<=b[1]<=b[2]+1e-8 and b[2]<=2+1e-8
    elif name=="single-iv-ratio": close(b[0]*b[2],b[3]);close(b[5],0);assert b[4]>=0
    elif name=="anderson-rubin-statistic": assert b[0]>=0 and b[2]>0 and b[3]>=0
    elif name in ("anderson-rubin-set","fieller-ratio-set"):
        k=int(b[0]);assert 0<=k<=2 and len(b)==4+2*k
        A,B,C=b[-3:];l,h=(a[2:4] if name=="anderson-rubin-set" else a[6:8])
        for i in range(k):
            u,v=b[1+2*i:3+2*i];assert l-1e-8<=u<=v<=h+1e-8;z=(u+v)/2;assert (A*z+B)*z+C<=1e-7
    elif name=="two-instrument-strength": assert -1e-8<=b[3]<1 and b[4]>=-1e-8 and 0<b[5]<=b[6];close(b[7],b[6]/b[5])
    elif name=="iv-direct-effect-bound": close(b[2]-b[1],b[3]);close(b[4],-1/a[1])
    elif name=="gmm-moment-basis": close(b[0],b[1]);close(b[2],b[3]);close(b[4],0);close(b[5],0)
    elif name=="credit-migration-power": n=int(a[0]);mass(b[:n]);close(b[n-1],b[n]);close(b[-1],1)
    elif name=="credit-first-default":
        h=int(a[1]);close(sum(b[:h]),b[-2]);close(b[-3]+b[-2],1);assert min(b[:2*h])>=-1e-8 and 0<=b[-1]<=h+1e-8
    elif name=="credit-absorption-time": assert min(b)>=-1e-8 and b[-2]>=1-1e-8
    elif name=="credit-recovery-cashflow": close(b[0],b[1]+b[2]);close(b[3]+b[4],1);assert 0<=b[0]<=1+1e-8
    elif name=="default-odds-stress":
        n=int(a[0])
        for i in range(n): mass(b[i*n:(i+1)*n])
        for x,y in zip(b[n*n:n*n+n-1],b[n*n+n-1:]): close(y*(1-x),a[1]*x*(1-y))
    elif name=="credit-generator-uniformization":
        n=int(a[0])
        for i in range(n): mass(b[i*n:(i+1)*n])
        close(b[-2],0);close(b[-1],0)
    elif name=="bernoulli-sprt-path":
        n=int(a[4]);t=int(b[0]);assert 0<=t<=n and b[1] in (-1,0,1);close(b[2],b[2+t] if t else b[-1])
    elif name=="sprt-finite-crossing":
        mass(b[:3]);close(sum(b[4:]),b[0]+b[1]);n=int(a[5]);close(b[3],sum((i+1)*v for i,v in enumerate(b[4:]))+n*b[2])
    elif name=="beta-mixture-eprocess": close(b[-3],max([0]+b[:-3]));close(b[-2],math.exp(-b[-3]));assert 0<b[-1]<1
    elif name=="bounded-betting-mixture": close(b[-2],max([0]+b[:-2]));close(b[-1],math.exp(-b[-2]))
    elif name=="hoeffding-spending-cs":
        n=int(a[1]);assert all(0<=l<=u<=1 for l,u in zip(b[:n],b[n:2*n]));close(b[-4],max(b[:n]));close(b[-3],min(b[n:2*n]));assert b[-1]<=a[0]+1e-8
    elif name=="bernoulli-cusum": assert min(b)>=0;close(b[-2],b[-4]);close(b[-1],max(b[:-3]))
    elif name=="forecast-likelihood-eprocess": close(b[-5],b[-2]-b[-1]);close(b[-4],max([0]+b[:-4]));close(b[-3],math.exp(-b[-4]))
    elif name=="weighted-discrete-crps": close(b[0],b[1]-b[2]/2);close(b[0],b[3]);assert b[0]>=-1e-8
    elif name=="multivariate-energy-score": close(b[0],b[1]-b[2]/2);assert min(b)>=-1e-8
    elif name=="variogram-score": K=int(a[1])*(int(a[1])-1)//2;close(b[0],sum(b[1+K:]));assert min(b)>=0
    elif name=="ranked-probability-score": close(b[0],sum(b[2:-1]));close(b[1]*(int(a[0])-1),b[0]);assert min(b)>=-1e-8
    elif name=="brier-group-decomposition": close(b[0],b[1]-b[2]+b[3]);close(b[0],b[4]);assert min(b)>=-1e-8
    elif name=="weighted-interval-score": close(b[0],b[1]);close(b[0],sum(b[2:5])+.5*abs(a[1]-a[2])/(a[0]+.5));assert min(b)>=0
    elif name=="randomized-discrete-pit": assert -1e-8<=b[0]<=b[3]<=b[1]+1e-8 and b[1]<=1+1e-8;close(b[1]-b[0],b[2])
    else: raise AssertionError(name)

def publish(group):
    assert group in GROUPS
    count=coords=0
    for m in D:
        if m["g"]!=group: continue
        for i,a in enumerate(m["cases"],1):
            b=compute(m["id"],a);assert all(math.isfinite(x) for x in b)
            print("RESULT|"+json.dumps([m["id"],i,a,b],separators=(",",":"),allow_nan=False),flush=True)
            count+=1;coords+=len(b)
    print("PUBLISHED",group,count,coords)

def main():
    assert len(D)==51 and len({m["id"] for m in D})==len(D) and len(GROUPS)==8
    compiler=sys.argv[1] if len(sys.argv)>1 else "g++"
    with tempfile.TemporaryDirectory() as temp:
        exe=Path(temp)/"process"
        subprocess.run([compiler,"-std=c++17","-O2","-Wall","-Wextra","-Werror",str(C/"process_research.cpp"),"-o",str(exe)],check=True)
        for group in GROUPS:
            cases=coords=invalid=0
            for m in (x for x in D if x["g"]==group):
                name=m["id"];published=R/f"process-{name}-results.csv"
                if published.exists():
                    with published.open() as f: rows=list(csv.DictReader(f))
                    assert len(rows)==len(m["cases"])
                else: rows=None
                for i,a in enumerate(m["cases"],1):
                    try:
                        native=list(map(float,subprocess.check_output([str(exe),name,*map(str,a)],text=True,stderr=subprocess.STDOUT).strip().split(",")))
                        ref=compute(name,a);same(native,ref);invariants(name,a,native)
                        if rows:
                            row=rows[i-1];assert row["method"]==name and int(row["case"])==i
                            same(list(map(float,row["inputs"].split())),a);same(list(map(float,row["outputs"].split())),native)
                    except Exception as e: raise AssertionError((name,i,a,str(e))) from e
                    cases+=1;coords+=len(native)
                for a in m["bad"]:
                    assert subprocess.run([str(exe),name,*map(str,a)],capture_output=True).returncode!=0,(name,a)
                    try: compute(name,a)
                    except (ValueError,IndexError,OverflowError,ZeroDivisionError): pass
                    else: raise AssertionError(("reference accepted invalid",name,a))
                    invalid+=1
                for args in ([],["nan"],["inf"],["0xgarbage"]):
                    assert subprocess.run([str(exe),name,*args],capture_output=True).returncode!=0,(name,args)
                    invalid+=1
            with (R/f"process-grid-{group}.csv").open() as f: grid=list(csv.DictReader(f))
            expected=[(m["id"],i,a) for m in D if m["g"]==group for i,a in enumerate(m["cases"],1)]
            assert len(grid)==len(expected)
            for row,(name,i,a) in zip(grid,expected):
                assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a)
            print(f"{group}: {cases} scenarios; {coords} coordinates; {invalid} rejected inputs",flush=True)
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--publish": publish(sys.argv[2])
    else: main()
