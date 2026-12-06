import csv,json,math,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]/"quant/research"
sys.path.insert(0,str(R))
from computational_experiments import experiment
E=json.loads((R/"computational-experiment-cases.json").read_text())
def close(a,b):
    assert math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,rel_tol=2e-7,abs_tol=3e-8),(a,b)
def same(a,b):
    assert len(a)==len(b),(len(a),len(b))
    for x,y in zip(a,b):close(x,y)
def le(x,y):
    assert x<=y+3e-8*max(1,abs(x),abs(y)),(x,y)
def inv(name,a,b):
    if name=="precision-minimum-risk":
        n=int(a[0]);close(sum(b[:n]),1);close(b[-4],b[-3]);close(b[-2],0);close(b[-1],0)
    elif name=="continuous-integer-budget":
        n=int(a[0]);close(sum(b[:n]),a[1]);close(sum(b[n:2*n]),a[1]);le(0,b[-2]);close(b[-2],b[-3]-b[-4]);close(b[-1],0)
    elif name=="equal-cost-quadrature":
        close(b[3],abs(b[1]-b[0]));close(b[4],abs(b[2]-b[0]));le(0,b[-1])
    elif name=="equal-sample-design-variance":
        le(0,b[1]);le(b[1],b[2]);le(0,b[3]);close(b[4],b[2]-b[1]);close(b[5],b[3]-b[1])
    elif name=="default-tail-importance-tilt":
        close(b[1],b[0]*(1-b[0]));le(0,b[2]);close(b[3],0);le(0,b[4]);le(b[4],1);close(b[-1],b[1]-b[2])
    elif name=="regime-tail-posterior-attribution":
        n=int(a[0]);le(0,b[2]);le(b[2],1);close(sum(b[3:3+n]),b[-1]);le(a[1],b[-1]);le(b[-1],n)
    elif name=="hazard-rmst-approximation":
        le(0,b[2]);close(b[2],b[1]-b[0]);le(b[3],b[4]);close(b[4],math.exp(-b[-1]))
    elif name=="bridge-midpoint-tower":
        close(b[0],b[1]);close(b[2],0);le(0,b[3])
    elif name=="cardinality-relaxation-gap":
        le(b[0],b[1]);close(b[2],b[1]-b[0]);le(b[3],a[2]);le(b[4],a[1])
    elif name=="expert-likelihood-wealth":
        close(b[2],0);close(b[3],b[4]);le(b[4],math.log(a[0]))
    elif name=="binary-rank-fisher-equivalence":
        close(b[2],b[3]);close(b[-1],0);close(b[0],a[0]**2*b[1])
    elif name=="bond-yield-greek-reconciliation":
        close(b[0],a[5]);close(b[1]-b[2],b[3]);assert math.isclose(b[4],b[5],rel_tol=1e-5,abs_tol=1e-7);assert math.isclose(b[6],b[7],rel_tol=2e-5,abs_tol=1e-6)
    elif name=="normalized-information-update":
        le(b[1],b[0]);close(b[3],b[0]-b[1]);close(b[2],(1+a[-3])*b[1]);close(b[-1],0);le(1,b[4])
    elif name=="binomial-coverage-ledger":
        le(.95,b[0]);le(b[0],1);le(0,b[1]);le(b[1],1);close(b[-1],b[0]-.95)
    elif name=="venue-fee-vs-price-priority":
        n=int(a[0]);le(0,b[2]);close(b[2],b[0]-b[1]);close(sum(b[4:4+n]),b[3]);close(sum(b[4+n:]),b[3])
    elif name=="rts-tridiagonal-precision":
        n=int(a[0]);assert min(b[n:2*n])>0;close(b[-3],0);close(b[-2],0)
    else:raise AssertionError(name)
def main():
    publish=len(sys.argv)==3 and sys.argv[1]=="--publish"
    total=coords=0
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/"experiment"
        if not publish:subprocess.run([sys.argv[1],"-std=c++17","-O2","-Wall","-Wextra","-Werror",str(R.parent/"cpp/computational_experiments.cpp"),"-o",str(exe)],check=True)
        for m in E:
            if publish and m["g"]!=sys.argv[2]:continue
            name=m["id"];grid=list(csv.DictReader((R/f"computational-experiment-{name}-inputs.csv").open()));assert len(grid)==len(m["cases"])
            result=R/f"computational-experiment-{name}-results.csv";saved=list(csv.DictReader(result.open())) if result.exists() else []
            if saved:assert len(saved)==len(grid)
            for i,a in enumerate(m["cases"],1):
                try:
                    row=grid[i-1];assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a)
                    v=experiment(name,a);inv(name,a,v)
                    if not publish:
                        w=list(map(float,subprocess.check_output([str(exe),name,*map(str,a)],text=True).strip().split(",")));same(w,v);inv(name,a,w)
                    if saved:
                        row=saved[i-1];assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a);same(list(map(float,row["outputs"].split())),v)
                    if publish:print("COMP_EXPERIMENT|"+json.dumps([name,i,a,v],separators=(",",":"),allow_nan=False),flush=True)
                except Exception as e:raise AssertionError((name,i,a,str(e))) from e
                total+=1;coords+=len(v)
            print(name,len(grid),"scenarios",flush=True)
    print(total,"scenarios",coords,"output coordinates")
if __name__=="__main__":main()
