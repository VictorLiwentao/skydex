"""recomputes the numbers in the entry from the tables in this folder (standard library only)"""
import csv,os
from math import comb
here=os.path.dirname(os.path.abspath(__file__));R=lambda f:list(csv.DictReader(open(os.path.join(here,f))))
def interval(k,n):
    cdf=lambda p,m:sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(m+1))
    def solve(f):
        a,b=0.,1.
        for _ in range(60):
            m=(a+b)/2
            if f(m): a=m
            else: b=m
        return a
    return (0. if k==0 else solve(lambda p:1-cdf(p,k-1)<.025)),solve(lambda p:cdf(p,k)>.025)
c=R('candidates.csv')
for g in ('clear','probable'):
    q=[r for r in c if r['grade']==g];print(g,len(q),'not listed before',sum(r['already_listed_as']=='' for r in q))
best=[r for r in c if r['best_model_subset']=='yes'];print('lens model wins by more than 40 %:',len(best),'not listed before',sum(r['already_listed_as']=='' for r in best))
for k in ('made-up chance neighbour','spiral, ring or companion'):
    q=[float(r['chi2_lookalike_over_lens']) for r in R('lens_model_controls.csv') if r['kind']==k];print(k,len(q),'above 1.4:',sum(x>1.4 for x in q))
b=[r for r in R('blind_test.csv') if r['kind'].startswith('made-up')];k=sum(r['blind_grade']=='strong' for r in b);lo,hi=interval(k,len(b))
passed=230/187827*897401   # made-up ones that pass the finder / tried, times F158 galaxies brighter than 20.5
print('chance neighbours expected to pass the finder in F158: %.0f; called strong: %d of %d -> %.0f expected (%.0f to %.0f)'%(passed,k,len(b),passed*k/len(b),passed*lo,passed*hi))
