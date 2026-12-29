"""Compare our counts with the published A351699 rows (rows 1 to 12 from the entry, row 13 from its b-file) and with ChatGPT's row 14 pilot."""
import re
P=[int(x) for x in "1,1,1,1,2,1,1,1,5,10,1,5,28,7,21,2,19,8,104,330,2,1,4,70,15,110,574,1,3,30,272,205,4,71,563,1991,4,68,50,1001,113,1130,4,76,383,9,8,362,35,1150,23,363,3975,7,38,8,18,1082,415,2,638,7503,23,515,5802,2,2,150,62,4238,120,1,55,1776,17277,26,481,2388".split(",")]
want={}; i=0
for n in range(1,13):
    for k in range(1,n+1): want[n,k]=P[i]; i+=1
assert i==len(P); want.update({(14,k+1):x for k,x in enumerate([14,4,2563,1075,2,539,20971,179,3255,58763])})
want.update({(13,k+1):x for k,x in enumerate([7,360,561,69,2006,17,1854,3,100,2147,21122,4,59])})
got={}
for f in ("rows3_11.log","rows12_14.log"):
    for l in open(f):
        m=re.match(r"(\d+) (\d+) \d+ part 0/1 raw (\d+) div (\d+)",l)
        if m: n,k,r,d=map(int,m.groups()); got[n,k]=r/d
for a,b,name in ((3,13,"published rows 3-13"),(14,14,"ChatGPT row 14, k 1-10")):
    c=[q for q in want if a<=q[0]<=b]; bad=[(q,got.get(q),want[q]) for q in c if got.get(q)!=want[q]]; print(name,len(c)-len(bad),"of",len(c),"agree; differ or missing:",bad)
