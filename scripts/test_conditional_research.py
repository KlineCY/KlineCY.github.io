import csv
import json
import math
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/"quant"/"research"
C=ROOT/"quant"/"cpp"
sys.path.insert(0,str(R))
from conditional_probability import probability
from conditional_markets import markets_compute
from conditional_experiments import experiment

PC=json.loads((R/"conditional-probability-cases.json").read_text())
MC=json.loads((R/"conditional-markets-cases.json").read_text())
EC=json.loads((R/"conditional-experiment-cases.json").read_text())
GROUPS=("lattice","information","bayes","frequency","option","index","liquidity","identification")

def close(x,y):
    assert math.isfinite(x) and math.isfinite(y) and math.isclose(x,y,rel_tol=2e-8,abs_tol=5e-9),(x,y)

def compare(x,y):
    assert len(x)==len(y),(len(x),len(y))
    for u,v in zip(x,y): close(u,v)

def mass(x,total=1):
    assert min(x)>=-1e-9 and max(x)<=1+1e-9
    close(sum(x),total)

def invariants(name,a,b):
    n=int(a[0])
    if name in ("poisson-binomial","weighted-bernoulli"):
        p=b[:-2];mass(p);m=sum(i*x for i,x in enumerate(p));v=sum((i-m)**2*x for i,x in enumerate(p))
        close(m,b[-2]);close(v,b[-1])
    elif name=="compound-poisson":
        mass(b[:-2]);close(b[0],math.exp(-a[0]))
    elif name=="convolution-cdf":
        n=(len(b))//2;mass(b[:n]);s=0
        for p,F in zip(b[:n],b[n:]): s+=p;close(s,F)
    elif name=="conditional-bernoulli":
        assert b[0]>0 and min(b[1:-1])>=0 and max(b[1:-1])<=1+1e-10
        close(b[-1],a[1]);close(sum(b[1:-1]),a[1])
    elif name=="exponential-tilt":
        mass(b[3:-1]);close(b[1],sum(i*q for i,q in enumerate(b[3:-1])));assert b[2]>=-1e-9;close(b[-1],0)
    elif name=="entropy-kl": close(b[1]-b[0],b[2]);assert b[2]>=-1e-9 and 0<=b[3]<=1+1e-9
    elif name=="js-divergence": close(b[0],b[1]-(b[2]+b[3])/2);assert -1e-9<=b[0]<=math.log(2)+1e-9;close(b[4]**2,b[0])
    elif name=="mutual-information": close(b[0],b[1]+b[2]-b[3]);close(b[0],b[2]-b[4]);assert b[0]>=-1e-9
    elif name=="conditional-mi": close(b[0],b[1]+b[2]-b[3]);assert b[0]>=-1e-9
    elif name=="coarse-kl":
        g=int(a[1]);mass(b[3:3+g]);mass(b[3+g:]);close(b[0]-b[1],b[2]);assert b[2]>=-1e-9
    elif name=="markov-entropy-rate": mass(b[:2]);close(b[0]*a[0],b[1]*a[1]);close(b[2]+b[4],b[3]);assert b[4]>=-1e-9
    elif name=="beta-predictive":
        mass(b[4:]);m=sum(i*x for i,x in enumerate(b[4:]));close(m,b[2]);close(sum((i-m)**2*x for i,x in enumerate(b[4:])),b[3])
    elif name=="gamma-poisson-predictive": mass(b[4:]);assert b[3]>=b[2]>0
    elif name=="normal-predictive": close(b[2],a[2]+b[1]);assert 0<b[1]<=a[1]
    elif name=="dirichlet-predictive": close(sum(b[1:1+n]),sum(a[1+2*n:]));assert b[0]<=1e-9 and min(b[1+n:])>=-1e-9
    elif name=="beta-model-evidence": close(b[1]-b[0],b[2]);assert b[0]<=1e-9 and b[1]<=1e-9
    elif name=="prequential-beta": close(b[0],b[1]);assert all(0<x<1 for x in b[2:])
    elif name=="dft-parseval": close(b[-1],b[-2]);close(sum(b[:-2]),b[-1]);assert min(b[:-2])>=0
    elif name=="cross-phase": close(b[2]**2+b[3]**2,b[0]*b[1]);close(math.cos(b[4]),b[2]/math.hypot(b[2],b[3]))
    elif name=="welch-coherence": assert -1e-9<=b[4]<=1+1e-9;close(b[4]*b[0]*b[1],b[2]**2+b[3]**2)
    elif name=="fir-response": close(b[2]**2,b[3]);close(b[4],sum(a[2:]))
    elif name=="ar1-spectrum": close(b[2],a[1]/(1-a[0]**2));assert b[0]>0 and b[1]>0
    elif name=="one-sided-bands": close(sum(b[:3]),b[3]);assert min(b)>=0
    elif name=="call-strip-atoms": mass(b[:n]);close(b[n],a[2+n]/a[1]);close(b[-1],0)
    elif name=="digital-secant-bounds": assert -1e-9<=b[0]<=b[1]+1e-9 and b[1]<=1+1e-9;close(b[1]-b[0],b[2]);close(b[2],b[3])
    elif name=="call-power-moment": close(b[0],b[1]);close(b[2],0)
    elif name=="convex-payoff-replication": close(b[0],b[1]);close(b[2],0)
    elif name=="put-call-parity-fit": close(b[0]*b[2],b[1]);assert b[3]<=b[4]+1e-9
    elif name=="call-quantile-es": assert b[1]>=b[0]-1e-9 and 0<=b[2]<=1-a[1]+1e-9
    elif name=="float-weights": mass(b[1:1+n]);close(b[-1]*b[-2],1);assert 1-1e-9<=b[-1]<=n+1e-9
    elif name=="divisor-continuity": close(b[0],b[2]);assert b[1]>0
    elif name=="price-total-return": close(b[0]+b[2],b[1]);close(b[1],(b[4]+b[5])/b[3]-1)
    elif name=="capped-proportional-weights": mass(b[:n]);close(b[n],1);assert b[n+1]<=a[1]+1e-9
    elif name=="rebalance-drift": mass(b[4:]);close(b[1]-b[0],b[2]);assert 0<=b[3]<=1+1e-9
    elif name=="tracking-residual": close(b[1]-b[0],b[2]);close(sum(b[3:]),b[2])
    elif name=="roll-spread": close(b[1]**2,4*max(0,-b[0]));close(b[2],int(b[0]<0))
    elif name=="amihud-aggregation": close(b[1]*b[2],b[3]*n);assert b[0]>=0
    elif name=="time-weighted-spread": assert min(b)>=0 and b[3]>0
    elif name=="spread-impact-decomposition": close(b[0],b[1]+b[2]);close(b[3],0)
    elif name=="signed-flow-slope": assert -1e-9<=b[3]<=1+1e-9 and b[2]>=0
    elif name=="depth-elasticity": close(b[0]+b[3],a[2]);assert b[1]>=a[1]-1e-9;close(b[1]/a[1]-1,b[2])
    elif name=="bounded-missing-mean": close(b[1]-b[0],b[2]);close(b[2],(1-b[3])*(a[3]-a[2]))
    elif name=="randomized-ate-bounds": close(b[0],b[2]-b[5]);close(b[1],b[3]-b[4]);assert b[0]<=b[1]
    elif name=="lee-fractional-trim": close(b[0],b[2]-b[4]);close(b[1],b[3]-b[4]);assert b[0]<=b[1]+1e-9
    elif name=="binary-benefit-bounds": close(b[0]-b[2],b[4]);close(b[1]-b[3],b[4]);assert all(-1e-9<=x<=1+1e-9 for x in b[:4])
    elif name=="pattern-mixture-shift": close(b[0]-a[1],b[4]);close(b[1]-a[1],b[5]);assert b[0]<=b[1]+1e-9
    elif name=="minimax-regret-interval": assert 0<=b[2]<=1 and b[3]<=min(b[4],b[5])+1e-9;close(b[3],max(b[2]*b[5],(1-b[2])*b[4]))
    else: raise AssertionError(name)

def integrated_invariants(name,a,b):
    if name=="unit-exposure-equivalence": close(b[0],0);close(b[1],b[2]);close(b[3],b[4]);close(b[5],1)
    elif name=="rare-count-approximation": close(b[1],b[2]);assert 0<=b[0]<=1+1e-9 and b[3]<=b[4]+1e-9
    elif name=="tilted-bernoulli-factor":
        close(b[0],0)
        for i in (1,3,5): close(b[i],b[i+1])
    elif name=="js-mi-equivalence": close(b[0],b[1]);close(b[0],b[4])
    elif name=="conditional-information-chain": close(b[0],b[3]);close(b[4],0)
    elif name=="markov-information-flow": close(b[0]+b[2],b[1]);close(b[2],b[3]);assert -1e-9<=b[4]<=b[2]+1e-9
    elif name=="beta-plugin-variance": close(b[0],b[1]);close(b[2]-b[3],b[4]);close(b[4],b[5]);assert b[4]>=-1e-9
    elif name=="gamma-plugin-variance": close(b[0],b[1]);close(b[2]-b[3],b[4]);assert b[4]>=0 and 0<=b[5]<=1+1e-9
    elif name=="prequential-model-factor": close(b[0],b[1]);close(b[2],b[3]);close(b[2]-b[0],b[4])
    elif name=="fir-parseval-chain": close(b[0],b[1]);close(b[2],0)
    elif name=="phase-shift-energy":
        close(b[0],b[1]);close(b[2],b[4]);close(b[3],b[5]);close(b[6],b[7])
    elif name=="coherence-scale-invariance":
        for i in (0,2,4,6): close(b[i],b[i+1])
    elif name=="digital-atom-recovery": close(b[0],b[1]);close(b[3]-b[2],b[1]);assert b[5]>=b[4]-1e-9
    elif name=="implied-variance-repricing": close(b[1],b[2]);close(b[3],b[4]);close(b[5],0)
    elif name=="parity-payoff-chain": close(b[0],b[1]);close(b[2],b[3]);close(b[4],b[5]);close(b[6],0)
    elif name=="float-cap-active-share": assert b[1]<=b[0]+1e-9 and 0<=b[2]<=1+1e-9;close(b[4]-b[3],b[5])
    elif name=="index-event-return": close(b[0],b[1]);close(b[2]/b[0]-1,b[3]);close(b[3]+b[5],b[4])
    elif name=="rebalance-cost-covariance": close(b[1]-b[0],b[4]);close(b[4],b[5]);assert b[2]<=b[1]+1e-9
    elif name=="book-trade-cost": close(b[0]+b[2],a[2]);close(b[3]*2,b[4]);close(b[4],b[5]+b[6])
    elif name=="roll-direction-model": close(b[1],2*b[0]);close(b[4],2)
    elif name=="liquidity-unit-scaling": close(b[1],a[1]*b[0]);close(b[2],b[3]);close(b[5],b[6])
    elif name=="ate-regret-chain": assert b[0]<=b[1] and 0<=b[4]<=1 and b[5]>=0;close(b[2],b[0]-a[-1]);close(b[3],b[1]-a[-1])
    elif name=="missing-sensitivity-nesting": assert b[0]-1e-9<=b[2]<=b[3]+1e-9 and b[3]<=b[1]+1e-9 and b[5]<=b[4]+1e-9
    elif name=="lee-affine-equivariance": close(b[2],b[4]);close(b[3],b[5]);assert b[0]<=b[1]+1e-9
    else: raise AssertionError(name)

def records():
    return [(m,probability,"method") for m in PC]+[(m,markets_compute,"method") for m in MC]+[(m,experiment,"experiment") for m in EC]

def publish(group):
    assert group in GROUPS
    count=0
    for m,ref,kind in records():
        if m["g"]!=group: continue
        for i,a in enumerate(m["cases"],1):
            b=ref(m["id"],a)
            assert all(math.isfinite(x) for x in b)
            print("RESULT|"+json.dumps([kind,m["id"],i,a,b],separators=(",",":"),allow_nan=False),flush=True)
            count+=1
    print("PUBLISHED",group,count)

def compile_one(exe,compiler,source,flags=()):
    subprocess.run([compiler,"-std=c++17","-O2","-Wall","-Wextra","-Werror",*flags,*map(str,source),"-o",str(exe)],check=True)

def run_native(exe,name,a):
    try:
        result=subprocess.check_output([str(exe),name,*map(str,a)],text=True,stderr=subprocess.STDOUT)
    except subprocess.CalledProcessError as exc:
        raise AssertionError((name,a,exc.output)) from exc
    return list(map(float,result.strip().split(",")))

def assert_published(m,kind,idx,a,native):
    p=R/(("conditional-" if kind=="method" else "conditional-experiment-")+m["id"]+"-results.csv")
    if not p.exists(): return
    with p.open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==len(m["cases"])
    row=rows[idx-1]
    assert row["method"]==m["id"] and int(row["case"])==idx
    compare(list(map(float,row["inputs"].split())),a)
    compare(list(map(float,row["outputs"].split())),native)

def main():
    assert len(PC)==len(MC)==len(EC)==24
    assert len({m["id"] for m in PC+MC+EC})==72
    assert set(Counter(m["g"] for m in PC+MC).values())=={6}
    assert set(Counter(m["g"] for m in EC).values())=={3}
    compiler=sys.argv[1] if len(sys.argv)>1 else "g++"
    with tempfile.TemporaryDirectory() as t:
        p,m,e=(Path(t)/x for x in ("probability","markets","experiments"))
        compile_one(p,compiler,[C/"conditional_probability.cpp"])
        compile_one(m,compiler,[C/"conditional_markets.cpp"])
        compile_one(e,compiler,[C/"conditional_probability.cpp",C/"conditional_markets.cpp",C/"conditional_experiments.cpp"],
                    ("-DCONDITIONAL_PROBABILITY_LIBRARY","-DCONDITIONAL_MARKETS_LIBRARY"))
        for catalog,ref,kind,exe,inv in ((PC,probability,"method",p,invariants),(MC,markets_compute,"method",m,invariants),(EC,experiment,"experiment",e,integrated_invariants)):
            cases=coords=invalid=0
            for method in catalog:
                name=method["id"]
                for i,a in enumerate(method["cases"],1):
                    try:
                        native=run_native(exe,name,a);b=ref(name,a);compare(native,b);inv(name,a,native);assert_published(method,kind,i,a,native)
                    except Exception as exc:
                        raise AssertionError((name,i,a,str(exc))) from exc
                    cases+=1;coords+=len(b)
                for a in method.get("bad",[]):
                    assert subprocess.run([str(exe),name,*map(str,a)],capture_output=True).returncode!=0,(name,a)
                    try: ref(name,a)
                    except (ValueError,IndexError,ZeroDivisionError,OverflowError): pass
                    else: raise AssertionError(("invalid accepted",name,a))
                    invalid+=1
                for args in ([],["nan"],["inf"],["0xgarbage"]):
                    assert subprocess.run([str(exe),name,*args],capture_output=True).returncode!=0,(name,args)
                    invalid+=1
            print(f"{exe.name}: {len(catalog)} methods; {cases} scenarios; {coords} numerical coordinates; {invalid} rejected inputs")
        for group in GROUPS:
            path=R/f"conditional-grid-{group}.csv"
            with path.open() as f: rows=list(csv.DictReader(f))
            expected=[(x["id"],i,a) for x in PC+MC if x["g"]==group for i,a in enumerate(x["cases"],1)]
            assert len(rows)==len(expected)
            for row,(name,i,a) in zip(rows,expected):
                assert row["method"]==name and int(row["case"])==i
                compare(list(map(float,row["inputs"].split())),a)
        for x in EC:
            with (R/f'conditional-experiment-{x["id"]}.csv').open() as f: rows=list(csv.DictReader(f))
            assert len(rows)==len(x["cases"])
            for i,(row,a) in enumerate(zip(rows,x["cases"]),1):
                assert row["method"]==x["id"] and int(row["case"])==i
                compare(list(map(float,row["inputs"].split())),a)
        print("8 domain grids and 24 integrated input grids verified")
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--publish": publish(sys.argv[2])
    else: main()
