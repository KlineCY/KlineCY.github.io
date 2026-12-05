import csv
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/"quant"/"research"
sys.path.insert(0,str(R))
from distribution_integrated import experiment,run

def close(x,y):
    assert math.isclose(x,y,rel_tol=2e-8,abs_tol=2e-8),(x,y)

def invariants(name,a,b):
    if name=="clayton-tail-path": close(b[3],a[2]);assert b[0]>=b[1]-1e-12
    elif name=="rank-transform":
        for i in (0,2,4): close(b[i],b[i+1])
    elif name=="pot-threshold-invariance": close(b[0],b[2]);close(b[1],b[3])
    elif name=="pareto-grid": close(b[4],a[2]/a[1]);assert b[0]>0 and b[2]>0
    elif name=="expectile-omega": close(b[3],b[4]);close(b[5],0)
    elif name=="layer-telescope": close(sum(b[:3]),b[4]);close(b[3],b[4]);close(b[5],b[1]+b[2])
    elif name=="quadrature-convergence": assert b[1]<=b[0]+1e-8 and b[3]<=b[2]+1e-8
    elif name=="coupon-piecewise": close(b[0],b[1]);close(b[2],b[3]);close(b[4],b[5])
    elif name=="cip-mtm-chain": assert b[1]-1e-12<=b[0]<=b[2]+1e-12;close(b[0],b[4]);close(b[5],0)
    elif name=="hedge-path": close(b[0],b[1])
    elif name=="arm-loan-path": close(b[0]+b[1],a[0]);close(b[1]+b[2],b[3])
    elif name=="credit-reserve-chain":
        close(sum(b[:3]),a[0]);close(b[3]+b[4],b[1])
        assert 0<=b[5]<=a[2]+1e-10 and 0<=b[6]<=b[3]+1e-10
    else: raise AssertionError(name)

def main():
    c=json.loads((R/"distribution-integrated-catalog.json").read_text())
    assert len(c)==12 and len({m["id"] for m in c})==12
    compiler=sys.argv[1] if len(sys.argv)>1 else "g++"
    with tempfile.TemporaryDirectory() as temp:
        exe=Path(temp)/"integrated"
        subprocess.run([compiler,"-std=c++17","-O2","-Wall","-Wextra","-Werror",
          "-DDISTRIBUTION_FUNDING_LIBRARY",str(ROOT/"quant"/"cpp"/"distribution_funding.cpp"),
          str(ROOT/"quant"/"cpp"/"distribution_funding_experiments.cpp"),"-o",str(exe)],check=True)
        cases=coords=0
        for m in c:
            name=m["id"];source=R/f"distribution-integrated-{name}.csv";dest=Path(temp)/f"{name}.csv"
            run(source,dest)
            with dest.open() as f: rows=list(csv.DictReader(f))
            with (R/f"distribution-integrated-{name}-results.csv").open() as f: published=list(csv.DictReader(f))
            assert len(published)==len(rows)
            assert len(rows)==len(m["cases"])
            for i,(a,row) in enumerate(zip(m["cases"],rows),1):
                assert row["experiment"]==name and int(row["case"])==i
                assert list(map(float,row["inputs"].split()))==a
                ref=list(map(float,row["outputs"].split()))
                native=list(map(float,subprocess.check_output([str(exe),name,*map(str,a)],text=True).strip().split(",")))
                assert len(ref)==len(native)
                stored=published[i-1]
                assert stored["experiment"]==name and int(stored["case"])==i
                assert list(map(float,stored["inputs"].split()))==a
                values=list(map(float,stored["outputs"].split()))
                assert len(values)==len(native)
                for x,y in zip(native,values): close(x,y)
                for x,y in zip(native,ref): close(x,y);coords+=1
                invariants(name,a,native);cases+=1
            assert subprocess.run([str(exe),name,"nan"],capture_output=True).returncode!=0
        print(f"12 integrated studies; {cases} scenarios; {coords} output coordinates")
if __name__=="__main__": main()
