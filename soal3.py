import heapq
d3=4; toll=2*d3+4
E={("S","A"):5,("S","B"):9,("A","C"):3,("A","D"):11,("C","E"):4,("C","T"):11,("B","D"):10,("D","E"):11,("E","T"):6,("B","T"):toll}
adj={}
for (u,v),w in E.items(): adj.setdefault(u,[]).append((v,w)); adj.setdefault(v,[]).append((u,w))
h=dict(S=12,A=10,B=15,C=8,D=14,E=5,T=0)
def search(hh,name):
    ag=[(hh["S"],0,0,"S")]; cnt=0; exp=0; seq=0; 
    pq=[(hh["S"],seq,0,"S")]
    while pq:
        f,_,g,path=heapq.heappop(pq)
        print(name,"E=",path,"g=",g,"f=",f)
        if path[-1]=="T": print(" solusi",path,g,"expanded",exp); return
        exp+=1
        for v,w in sorted(adj[path[-1]]):
            if v in path: continue
            seq+=1; heapq.heappush(pq,(g+w+hh[v],seq,g+w,path+v))
        print("   agenda:",sorted([(x[0],x[1],x[3]) for x in pq]))
search({k:0 for k in h},"UCS"); search(h,"A*")
# h*
dist={"T":0}; pq=[(0,"T")]
while pq:
    d,u=heapq.heappop(pq)
    if d>dist.get(u,1e9): continue
    for v,w in adj[u]:
        if d+w<dist.get(v,1e9): dist[v]=d+w; heapq.heappush(pq,(d+w,v))
print("h*",dist)
h2=dict(h); h2["B"]=4; search(h2,"A*h(B)=4")
