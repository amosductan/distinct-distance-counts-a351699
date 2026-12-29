"""Add up the parts of each count and check nothing is missing. usage: total.py LOG..."""
import re, sys, collections
g=collections.defaultdict(dict); nd=collections.Counter()
for f in sys.argv[1:]:
    for l in open(f):
        m=re.match(r"(\d+) (\d+) (\d+) part (\d+)/(\d+) raw (\d+) div (\d+) count \d+ rem \d+ nodes (\d+)",l)
        if not m: continue
        n,k,M,i,p,r,d,c=map(int,m.groups()); g[n,k,M,p,d].setdefault(i,r); assert g[n,k,M,p,d][i]==r; nd[n,k,M]+=c
for (n,k,M,p,d),x in sorted(g.items()):
    s=sum(x.values()); print(n,k,M,f"parts {len(x)}/{p}", f"count {s//d}" if len(x)==p and s%d==0 else ("INCOMPLETE" if len(x)<p else f"NOT DIVISIBLE rem {s%d}"), "nodes",nd[n,k,M])
