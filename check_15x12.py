"""Check the one arrangement of 12 points on a 15 x 12 grid: all distances different, all four sides touched."""
P=[(0,0),(0,9),(0,10),(2,0),(3,1),(6,4),(6,11),(9,4),(13,2),(14,0),(14,6),(14,11)]
D={(a-c)**2+(b-d)**2 for i,(a,b) in enumerate(P) for c,d in P[:i]}
xs,ys=zip(*P); assert len(set(P))==12 and len(D)==66 and (min(xs),max(xs),min(ys),max(ys))==(0,14,0,11); print("12 points, 66 different distances, all four sides touched")
