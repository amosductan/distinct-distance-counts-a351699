"""Build the OEIS files: b351699.txt (rows 1 to 16) from the published rows and our logs, and print the new terms."""
import re, subprocess, sys
src=open("published.py").read(); P=[int(x) for x in re.search(r'"([\d,]+)"\.split',src)[1].split(",")]+[int(x) for x in re.search(r"enumerate\(\[(7,360[\d,]+)\]",src)[1].split(",")]; assert len(P)==91
o={}
for l in open("rows12_14.log"):
    m=re.match(r"14 (\d+) \d+ part 0/1 raw (\d+) div (\d+)",l)
    if m: assert int(m[2])%int(m[3])==0; o[14,int(m[1])]=int(m[2])//int(m[3])
for l in subprocess.run([sys.executable,"total.py","row14.log","rows15_16.log"],capture_output=True,text=True).stdout.splitlines():
    m=re.match(r"(\d+) (\d+) \d+ parts 24/24 count (\d+)",l); assert m,l; o[int(m[1]),int(m[2])]=int(m[3])
N=[o[n,k] for n in (14,15,16) for k in range(1,n+1)]; A=P+N; assert len(A)==136
open("b351699.txt","w",newline="\n").write("".join(f"{i} {x}\n" for i,x in enumerate(A,1)))
for n in (14,15,16): print(f"row {n}:",", ".join(str(o[n,k]) for k in range(1,n+1)))
