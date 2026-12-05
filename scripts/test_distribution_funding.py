import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
RESEARCH=ROOT/"quant"/"research"
sys.path.insert(0,str(RESEARCH))
from distribution_funding import compute
from distribution_funding_experiment import run

def close(x,y):
    assert math.isclose(x,y,rel_tol=2e-8,abs_tol=2e-8),(x,y)

def invariants(name,a,b):
    if name=="spearman-ties":
        assert abs(b[0])<=1+1e-12 and min(b[1:])>0
    elif name=="kendall-b":
        close(sum(b[1:]),a[0]*(a[0]-1)/2);assert abs(b[0])<=1+1e-12
    elif name=="empirical-copula":
        assert b[3]-1e-12<=b[0]<=b[4]+1e-12
    elif name=="tail-overlap":
        assert all(0<=v<=1 for v in b)
    elif name=="clayton":
        assert max(0,a[0]+a[1]-1)-1e-12<=b[0]<=min(a[:2])+1e-12 and b[1]>0
    elif name=="clayton-inverse": close(b[1],a[1])
    elif name=="hill": close(b[0]*b[1],1)
    elif name=="mean-excess":
        close(b[0],b[1]*a[0]);assert b[0]>=2 and b[2]>0
    elif name=="gpd-quantile": close(b[0]+b[1],1);close(b[3],a[3])
    elif name=="pot-var-es": close(b[1]-b[0],b[2]);assert b[2]>0
    elif name=="gpd-moments": close(b[1]/(1-b[0]),b[2])
    elif name=="gpd-threshold-stability": close(b[2],b[3])
    elif name=="partial-moments": close(b[0]-b[1],b[4]-a[1])
    elif name=="expectile": close(b[1],0);assert min(a[2:])-1e-12<=b[0]<=max(a[2:])+1e-12
    elif name=="spectral-power": close(b[1],1);assert min(a[2:])-1e-12<=b[0]<=max(a[2:])+1e-12
    elif name=="stop-loss": close(b[0]+b[3],sum(a[2:])/a[0])
    elif name=="layer-premium": close(b[0]+b[1],a[2]);assert 0<=b[2]<=b[3]<=1
    elif name=="stochastic-dominance": assert b[0]>=0 and b[1]<=0
    elif name=="midpoint-exp": assert b[3]<=b[2]+1e-8
    elif name=="simpson-richardson": assert abs(b[1]-b[3])<=abs(b[0]-b[3])+1e-8
    elif name=="legendre3": close(b[0],b[1]);close(b[2],0)
    elif name=="hermite3": assert b[2]>=0
    elif name=="chebyshev":
        if a[1]<2*a[0]: close(b[0],b[1])
    elif name=="coupon-integral": close(b[0],b[1]+b[2]);close(b[3],a[0]*a[1])
    elif name=="cross-quotes": assert b[0]<=b[1]
    elif name=="cip-basis": close(b[2]-a[2],b[3])
    elif name=="cip-bounds": assert b[0]<=b[1]+1e-12
    elif name=="forward-mtm": close(b[0],b[2]-b[3])
    elif name=="foreign-hedge": close(b[0]+b[1],b[2])
    elif name=="fx-roll": assert b[2]<=min(a[1],b[0])+1e-8
    elif name=="psa-age": assert 0<=b[0]<=b[1]<=1 and 0<=b[4]<=1
    elif name=="arm-caps":
        last=a[0]
        for i,v in enumerate(b):
            assert abs(v-last)<=a[1 if i==0 else 2]+1e-10
            assert max(a[4],a[0]-a[3])-1e-10<=v<=a[0]+a[3]+1e-10
            last=v
    elif name=="arm-recast":
        close(b[1]+b[2],a[0]);close(b[2]+b[3],b[0]*a[3])
    elif name=="competing-exits": close(sum(b[:3]),a[3]);close(b[3]+b[4],b[1])
    elif name=="reserve-waterfall":
        close(sum(b[:3]),a[2]);close(b[0]+b[3]+b[5],a[1]);close(a[0]-b[1]+b[3],b[4])
        assert -1e-10<=b[4]<=a[3]+1e-10
    elif name=="servicing-strip": close(b[0]-b[1],b[2]);close(b[3],a[0])
    else: raise AssertionError(name)

def main():
    catalog=json.loads((RESEARCH/"distribution-funding-cases.json").read_text())
    assert len(catalog)==36 and len({m["id"] for m in catalog})==36
    groups=Counter(m["group"] for m in catalog);assert len(groups)==6 and set(groups.values())=={6}
    compiler=sys.argv[1] if len(sys.argv)>1 else "g++"
    with tempfile.TemporaryDirectory() as temp:
        exe=Path(temp)/"df"
        subprocess.run([compiler,"-std=c++17","-O2","-Wall","-Wextra","-Werror",
                        str(ROOT/"quant"/"cpp"/"distribution_funding.cpp"),"-o",str(exe)],check=True)
        cases=coords=invalid=0
        for m in catalog:
            for a in m["cases"]:
                name=m["id"]
                b=list(map(float,subprocess.check_output([str(exe),name,*map(str,a)],text=True).strip().split(",")))
                ref=compute(name,a)
                assert len(ref)==len(b)
                for x,y in zip(b,ref): close(x,y);coords+=1
                invariants(name,a,b)
                cases+=1
            for a in m["invalid"]:
                assert subprocess.run([str(exe),m["id"],*map(str,a)],capture_output=True).returncode!=0,m["id"]
                try: compute(m["id"],a)
                except (ValueError,IndexError): pass
                else: raise AssertionError((m["id"],a))
                invalid+=1
            for args in ([],["nan"]):
                assert subprocess.run([str(exe),m["id"],*args],capture_output=True).returncode!=0
                invalid+=1
        for g in groups:
            csvpath=RESEARCH/f"distribution-project-{g}.csv"
            result=Path(temp)/f"{g}.csv"
            run(csvpath,result)
            with csvpath.open() as f: raw=list(csv.DictReader(f))
            with result.open() as f: output=list(csv.DictReader(f))
            expected=[(m["id"],i+1,a) for m in catalog if m["group"]==g for i,a in enumerate(m["cases"])]
            assert len(raw)==len(output)==len(expected)
            for x,y,(name,i,a) in zip(raw,output,expected):
                assert x["method"]==y["method"]==name and int(x["case"])==int(y["case"])==i
                assert list(map(float,x["inputs"].split()))==a
                assert y["inputs"]==x["inputs"]
                for r,s in zip(map(float,y["outputs"].split()),compute(name,a)): close(r,s)
        print(f"{cases} independent cases; {coords} numerical coordinates; {invalid} rejected inputs; 6 experiment grids")
if __name__=="__main__":
    main()
