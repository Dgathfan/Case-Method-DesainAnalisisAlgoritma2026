P=[12,19,27,33,41,48,56,62,70,77,85,93]
Q=[2,3,5,6,8,9,11,12,14,15,17,2048]

def binary_search(A,K,trace=False):
    i,j,probe=0,len(A)-1,0
    while i<=j:
        mid=(i+j)//2; probe+=1
        if trace: print(f"  bin i={i+1} j={j+1} mid={mid+1} A={A[mid]}")
        if A[mid]==K: return mid,probe
        elif A[mid]<K: i=mid+1
        else: j=mid-1
    return -1,probe

def interpolation_search(A,K,trace=False):
    """versi perbaikan; indeks mulai 0; mengembalikan (idx, probe)"""
    i,j,probe=0,len(A)-1,0
    while i<=j and A[i]<=K<=A[j]:          # perbaikan #2 (rentang)
        if A[j]==A[i]:                      # perbaikan #1 (bagi nol)
            probe+=1
            return (i,probe) if A[i]==K else (-1,probe)
        mid=i+(j-i)*(K-A[i])//(A[j]-A[i])
        probe+=1
        if trace: print(f"  int i={i+1} j={j+1} mid={mid+1} A={A[mid]}")
        if A[mid]==K: return mid,probe
        elif A[mid]<K: i=mid+1              # perbaikan #3 (i = mid+1)
        else: j=mid-1
    return -1,probe

def buggy(A,K,maxit=1000):
    i,j=0,len(A)-1; it=0
    while i<=j:
        it+=1
        if it>maxit: return "LOOP TAK BERHENTI"
        try: mid=i+(j-i)*(K-A[i])//(A[j]-A[i])
        except ZeroDivisionError: return "ZeroDivisionError"
        try: v=A[mid]
        except IndexError: return f"IndexError (mid={mid})"
        if v==K: return mid
        elif v<K: i=mid
        else: j=mid-1
    return -1

if __name__=="__main__":
    for name,A,K in [("P",P,12),("Q",Q,6),("P",P,50)]:
        print(name,K)
        print(" binary",binary_search(A,K,True)); print(" interp",interpolation_search(A,K,True))
    print("--- kode asli ---")
    print("A=[5],K=5 :",buggy([5],5))
    print("A=[3,3,3],K=3 :",buggy([3,3,3],3))
    print("A=[1,2,3],K=100 :",buggy([1,2,3],100))
    print("A=[1,3,5],K=4 :",buggy([1,3,5],4))
    print("Q,K=6 (asli):",buggy(Q,6),"| P,K=12:",buggy(P,12))
    print("--- kode perbaikan ---")
    print("[5],5:",interpolation_search([5],5)); print("[3,3,3],3:",interpolation_search([3,3,3],3))
    print("[1,2,3],100:",interpolation_search([1,2,3],100)); print("[1,3,5],4:",interpolation_search([1,3,5],4))
    import random
    for _ in range(20000):
        A=sorted(random.sample(range(60),random.randint(0,12))); K=random.randint(-5,65)
        r=interpolation_search(A,K)[0]
        assert (r==-1 and K not in A) or (r>=0 and A[r]==K)
    print("uji acak 20000 kasus: OK")
