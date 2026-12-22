"""Integrate measured mean-current intervals for one complete 24-hour day."""
import csv,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reference.radio import allowance

def integrate(rows):
    end=0.
    totals={}
    for row in rows:
        a,b,i=(float(row[k]) for k in ('start_s','end_s','mean_mA'))
        s=row['state'].strip()
        if not (s and all(map(math.isfinite,(a,b,i))) and a==end and a<b<=86400 and i>=0):
            raise ValueError('invalid interval, gap, overlap or charging current')
        totals[s]=totals.get(s,0)+i*(b-a)/3600
        end=b
    if end!=86400:raise ValueError('need one complete day')
    return totals

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv')
    parser.add_argument('--radio-off-baseline',action='store_true',help='Only for a measured radio-off day')
    parser.add_argument('--usable-mah',type=float,default=736.)
    a=parser.parse_args()
    with open(a.csv,newline='') as f: totals=integrate(csv.DictReader(f))
    daily=sum(totals.values())
    for k,v in sorted(totals.items()):print(f'{k} {v:.5f} mAh')
    print(f'Total {daily:.5f} mAh/day')
    if a.radio_off_baseline:
        print(f'Automatic sync ceiling {allowance(daily,a.usable_mah):.5f} mAh/day at 21 days')
