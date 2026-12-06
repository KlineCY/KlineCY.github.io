import csv,json,math,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]/"quant/research"
sys.path.insert(0,str(R))
from estimation_research import compute
D=json.loads((R/"estimation-cases.json").read_text())
def close(a,b):
    assert math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,rel_tol=3e-7,abs_tol=3e-8),(a,b)
def same(a,b):
    assert len(a)==len(b),(len(a),len(b))
    for x,y in zip(a,b):close(x,y)
def le(x,y):
    assert x<=y+3e-8*max(1,abs(x),abs(y)),(x,y)
def inv(name,a,b):
    if name=="merge-centered-covariance":
        close(b[-1],0);close(b[5],b[4]/math.sqrt(b[2]*b[3]));le(abs(b[5]),1)
    elif name=="reliability-weighted-covariance":
        le(1,b[-1]);le(b[-1],a[0]);close(b[5],b[2]/(1-1/b[-1]));close(b[7],b[4]/(1-1/b[-1]))
    elif name=="leave-one-covariance-downdate":
        close(b[-1],max(abs(v-b[0]) for v in b[1:-1]));assert all(abs(v)<=1+1e-8 for v in b[:-1])
    elif name=="householder-weighted-regression":
        close(b[4],0);le(0,b[3]);assert min(b[5:])>0
    elif name=="huber-location-breakpoints":
        close(b[4],0);le(0,b[3]);le(b[-1],a[0])
    elif name=="huber-ridge-irls":
        close(b[3],0);le(0,b[2]);le(b[-1],a[0])
    elif name=="theil-sen-robust-slope":
        le(1,b[4]);le(b[4],a[0]*(a[0]-1)/2);le(0,b[5]);le(0,b[6])
    elif name=="deming-errors-in-variables":
        le(b[3],b[4]);close(b[-1],0)
    elif name=="jackknife-variance-pseudovalues":
        n=int(a[0]);close(b[-3],b[0]);close(b[-1],0);close(b[-2],sum((v-b[-3])**2 for v in b[1+n:1+2*n])/(n*(n-1)))
    elif name=="jackknife-ratio-influence":
        close(b[1],sum(b[5:])/a[0]);close(b[2],b[0]-b[1]);le(0,b[3]);le(0,b[4])
    elif name=="empirical-likelihood-mean":
        n=int(a[0]);close(sum(b[:n]),1);close(sum(w*x for w,x in zip(b[:n],a[2:])),a[1]);close(b[-2],0);close(b[-1],0);le(0,b[-4])
    elif name=="exact-bootstrap-mean-law":
        close(b[0],b[1]);close(b[2],sum((v-b[0])**2 for v in a[1:])/a[0]**2);le(b[3],b[4]);le(min(a[1:]),b[3]);le(b[4],max(a[1:]))
    elif name=="poisson-exposure-profile":
        close(b[0],b[2]/b[1]);le(b[5],b[0]);le(b[0],b[6]);close(b[-2],0);close(b[-1],0)
    elif name=="mixture-weight-em-step":
        n=int(a[0]);close(b[n],sum(b[:n])/n);le(0,b[-3]);le(0,b[-2]);le(0,b[-1]);close(b[-3],b[-2]+b[-1])
    elif name=="mixture-weight-mle-kkt":
        le(0,b[0]);le(b[0],1);le(0,b[3]);le(0,b[-2]);close(b[-1],0)
    elif name=="louis-missing-information":
        close(b[0],b[1]);close(b[2],b[3]-b[4]);close(b[-1],0);le(0,b[2]);le(0,b[4])
    else:raise AssertionError(name)
def main():
    publish=len(sys.argv)==3 and sys.argv[1]=="--publish"
    groups=list(dict.fromkeys(m["g"] for m in D));assert len(D)==len({m["id"] for m in D})
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/"estimation"
        if not publish:subprocess.run([sys.argv[1],"-std=c++17","-O2","-Wall","-Wextra","-Werror",str(R.parent/"cpp/estimation_research.cpp"),"-o",str(exe)],check=True)
        total=coords=0
        for g in groups:
            if publish and g!=sys.argv[2]:continue
            grid=list(csv.DictReader((R/f"estimation-{g}-inputs.csv").open()));pos=0
            for m in D:
                if m["g"]!=g:continue
                name=m["id"];result=R/f"estimation-{name}-results.csv";saved=list(csv.DictReader(result.open())) if result.exists() else []
                if saved:assert len(saved)==len(m["cases"])
                for i,a in enumerate(m["cases"],1):
                    try:
                        row=grid[pos];pos+=1;assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a)
                        v=compute(name,a);inv(name,a,v)
                        if not publish:
                            w=list(map(float,subprocess.check_output([str(exe),name,*map(str,a)],text=True).strip().split(",")));same(w,v);inv(name,a,w)
                        if saved:
                            row=saved[i-1];assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a);same(list(map(float,row["outputs"].split())),v)
                        if publish:print("EST_RESULT|"+json.dumps([name,i,a,v],separators=(",",":"),allow_nan=False),flush=True)
                    except Exception as e:raise AssertionError((name,i,a,str(e))) from e
                    total+=1;coords+=len(v)
                if not publish:
                    for args in ([],["nan"],["inf"],["bad"]):assert subprocess.run([str(exe),name,*args],capture_output=True).returncode!=0
                    print(name,len(m["cases"]),"scenarios",flush=True)
            assert pos==len(grid)
        print(total,"scenarios",coords,"output coordinates")
if __name__=="__main__":main()
