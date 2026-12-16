import itertools, heapq
INF=float('inf')
C=[[4,9,13,9],[12,2,14,12],[10,12,9,5],[12,3,12,13]]  # d2=7
n=4
def reduce(M):
    M=[r[:] for r in M]; tot=0
    for i,r in enumerate(M):
        m=min(r)
        if m<INF and m>0:
            tot+=m; M[i]=[x-m for x in r]
    for j in range(n):
        m=min(M[i][j] for i in range(n))
        if m<INF and m>0:
            tot+=m
            for i in range(n): M[i][j]-=m
    return M,tot
root,r0=reduce(C); print("root",r0,root)
cnt=1; nodes={1:(r0,0,[],root)}; heap=[(r0,1)]
while True:
    c,id_=heapq.heappop(heap); _,lvl,asg,M=nodes[id_]
    print("E=",id_,"c=",c,asg)
    if lvl==n: print("OPT",asg,c,"nodes",cnt); break
    for j in range(n):
        if (j+1) in asg: continue
        M2=[r[:] for r in M]
        for k in range(n): M2[lvl][k]=INF; M2[k][j]=INF
        M3,r=reduce(M2); cnt+=1
        cc=c+M[lvl][j]+r; nodes[cnt]=(cc,lvl+1,asg+[j+1],M3)
        print("  node",cnt,f"{'abcd'[lvl]}->{j+1}","r=",r,"c=",cc)
        heapq.heappush(heap,(cc,cnt))
# brute
print(min((sum(C[i][p[i]] for i in range(n)),p) for p in itertools.permutations(range(n))))
# DP
from functools import lru_cache
@lru_cache(None)
def f(k,S):
    if k==n: return 0,None
    return min((C[k][j]+f(k+1,S-{j})[0],j+1) for j in S)
S0=frozenset(range(n)); print(f(0,S0))
cnt=0
for k in range(n):
    for S in itertools.combinations(range(n),n-k): cnt+=1
print("states",cnt)
