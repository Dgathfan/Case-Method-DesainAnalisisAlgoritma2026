"""Soal 4 (PB = pencarian rute): A* untuk ACVRP + reimplementasi Brute Force / Backtracking-Pruning.
Data tim: distance_matrix.csv, locations.csv (Dataset_VRP_Surakarta_Paket_v3).
Jalankan: python soal4_astar.py [folder_data] [C2 C3 C4 C5 C10]"""
import csv, heapq, itertools, math, sys, functools
Q, K = 30, 2            # kapasitas motor, jumlah motor

def load(path="ds/"):
    rows = list(csv.reader(open(path + "distance_matrix.csv"))); ids = rows[0][1:]
    D = {(r[0], ids[j]): float(r[1 + j]) for r in rows[1:] for j in range(len(ids))}
    dem = {r["ID"]: int(r["Demand_paket"]) for r in csv.DictReader(open(path + "locations.csv"))}
    return D, dem

def h_state(D, dem, s, full):
    """Heuristik admissible. s = (lokasi, terkunjungi, muatan rute berjalan, rute dimulai)."""
    loc, V, load, r = s; U = full - V
    if not U: return D[(loc, "D0")] if loc != "D0" else 0.0
    R = sum(dem[j] for j in U)
    if loc == "D0": m = math.ceil(R / Q); ends = m          # rute baru yang pasti dimulai dari depot
    else:           m = 1 if R > Q - load else 0; ends = 1 + m
    pred = ({loc} if loc != "D0" else set())
    tot, free, extra = 0.0, 0, []
    for j in U:
        cand = [D[(k, j)] for k in (set(U) - {j}) | pred]      # pendahulu bukan depot
        b = D[("D0", j)]
        if not cand: tot += b; free += 1                        # hanya bisa dari depot
        else:
            a = min(cand); tot += min(a, b)
            if b < a: free += 1
            else: extra.append(b - a)
    tot += sum(sorted(extra)[:max(0, m - free)])                # paksa >= m pelanggan berpendahulu depot
    tails = sorted(D[(k, "D0")] for k in (set(U) | pred))
    return tot + sum(tails[:ends])                              # sisi masuk ke depot

def astar(D, dem, cust, hf=h_state, tie_deep=True, sym=True):
    cust = tuple(sorted(cust, key=lambda c: int(c[1:]))); full = frozenset(cust); lo = cust[0]
    s0 = ("D0", frozenset(), 0, 0); cnt = itertools.count()
    pq = [(hf(D, dem, s0, full), 0, next(cnt), 0.0, s0, "D0")]; best = {s0: 0.0}; exp = 0; gen = 1; trace = []
    while pq:
        f, _, _, g, s, path = heapq.heappop(pq)
        if g > best.get(s, 1e18) + 1e-9: continue
        loc, V, load, r = s
        if V == full and loc == "D0": return g, path, exp, gen, trace
        exp += 1; kids = []; U = full - V
        trace.append((exp, path, round(g, 1), round(f - g, 1), round(f, 1)))
        for j in sorted(U, key=lambda c: int(c[1:])):
            if load + dem[j] > Q or (loc == "D0" and r >= K): continue
            kids.append(((j, V | {j}, load + dem[j], r + 1 if loc == "D0" else r), g + D[(loc, j)], path + "-" + j))
        if loc != "D0" and not (sym and r == 1 and lo not in V and V != full):   # pemecah simetri
            kids.append((("D0", V, 0, r), g + D[(loc, "D0")], path + "-D0"))
        for s2, g2, p2 in kids:
            if g2 < best.get(s2, 1e18) - 1e-9:
                best[s2] = g2; gen += 1
                heapq.heappush(pq, (g2 + hf(D, dem, s2, full), -g2 if tie_deep else 0, next(cnt), g2, s2, p2))
    return None

def team(D, dem, cust, prune):
    """Reimplementasi Brute Force / Backtracking+Pruning sesuai deskripsi artikel (hitung pemanggilan rekursif).
    Angka persis ACVRP_Solver.java tim dapat berbeda: jalankan Java tim pada instansi yang sama."""
    cust = sorted(cust, key=lambda c: int(c[1:])); n = len(cust); best = [1e18, None]; calls = [0]; lo = cust[0]
    def rec(k, loc, vis, load, dist, routes):
        calls[0] += 1
        if prune and dist >= best[0]: return                       # pruning 1: batas jarak
        if len(vis) == n:
            if k == 1: return                                       # kendaraan 2 harus terpakai
            tot = dist + D[(loc, "D0")]
            if tot < best[0]: best[0] = tot; best[1] = [r[:] for r in routes]
            return
        for j in cust:
            if j in vis or load + dem[j] > Q: continue
            routes[-1].append(j); rec(k, j, vis | {j}, load + dem[j], dist + D[(loc, j)], routes); routes[-1].pop()
        if k == 1 and routes[-1]:                                   # pindah ke kendaraan 2
            if prune and sum(dem[c] for c in cust if c not in vis) > Q: return   # pruning 3: sisa kapasitas
            if prune and lo not in vis: return                      # pruning 2: pemecah simetri
            routes.append([]); rec(2, "D0", vis, 0, dist + D[(loc, "D0")], routes); routes.pop()
    rec(1, "D0", frozenset(), 0, 0.0, [[]])
    return best[0], best[1], calls[0]

def verify_h(D, dem, cust):
    """Uji empiris: h <= h* (admissible) dan h(s) <= c(s,s') + h(s') (konsisten) di semua status yang dapat dicapai."""
    full = frozenset(cust)
    def succ(s):
        loc, V, load, r = s; out = []
        for j in full - V:
            if load + dem[j] > Q or (loc == "D0" and r >= K): continue
            out.append(((j, V | {j}, load + dem[j], r + 1 if loc == "D0" else r), D[(loc, j)]))
        if loc != "D0": out.append((("D0", V, 0, r), D[(loc, "D0")]))
        return out
    @functools.lru_cache(None)
    def hstar(s):
        loc, V, _, _ = s
        if V == full: return D[(loc, "D0")] if loc != "D0" else 0.0
        return min((c + hstar(s2) for s2, c in succ(s)), default=1e18)
    seen, st, n, bad_a, bad_c = set(), [("D0", frozenset(), 0, 0)], 0, 0, 0
    while st:
        s = st.pop()
        if s in seen: continue
        seen.add(s); hv = h_state(D, dem, s, full); hs = hstar(s)
        if hs < 1e17:
            n += 1; bad_a += hv > hs + 1e-6
            for s2, c in succ(s):
                if hstar(s2) < 1e17 and hv > c + h_state(D, dem, s2, full) + 1e-6: bad_c += 1
        st.extend(s2 for s2, _ in succ(s))
    return n, bad_a, bad_c

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "ds/"
    cust = sys.argv[2:] or ["C2", "C3", "C4", "C5", "C10"]
    D, dem = load(path)
    print("Instansi:", {c: dem[c] for c in cust}, "total demand", sum(dem[c] for c in cust))
    g, p, e, gen, tr = astar(D, dem, cust)
    print(f"A*  : {g:.2f} m  rute {p}  ekspansi {e}  dibangkitkan {gen}")
    for t in tr: print("   ", t)
    print("BF  :", team(D, dem, cust, False)); print("BT+P:", team(D, dem, cust, True))
    print("Uji h (status layak, pelanggaran admissible, pelanggaran konsistensi):", verify_h(D, dem, cust))
    g, p, e, gen, _ = astar(D, dem, [f"C{i}" for i in range(1, 11)])
    print(f"Seluruh data n=10: A* {g:.1f} m  ekspansi {e}  dibangkitkan {gen}")
