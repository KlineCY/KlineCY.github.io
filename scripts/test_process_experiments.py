import csv,json,math,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]/"quant/research"
sys.path.insert(0,str(R))
from process_experiments import run
D=json.loads((R/"process-experiment-cases.json").read_text())
def same(a,b):
    assert len(a)==len(b),(len(a),len(b))
    for x,y in zip(a,b): assert math.isfinite(x) and math.isfinite(y) and math.isclose(x,y,rel_tol=3e-7,abs_tol=2e-8),(x,y)
def invariant(name,a,v):
    def zero(x): assert abs(x)<2e-7,(name,x)
    def le(x,y): assert x<=y+2e-7*max(1,abs(x),abs(y)),(name,x,y)
    if name=="clock-to-forecast": le(0,v[-1])
    elif name=="likelihood-information-ledger": zero(v[-1]);le(0,v[-2])
    elif name=="cluster-count-dispersion": zero(v[-1])
    elif name=="capacity-one-equivalence": zero(v[-1]);zero(v[-2])
    elif name=="service-variance-benchmark": zero(v[-1])
    elif name=="pooling-wait-loss": le(0,v[4])
    elif name=="metric-order-chain": le(v[0],v[1]);le(v[1],v[2]);le(v[4],v[6]);zero(v[-1])
    elif name=="barycenter-mixture-variance": zero(v[0]-v[1]);zero(v[-1])
    elif name=="robust-mean-attainment": zero(v[-1]);le(v[5],a[3]);le(v[6],a[3])
    elif name=="compound-alias-budget": zero(v[-1]);zero(v[-2]);zero(v[0]-1)
    elif name=="independent-sum-ledger": zero(v[2]);zero(v[3])
    elif name=="translation-invariance": zero(v[-1])
    elif name=="ar-fieller-equivalence": zero(v[0]-v[1]);zero(v[2]);zero(v[3])
    elif name=="iv-exclusion-sensitivity": zero(v[-1]);le(v[2],v[0]);le(v[0],v[3])
    elif name=="iv-ar-zero-moment": zero(v[1]);zero(v[2]);zero(v[-1])
    elif name=="recovery-default-ledger": zero(v[-1]);zero(v[2]-v[3]);zero(v[2]+v[4]-1)
    elif name=="odds-stressed-zero-recovery":
        zero(v[-1])
        if a[3]>=1: le(v[1],v[0])
        else: le(v[0],v[1])
    elif name=="generator-semigroup": zero(v[4]);zero(v[5])
    elif name=="sprt-two-hypothesis-risk": le(v[0],v[6]);le(v[1],v[7])
    elif name=="beta-forecast-likelihood-ledger": zero(v[-1]);zero(v[0]-v[6])
    elif name=="confidence-betting-comparison": le(v[3],a[1]);le(0,v[5]);le(v[5],1)
    elif name=="crps-energy-point-equivalence": zero(v[-1])
    elif name=="ordinal-score-pit-ledger": zero(v[-1]);le(v[3],v[6]);le(v[6],v[4])
    elif name=="dependence-score-discrimination": assert min(v[:6])>=-1e-8
    else: raise AssertionError(name)
def main():
    publish=len(sys.argv)==3 and sys.argv[1]=="--publish"
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/"experiment"
        if not publish:
            subprocess.run([sys.argv[1],"-std=c++17","-O2","-Wall","-Wextra","-Werror","-DPROCESS_LIBRARY",str(R.parent/"cpp/process_research.cpp"),str(R.parent/"cpp/process_experiments.cpp"),"-o",str(exe)],check=True)
        total=coords=0
        for e in D:
            if publish and e["g"]!=sys.argv[2]: continue
            name=e["id"];rows=list(csv.DictReader((R/f"process-experiment-{name}-inputs.csv").open()))
            assert len(rows)==len(e["cases"])
            result=R/f"process-experiment-{name}-results.csv"
            assert result.is_file(),result
            saved=list(csv.DictReader(result.open()))
            assert len(saved)==len(rows)
            for i,a in enumerate(e["cases"],1):
                assert rows[i-1]["method"]==name and int(rows[i-1]["case"])==i
                same(a,list(map(float,rows[i-1]["inputs"].split())))
                try:
                    v=run(name,a);invariant(name,a,v)
                    if not publish:
                        native=list(map(float,subprocess.check_output([str(exe),name,*map(str,a)],text=True).strip().split(",")))
                        same(native,v);invariant(name,a,native)
                    if saved:
                        assert saved[i-1]["method"]==name and int(saved[i-1]["case"])==i
                        same(a,list(map(float,saved[i-1]["inputs"].split())))
                        same(v,list(map(float,saved[i-1]["outputs"].split())))
                except Exception as ex: raise AssertionError((name,i,a,str(ex))) from ex
                if publish: print("EXPERIMENT|"+json.dumps([name,i,a,v],separators=(",",":")),flush=True)
                total+=1;coords+=len(v)
            if not publish: print(name,len(rows),"scenarios",flush=True)
        print(total,"scenarios;",coords,"output coordinates")
if __name__=="__main__": main()
