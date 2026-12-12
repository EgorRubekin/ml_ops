import argparse
import csv
import os
from pathlib import Path
from app.contract import normalize,COLUMNS

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('csv',type=Path);args=parser.parse_args()
    tmp=args.csv.with_suffix('.normalized.tmp')
    with args.csv.open(newline='') as source,tmp.open('w',newline='') as destination:
        writer=csv.DictWriter(destination,fieldnames=COLUMNS)
        writer.writeheader()
        for row in csv.DictReader(source):writer.writerow(normalize(row))
    os.replace(tmp,args.csv)
