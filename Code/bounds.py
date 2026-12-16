"""H. Hamam | Exact finite allocation bounds, two types of fixed-length trials."""
from collections import Counter
from itertools import product
from math import sqrt, hypot
from pathlib import Path
import csv,json

def extremes(n,m,A,B):
    """Return all candidate minimizing histograms and a universal maximizing histogram.
    A and B count successes in the two blocks. Keys are (x,y), values are frequencies.
    """
    if not all(type(k) is int for k in (n,m,A,B)) or n<2 or m<1 or not(0<=A<=m*n and 0<=B<=m*n):
        raise ValueError("Expected integer n>=2, m>=1 and totals in [0,nm]")
    pts=list(product(range(m+1),repeat=2))
    hist=set()
    for i,(x,y) in enumerate(pts):
        U,V=A-n*x,B-n*y
        for j in range(i+1,len(pts)):
            h,k=pts[j][0]-x,pts[j][1]-y
            cross=h*V-k*U
            if abs(cross)>n:continue
            for a,b in pts[j+1:]:
                d=h*(b-y)-k*(a-x)
                if abs(d)!=1:continue
                r=cross*d
                s=(U*(b-y)-V*(a-x))*d
                if min(r,s,n-r-s)>=0:
                    hist.add(tuple((u,v) for u,v in zip((pts[i],pts[j],(a,b)),(n-r-s,s,r)) if v))
    def fill(t):return [min(m,max(0,t-i*m)) for i in range(n)]
    high=Counter(zip(fill(A),fill(B)))
    low=[dict(z) for z in sorted(hist)]
    if not low:raise ArithmeticError('No primitive triangle found')
    for w in low+[high]:
        assert sum(w.values())==n and all(sum(t[i]*v for t,v in w.items())==q for i,q in enumerate((A,B)))
    return low,high

def ss(w,a,b):
    return sum(v*(a*x+b*y)**2 for (x,y),v in w.items())

def solve(model,j,den=100):
    """Integer weights den-j, j. Return percent mean, endpoints of SE and witnesses."""
    n,m,A,B,candidates,high=model
    if not (0<=j<=den and den>0):raise ValueError("Invalid weights")
    a,b=den-j,j
    low=min(candidates,key=lambda w:ss(w,a,b))
    S=a*A+b*B
    def se(w):
        return 100*sqrt((n*ss(w,a,b)-S*S)/(n-1))/(n*m*den)
    return 100*S/(n*m*den),se(low),se(high),low,high

def model(n,m,A,B):
    return n,m,A,B,*extremes(n,m,A,B)

def verify():
    """Independent enumeration of every ordered assignment in small rectangles."""
    tests=allocs=0
    for n,m in [(2,1),(3,2),(4,2),(3,3)]:
        samples={}
        for pairs in product(list(product(range(m+1),repeat=2)),repeat=n):
            key=tuple(map(sum,zip(*pairs)))
            samples.setdefault(key,[]).append(pairs)
            allocs+=1
        for (A,B),group in samples.items():
            low,high=extremes(n,m,A,B)
            for j in range(11):
                values=[sum(((10-j)*x+j*y)**2 for x,y in pairs) for pairs in group]
                assert min(values)==min(ss(w,10-j,j) for w in low)
                assert max(values)==ss(high,10-j,j)
                tests+=1
    print('Ordered allocations:',allocs,' | margin-weight cases:',tests)
    return tests,allocs

def tutor(rows):
    B,T=[list(map(float,r[1:])) for r in rows]
    a,u=T[0]-B[0],T[2]-B[2]
    sa,su=B[1]+T[1],B[3]+T[3]
    z=1.959964
    def cutoff(err):
        L=a-2*err-z*(sa+2*err)
        R=u-2*err-z*(su+2*err)
        if min(L,R)>0:return 0.
        if L<=0:raise ValueError('Expected positive practice endpoint')
        return -R/(L-R)
    def ind(t):
        return t*a+(1-t)*u-z*hypot(t*T[1],t*B[1],(1-t)*T[3],(1-t)*B[3])
    lo,hi=0.,1.
    assert ind(lo)<0<ind(hi)
    for _ in range(60):
        mid=(lo+hi)/2
        if ind(mid)>0:hi=mid
        else:lo=mid
    return dict(practice=a,exam=u,cutoff=cutoff(0),rounding_cutoff=cutoff(.05),independent=hi)

def run(inputs,out):
    out.mkdir(exist_ok=True,parents=True)
    def rows(name):return list(csv.reader(inputs[name].splitlines()))[1:]
    vals=tutor(rows('math'))
    print('Tutor analysis',vals)
    models={}
    for name,c,e,n,m in rows('advice'):
        n,m=int(n),int(m)
        x,y=int(c)*n*m,(100-int(e))*n*m
        if x%100 or y%100:raise ValueError('Supply integer-compatible percentages')
        models[name]=model(n,m,x//100,y//100)
    witness=[];summary=[]
    for j in range(101):
        q={k:solve(v,j) for k,v in models.items()}
        for arm,(mean,low,high,L,H) in q.items():
            for mode,w in [('min',L),('max',H)]:
                for (x,y),count in w.items():witness.append([arm,j,mode,x,y,count])
            if arm=='Control':continue
            base=q['Control']
            gap=mean-base[0]
            s,t=hypot(low,base[1]),hypot(high,base[2])
            limits=gap-1.959964*s,gap-1.959964*t
            summary.append([arm,j,gap,s,t,*limits])
            if j==50:print(arm, 'gap, SE min/max, lower limits:',*[round(v,5) for v in summary[-1][2:]])
    for name,header,body in [('bounds','arm p_percent gap min_se max_se lower_at_min lower_at_max',summary),
                             ('witnesses','arm p_percent extreme x y frequency',witness)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            w=csv.writer(f);w.writerow(header.split());w.writerows(body)
    (out/'tutor.json').write_text(json.dumps(vals,indent=2))
    return summary

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    verify()
    run({s:(root/'Data'/(s+'.csv')).read_text() for s in ('advice','math')},root/'Derived')
