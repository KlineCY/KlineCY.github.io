import csv,json,math,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]/"quant/research"
sys.path.insert(0,str(R))
from estimation_experiments import experiment
E=json.loads((R/"estimation-experiment-cases.json").read_text())
def close(a,b):
    assert math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,rel_tol=2e-7,abs_tol=3e-8),(a,b)
def same(a,b):
    assert len(a)==len(b),(len(a),len(b))
    for x,y in zip(a,b):close(x,y)
def le(x,y):
    assert x<=y+3e-8*max(1,abs(x),abs(y)),(x,y)
def inv(name,a,b):
    if name=="merge-weighted-uniform":
        close(b[4],b[5]);close(b[6],0);close(b[7],a[0])
    elif name=="qr-affine-invariance":
        same(b[:3],b[3:6]);close(b[6],b[7]);close(b[8],0)
    elif name=="huber-response-contamination":
        close(b[8],math.hypot(b[2]-b[0],b[3]-b[1]));close(b[9],math.hypot(b[6]-b[4],b[7]-b[5]));close(b[10],b[3]-b[1]);close(b[11],b[7]-b[5])
    elif name=="deming-reciprocal-symmetry":
        close(b[1]*b[3],1);close(b[4],0);close(b[5],0);close(b[6],0)
    elif name=="ratio-empirical-likelihood":
        close(b[4],a[1]);close(b[5],1);close(b[6],0);le(0,b[2]);le(0,b[3])
    elif name=="bootstrap-jackknife-mean-scale":
        close(b[0],(a[0]-1)/a[0]*b[1]);close(b[2],0);close(b[1],b[4]/a[0]);le(0,b[3])
    elif name=="em-path-global-gap":
        T=int(a[2]);L=b[T+1:2*(T+1)];assert all(u<=v+1e-8 for u,v in zip(L,L[1:]));le(0,b[-2]);close(b[-2],b[-3]-L[-1]);le(0,b[-4]);le(b[-4],1)
    elif name=="louis-em-contraction":
        close(b[0],b[1]-b[2]);close(b[3],b[4]);close(b[3],b[5]);le(0,b[3]);le(b[3],1)
    else:raise AssertionError(name)
def main():
    publish=len(sys.argv)==3 and sys.argv[1]=="--publish"
    total=coords=0
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/"experiment"
        if not publish:subprocess.run([sys.argv[1],"-std=c++17","-O2","-Wall","-Wextra","-Werror",str(R.parent/"cpp/estimation_experiments.cpp"),"-o",str(exe)],check=True)
        for m in E:
            if publish and m["g"]!=sys.argv[2]:continue
            name=m["id"];grid=list(csv.DictReader((R/f"estimation-experiment-{name}-inputs.csv").open()));assert len(grid)==len(m["cases"])
            result=R/f"estimation-experiment-{name}-results.csv";saved=list(csv.DictReader(result.open())) if result.exists() else []
            if saved:assert len(saved)==len(grid)
            for i,a in enumerate(m["cases"],1):
                try:
                    row=grid[i-1];assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a)
                    v=experiment(name,a);inv(name,a,v)
                    if not publish:
                        w=list(map(float,subprocess.check_output([str(exe),name,*map(str,a)],text=True).strip().split(",")));same(w,v);inv(name,a,w)
                    if saved:
                        row=saved[i-1];assert row["method"]==name and int(row["case"])==i;same(list(map(float,row["inputs"].split())),a);same(list(map(float,row["outputs"].split())),v)
                    if publish:print("EST_EXPERIMENT|"+json.dumps([name,i,a,v],separators=(",",":"),allow_nan=False),flush=True)
                except Exception as e:raise AssertionError((name,i,a,str(e))) from e
                total+=1;coords+=len(v)
            print(name,len(grid),"scenarios",flush=True)
    print(total,"scenarios",coords,"output coordinates")
if __name__=="__main__":main()
