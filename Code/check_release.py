"""Independent checks on exported allocation frequencies. No plotting required."""
from pathlib import Path
import csv,math,statistics,json,collections
root=Path(__file__).resolve().parents[1]
def read(f):
    with (root/f).open() as stream:return list(csv.DictReader(stream))
rates={r["arm"]:r for r in read("Data/advice.csv")}
profiles=collections.defaultdict(list)
for r in read("Derived/witnesses.csv"):
    x,y,n=map(int,[r["x"],r["y"],r["frequency"]])
    assert n>0 and 0<=min(x,y)<=max(x,y)<=12
    profiles[r["arm"],int(r["p_percent"]),r["extreme"]].extend([(x,y)]*n)
assert len(profiles)==4*101*2
se={}
for (arm,j,mode),pairs in profiles.items():
    r=rates[arm]
    assert len(pairs)==200
    assert sum(x for x,y in pairs)==24*int(r['correct_accept'])
    assert sum(y for x,y in pairs)==24*(100-int(r['incorrect_accept']))
    if mode=='min':assert len(set(pairs))<=3
    s=[((100-j)*x+j*y)/12 for x,y in pairs]
    se[arm,j,mode]=statistics.stdev(s)/math.sqrt(len(s))
rows=read('Derived/bounds.csv')
assert len(rows)==303
for r in rows:
    arm,j=r['arm'],int(r['p_percent'])
    assert float(r['min_se'])<=float(r['max_se'])+1e-10
    for mode in ('min','max'):
        v=math.hypot(se[arm,j,mode],se['Control',j,mode])
        assert abs(v-float(r[mode+'_se']))<1e-10
        assert abs(float(r['gap'])-1.959964*v-float(r['lower_at_'+mode]))<1e-10
q=json.loads((root/'Derived/tutor.json').read_text())
for e,name in [(0,'cutoff'),(.05,'rounding_cutoff')]:
    w=q[name]
    assert abs(5+w*17.4-2*e-1.959964*(3.5+w*2.8+2*e))<1e-10
print('Verified 808 constructed profiles, 606 contrast endpoints and both tutor thresholds.')
