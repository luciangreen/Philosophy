"""Python reference model of thermomagic/fixpoint, step for step with the Prolog.

Optimisation passes, applied until none lowers the energy (gate count + 3 x T-count):
  thermomagic's proven rewrites; a phase-aware single-qubit peephole with an exact optimal
  table; a two-qubit window peephole with an exact optimal table; resynthesis of classical
  circuits (optimal CNOT part, phase polynomial with relation search, Pauli X placement);
  resynthesis of classical regions between Hadamards.  Path sums gain the omega rule.
"""
import heapq
import os
import sys
from collections import deque
from itertools import combinations, product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'reference'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'bilingual', 'reference'))
import thermomagic_ref as t  # noqa: E402
import bilingual_ref as b  # noqa: E402

BOUND1 = 9   # energy bound of the single-qubit table
BOUND2 = 5   # energy bound of the two-qubit table (the Prolog default)


def energy(c):
    return t.energy(c)


# ---------- path sums: the omega rule ----------
def try_omega(ps, v):
    n, k, vs, phase, outs = ps
    if any(b.occurs_a(v, o) for o in outs):
        return None
    vt = [(c, m) for c, m in phase if v in m]
    lin = [(c, m) for c, m in vt if m == (v,)]
    rest4 = [(c, m) for c, m in vt if m != (v,)]
    if len(lin) != 1 or lin[0][0] not in (2, 6) or any(c != 4 for c, _ in rest4):
        return None
    q = b.anorm([b.mremove(m, v) for _, m in rest4])
    rest = [(c, m) for c, m in phase if v not in m]
    if lin[0][0] == 2:
        add = b.padd([(1, ())], b.pscale(6, b.arith(q)))
    else:
        add = b.padd([(7, ())], b.pscale(2, b.arith(q)))
    return ('omega', v), (n, k - 1, [x for x in vs if x != v], b.padd(rest, add), outs)


def step_full(ps):
    r = b.ps_step(ps)
    if r:
        return r
    for v in ps[2]:
        r = try_omega(ps, v)
        if r:
            return r
    return None


def reduce_full(ps):
    rules = []
    m0 = b.ps_matrix(ps)
    while True:
        r = step_full(ps)
        if r is None:
            return rules, ps
        assert b.ps_matrix(r[1]) == m0, r
        rules.append(r[0])
        ps = r[1]


# ---------- exact optimal tables (Dijkstra over exact matrices) ----------
def gates(n):
    gs = []
    for q in range(n):
        gs += [('h', q), ('x', q)] + [('rz', q, k) for k in range(1, 8)]
    for c in range(n):
        for tt in range(n):
            if c != tt:
                gs.append(('cx', c, tt))
    return gs


def gcost(g):
    return 4 if g[0] == 'rz' and g[2] % 2 else 1


def key(u):
    return tuple(tuple(col) for col in u)


def build(n, emax):
    G = gates(n)
    start = t.unitary((n, []))
    k0 = key(start)
    best = {k0: (0, [])}
    mats = {k0: start}
    pq = [(0, 0, k0, [])]
    cnt = 0
    while pq:
        e, _, k, gs = heapq.heappop(pq)
        if best[k][0] < e:
            continue
        u = mats[k]
        for g in G:
            e2 = e + gcost(g)
            if e2 > emax:
                continue
            u2 = [t.apply_gate(col, g) for col in u]
            k2 = key(u2)
            if k2 not in best or best[k2][0] > e2:
                best[k2] = (e2, gs + [g])
                mats[k2] = u2
                cnt += 1
                heapq.heappush(pq, (e2, cnt, k2, gs + [g]))
    return best


_TABLES = {}


def table(n, emax):
    if (n, emax) not in _TABLES:
        _TABLES[(n, emax)] = build(n, emax)
    return _TABLES[(n, emax)]


def phase_mul(u, p):
    return [[t.rmulw(e, p) for e in col] for col in u]


def mapg(g, f):
    w = len(t.wires(g))
    return (g[0],) + tuple(f[x] for x in g[1:1 + w]) + tuple(g[1 + w:])


# ---------- phase-aware single-qubit peephole ----------
def runs_of(n, gs):
    res = []
    for q in range(n):
        cur = []
        for i, g in enumerate(gs):
            w = t.wires(g)
            if q in w:
                if len(w) == 1:
                    cur.append(i)
                elif cur:
                    res.append((q, cur))
                    cur = []
        if cur:
            res.append((q, cur))
    return res


INF = 10 ** 9


def options(u, run):
    db = table(1, BOUND1)
    costs, circs = [], []
    for p in range(8):
        k = key(phase_mul(u, p))
        if k in db:
            costs.append(db[k][0])
            circs.append(db[k][1])
        else:
            costs.append(INF)
            circs.append(None)
    if run is not None:
        e0 = t.energy((1, run))
        if costs[0] > e0:
            costs[0], circs[0] = e0, run
    return costs, circs


def peephole1(c):
    n, gs = t.norm(c)
    items = []
    for q, idx in runs_of(n, gs):
        run = [mapg(gs[i], {q: 0}) for i in idx]
        costs, circs = options(t.unitary((1, run)), run)
        items.append((q, idx, costs, circs, t.energy((1, run))))
    costs, circs = options(t.unitary((1, [])), None)
    items.append((0, None, costs, circs, 0))
    dp = [(0, (0, []))]
    for it in items:
        nd = []
        for s, (cst, ch) in dp:
            for p in range(8):
                if it[2][p] >= INF:
                    continue
                s2, c2 = (s + p) % 8, cst + it[2][p]
                pos = next((i for i, (x, _) in enumerate(nd) if x == s2), None)
                if pos is None:
                    nd.append((s2, (c2, ch + [p])))
                elif nd[pos][1][0] > c2:
                    nd[pos] = (s2, (c2, ch + [p]))
        dp = nd
    best, choice = dict(dp)[0]
    if best >= sum(it[4] for it in items):
        return None
    repl, drop, tail = {}, set(), []
    for (q, idx, _, ci, _), p in zip(items, choice):
        new = [mapg(g, {0: q}) for g in ci[p]]
        if idx is None:
            tail = new
        else:
            drop |= set(idx)
            repl[idx[0]] = new
    out = []
    for i, g in enumerate(gs):
        if i in repl:
            out += repl[i]
        if i not in drop:
            out.append(g)
    return (n, out + tail)


# ---------- two-qubit window peephole ----------
def blocks2(n, gs):
    res = []
    for a in range(n):
        for bq in range(a + 1, n):
            cur = []
            for i, g in enumerate(gs):
                w = set(t.wires(g))
                if not w & {a, bq}:
                    continue
                if w <= {a, bq}:
                    cur.append(i)
                elif cur:
                    res.append((a, bq, cur))
                    cur = []
            if cur:
                res.append((a, bq, cur))
    return res


def commute(g1, g2):
    """Do two gates commute by one of these exact rules?"""
    w1, w2 = t.wires(g1), t.wires(g2)
    if not set(w1) & set(w2):
        return True
    if g1[0] == 'rz' and g2[0] == 'rz':
        return True
    for a, c in ((g1, g2), (g2, g1)):
        if a[0] == 'cx' and c[0] == 'cx':
            if (a[1] == c[1] and a[2] != c[2]) or (a[2] == c[2] and a[1] != c[1]):
                return a[1] != c[2] and a[2] != c[1]
        if a[0] == 'cx' and c[0] == 'rz' and c[1] == a[1]:
            return True
        if a[0] == 'cx' and c[0] == 'x' and c[1] == a[2]:
            return True
    return False


def moves(gs):
    """Orders made by moving one gate as far right, or left, as it commutes."""
    out = []
    for i in range(len(gs)):
        j = i
        while j + 1 < len(gs) and commute(gs[i], gs[j + 1]):
            j += 1
        if j > i:
            out.append(gs[:i] + gs[i + 1:j + 1] + [gs[i]] + gs[j + 1:])
        j = i
        while j - 1 >= 0 and commute(gs[i], gs[j - 1]):
            j -= 1
        if j < i:
            out.append(gs[:j] + [gs[i]] + gs[j:i] + gs[i + 1:])
    return out


def peephole2(c):
    n, gs = t.norm(c)
    r = peephole2_order(n, gs)
    if r is not None:
        return r
    for order in moves(gs):
        r = peephole2_order(n, order)
        if r is not None:
            return r
    return None


def peephole2_order(n, gs):
    db = table(2, BOUND2)
    for a, bq, idx in blocks2(n, gs):
        blk = [mapg(gs[i], {a: 0, bq: 1}) for i in idx]
        k = key(t.unitary((2, blk)))
        if k in db and db[k][0] < t.energy((2, blk)):
            rep = [mapg(g, {0: a, 1: bq}) for g in db[k][1]]
            drop, out = set(idx), []
            for i, g in enumerate(gs):
                if i == idx[0]:
                    out += rep
                if i not in drop:
                    out.append(g)
            return (n, out)
    return None


# ---------- resynthesis of classical circuits ----------
def to_parity(phase):
    acc = {}
    for c, m in phase:
        d = len(m)
        if d == 0:
            acc[()] = (acc.get((), 0) + c) % 8
            continue
        f = 2 ** (d - 1)
        if c % f:
            return None
        a = c // f
        for r in range(1, d + 1):
            for s in combinations(m, r):
                acc[s] = (acc.get(s, 0) + (a if r % 2 else -a)) % 8
    const = acc.pop((), 0)
    terms = {}
    for s, c in acc.items():
        if c:
            mask = sum(1 << q for q in s)
            terms[mask] = c
    return const, terms


def pcost(d, avail):
    return sum((4 if a % 2 else 1) + (0 if m in avail else 2 * (bin(m).count('1') - 1))
               for m, a in d.items() if a % 8)


def relations(n):
    masks = range(1, 1 << n)
    r4, r2 = [], []
    for A in masks:
        for B in masks:
            if A < B:
                r4.append([(A, 4), (B, 4), (A ^ B, 4)])
    for A in masks:
        for B in masks:
            for C in masks:
                if A < B < C and len({A, B, C, A ^ B, A ^ C, B ^ C, A ^ B ^ C}) == 7:
                    r2.append([(A, 2), (B, 2), (C, 2), (A ^ B, 6), (A ^ C, 6), (B ^ C, 6), (A ^ B ^ C, 2)])
                    r2.append([(A, 6), (B, 6), (C, 6), (A ^ B, 2), (A ^ C, 2), (B ^ C, 2), (A ^ B ^ C, 6)])
    return r4, r2


def apply_rel(d, r):
    d2 = dict(d)
    for m, a in r:
        d2[m] = (d2.get(m, 0) + a) % 8
    return d2


def improve_parity(terms, n, avail):
    d = dict(terms)
    r4, r2 = relations(n)
    while True:
        best, bd = pcost(d, avail), None
        for r in r4 + r2:
            d2 = apply_rel(d, r)
            if pcost(d2, avail) < best:
                best, bd = pcost(d2, avail), d2
        if bd is None:
            for r in r4:
                d1 = apply_rel(d, r)
                for rr in r4:
                    d2 = apply_rel(d1, rr)
                    if pcost(d2, avail) < best:
                        best, bd = pcost(d2, avail), d2
        if bd is None:
            break
        d = bd
    return [(m, a) for m, a in sorted(d.items()) if a % 8]


_LIN = {}


def lin_table(n):
    if n not in _LIN:
        start = tuple(1 << q for q in range(n))
        tab = {start: []}
        dq = deque([start])
        while dq:
            m = dq.popleft()
            for c in range(n):
                for tt in range(n):
                    if c == tt:
                        continue
                    m2 = list(m)
                    m2[tt] ^= m[c]
                    m2 = tuple(m2)
                    if m2 not in tab:
                        tab[m2] = tab[m] + [('cx', c, tt)]
                        dq.append(m2)
        _LIN[n] = tab
    return _LIN[n]


def shortest_lins(n, rows, cap=32):
    """All shortest CNOT circuits for the linear map (up to cap), by walking back from it."""
    tab = lin_table(n)
    out = []

    def back(m, suffix):
        if len(out) >= cap:
            return
        d = len(tab[m])
        if d == 0:
            out.append(suffix)
            return
        for c in range(n):
            for tt in range(n):
                if c == tt:
                    continue
                p = list(m)
                p[tt] ^= m[c]
                p = tuple(p)
                if len(tab[p]) == d - 1:
                    back(p, [('cx', c, tt)] + suffix)
    back(tuple(rows), [])
    return out


def affine_rows(outs):
    rows, bits = [], []
    for o in outs:
        mask = bit = 0
        for m in o:
            if len(m) == 0:
                bit ^= 1
            elif len(m) == 1:
                mask |= 1 << m[0]
            else:
                return None
        rows.append(mask)
        bits.append(bit)
    return rows, bits


def gadget(mask, k, n):
    s = [q for q in range(n) if mask >> q & 1]
    p = [('cx', q, s[0]) for q in s[1:]]
    return p + [('rz', s[0], k)] + list(reversed(p))


def build_candidate(n, lin, terms, const, bits, j, a):
    pend = list(terms)
    cur = [1 << q for q in range(n)]
    cb = [0] * n
    c0 = const
    gs = []

    def emit():
        nonlocal c0
        for q in range(n):
            hit = next((i for i, (m, _) in enumerate(pend) if m == cur[q]), None)
            if hit is not None:
                k = pend.pop(hit)[1]
                if cb[q]:
                    gs.append(('rz', q, (-k) % 8))
                    c0 = (c0 + k) % 8
                else:
                    gs.append(('rz', q, k))
    for st in range(len(lin) + 1):
        emit()
        if st == j and a:
            for q in range(n):
                if a >> q & 1:
                    gs.append(('x', q))
                    cb[q] ^= 1
            emit()
        if st < len(lin):
            g = lin[st]
            gs.append(g)
            cur[g[2]] ^= cur[g[1]]
            cb[g[2]] ^= cb[g[1]]
    pre = []
    for m, k in pend:
        pre += gadget(m, k, n)
    gs = pre + gs + [('x', q) for q in range(n) if bits[q] ^ cb[q]]
    if c0:
        gs += [('rz', 0, c0), ('x', 0), ('rz', 0, c0), ('x', 0)]
    c = t.simplify((n, gs))[1]
    if c0:
        # a global phase is cheaper to absorb into single-qubit runs than as a gadget
        while True:
            r = peephole1(c)
            if r is None:
                break
            c = t.simplify(r)[1]
    return c


def resynth(c):
    """A classical circuit (no paths left), rebuilt: optimal CNOTs, phases where their
    parities appear, X gates at the best place.  None if not classical or not affine."""
    n = c[0]
    if n > 4:
        return None
    r = b.to_classical(c)
    if r is None:
        return None
    outs, phase = r
    ab = affine_rows(outs)
    pf = to_parity(phase)
    if ab is None or pf is None:
        return None
    rows, bits = ab
    const, terms = pf
    best = None
    for lin in shortest_lins(n, rows):
        cur = [1 << q for q in range(n)]
        avail = set(cur)
        for g in lin:
            cur[g[2]] ^= cur[g[1]]
            avail |= set(cur)
        ts = improve_parity(terms, n, avail)
        for j in range(len(lin) + 1):
            for a in range(2 ** n):
                cand = build_candidate(n, lin, ts, const, bits, j, a)
                if best is None or energy(cand) < energy(best):
                    best = cand
    return best


# ---------- classical regions between Hadamards ----------
def disjoint(a, b2):
    return not set(t.wires(a)) & set(t.wires(b2))


def push_h(gs, left):
    gs = list(gs)
    changed = True
    while changed:
        changed = False
        rng = range(1, len(gs)) if left else range(len(gs) - 2, -1, -1)
        for i in rng:
            j = i - 1 if left else i + 1
            if gs[i][0] == 'h' and gs[j][0] != 'h' and disjoint(gs[i], gs[j]):
                gs[i], gs[j] = gs[j], gs[i]
                changed = True
    return gs


def pauli_left(gs):
    """A Pauli right after an H on its wire moves before it: [h,z] = [x,h], [h,x] = [z,h]."""
    gs = list(gs)
    changed = True
    while changed:
        changed = False
        for i in range(1, len(gs)):
            a, g = gs[i - 1], gs[i]
            if a[0] == 'h' and g[1] == a[1] and (g[0] == 'x' or (g[0] == 'rz' and g[2] == 4)):
                gs[i - 1] = ('rz', a[1], 4) if g[0] == 'x' else ('x', a[1])
                gs[i] = a
                changed = True
    return gs


def pauli_right(gs):
    """A Pauli right before an H on its wire moves after it: [x,h] = [h,z], [z,h] = [h,x]."""
    gs = list(gs)
    changed = True
    while changed:
        changed = False
        for i in range(len(gs) - 1):
            g, a = gs[i], gs[i + 1]
            if a[0] == 'h' and g[1] == a[1] and (g[0] == 'x' or (g[0] == 'rz' and g[2] == 4)):
                gs[i] = a
                gs[i + 1] = ('rz', a[1], 4) if g[0] == 'x' else ('x', a[1])
                changed = True
    return gs


def region(gs, i):
    closed, blk, rest = set(), [], []
    for g in gs[i:]:
        w = set(t.wires(g))
        if g[0] != 'h' and not w & closed:
            blk.append(g)
        else:
            rest.append(g)
            closed |= w
    return blk, rest


def region_resynth(c):
    n, gs = t.norm(c)
    e0, best = energy((n, gs)), None
    o3 = pauli_left(push_h(gs, False))
    o5 = pauli_right(push_h(gs, True))
    for order in (push_h(gs, True), push_h(gs, False), o3, push_h(o3, True), o5, push_h(o5, False)):
        for i in range(len(order)):
            blk, rest = region(order, i)
            if len(blk) < 2:
                continue
            r = resynth((n, blk))
            if r is None:
                continue
            cand = t.simplify((n, order[:i] + r[1] + rest))[1]
            if energy(cand) < e0 and (best is None or energy(cand) < energy(best)):
                best = cand
    return best


# ---------- the fixpoint ----------
def opt_step(c):
    """One improving pass, or None.  c is already simplified."""
    r = peephole1(c)
    if r is not None:
        return 'peephole1', r
    r = peephole2(c)
    if r is not None:
        return 'peephole2', r
    r = resynth(c)
    if r is not None and energy(r) < energy(c):
        return 'resynth', r
    r = region_resynth(c)
    if r is not None:
        return 'region', r
    return None


def optimise(c):
    c = t.norm(c)
    log = []
    while True:
        c = t.simplify(c)[1]
        r = opt_step(c)
        if r is None:
            return log, c
        assert t.equiv(c, r[1]), (c, r)
        log.append(r[0])
        c = r[1]


def bench(trials=30, seed=21, n=3, length=12):
    s = seed
    e = [0, 0, 0]
    tc = [0, 0, 0]
    gc = [0, 0, 0]
    for _ in range(trials):
        c, s = t.random_circuit(s, n, length)
        sc = t.simplify(c)[1]
        oc = optimise(c)[1]
        for i, x in enumerate((t.norm(c), sc, oc)):
            e[i] += energy(x)
            tc[i] += t.tcount(x)
            gc[i] += len(x[1])
    return e + tc + gc


def certify(n, maxlen, emax, gateset=None):
    """Every circuit up to maxlen gates: does the fixpoint reach the optimum energy
    known from an exact table of bound emax?  Returns (circuits, gaps, beyond_table)."""
    db = table(n, emax)
    G = gateset or gates(n)
    tot = gaps = unk = 0
    for ln in range(maxlen + 1):
        for gs in product(G, repeat=ln):
            c = (n, list(gs))
            tot += 1
            o = optimise(c)[1]
            k = key(t.unitary(c))
            if k not in db:
                unk += 1
            elif energy(o) > db[k][0]:
                gaps += 1
    return tot, gaps, unk
