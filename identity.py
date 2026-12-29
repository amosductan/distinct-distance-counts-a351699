"""Outside check: the published number of largest subsets of an n x n grid (A335232, every placement and orientation) must equal
a sum over the smaller boxes a solution can span. A box a x b fits (n+1-a)(n+1-b) ways; a > b counts in both orientations.
usage: identity.py LOG...   Boxes that need a count we don't have make the line say NOT CHECKED."""
import sys, re, collections
A335232=[1,6,40,184,280,16,8,26800,4376,416,16,27488,536,587640,10192,128]
MAX={}; v=[int(l.split()[1]) for l in open("b351700.txt") if l.strip()]; i=0
for n in range(1,17):
    for k in range(1,n+1): MAX[n,k]=v[i]; i+=1
raw=collections.defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f):
        m=re.match(r"(\d+) (\d+) (\d+) part (\d+)/(\d+) raw (\d+) div",l)
        if m: n,k,M,p,q,r=map(int,m.groups()); raw[n,k,M,q][p]=r
T={(n,k):sum(x.values())//840 for (n,k,M,q),x in raw.items() if len(x)==q and M==MAX[n,k]}   # labeled counts, box fixed
for n in range(3,17):
    M=MAX[n,n]; need=[b for b in MAX if b[0]<=n and MAX[b]==M]; miss=[b for b in need if b not in T]
    if miss: print(n,M,"NOT CHECKED, missing",miss); continue
    s=sum(T[a,b]*(n+1-a)*(n+1-b)*(2 if a>b else 1) for a,b in need); print(n,M,s,A335232[n-1],"OK" if s==A335232[n-1] else "MISMATCH",need)
