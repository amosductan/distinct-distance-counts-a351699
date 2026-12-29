import re,subprocess,sys
import os; B=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","")
o={}
for l in subprocess.run([sys.executable,B+"total.py",B+"row14.log",B+"rows15_16.log"],capture_output=True,text=True).stdout.splitlines():
    m=re.match(r"(\d+) (\d+) (\d+) .*count (\d+)",l); o[int(m[1]),int(m[2])]=(int(m[3]),int(m[4]))
for l in open(B+"rows12_14.log"):
    m=re.match(r"14 (\d+) (\d+) part 0/1 .*count (\d+)",l)
    if m: o[14,int(m[1])]=(int(m[2]),int(m[3]))
c={(int(a),int(b)):(int(p),int(x)) for a,b,p,x in re.findall(r"n=(\d+) k=(\d+) points=(\d+) count=(\d+)",open(B+"codex-check/results.txt").read())}
print("ours",len(o),"of 45; Codex",len(c),"; agree",sum(o.get(k)==v for k,v in c.items()),"; differ",[(k,o.get(k),v) for k,v in c.items() if o.get(k)!=v],"; Codex not reached",sorted(set(o)-set(c)))
