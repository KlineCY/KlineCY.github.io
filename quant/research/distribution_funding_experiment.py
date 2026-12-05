"""Run a complete synthetic parameter grid and preserve every input."""
import argparse
import csv
from pathlib import Path
from distribution_funding import compute

def run(source,dest):
    with Path(source).open(newline="") as f, Path(dest).open("w",newline="") as out:
        reader=csv.DictReader(f)
        writer=csv.writer(out)
        writer.writerow(["method","case","inputs","outputs"])
        for row in reader:
            inputs=list(map(float,row["inputs"].split()))
            result=compute(row["method"],inputs)
            writer.writerow([row["method"],row["case"],row["inputs"],
                             " ".join(format(v,".17g") for v in result)])
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("destination")
    args=parser.parse_args()
    run(args.source,args.destination)
