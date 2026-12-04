"""Python reference model of thermomagic.

It mirrors the Prolog code step for step. It was used to compute the expected
outputs in tests/io_pairs.pl and the numbers in experiment_results.md, because
SWI-Prolog could not be installed where the package was written.

Run: python3 thermomagic_ref.py experiment
"""
import sys
from math import gcd

# ---------- exact ring Z[w]/sqrt2^k, w = e^(i pi/4) ----------
ZERO = (0, (0, 0, 0, 0))
ONE = (0, (1, 0, 0, 0))


def mulw(x):
    a, b, c, d = x
    return (-d, a, b, c)


def mulwk(x, k):
    for _ in range(k % 8):
        x = mulw(x)
    return x


def vadd(x, y):
    return tuple(p + q for p, q in zip(x, y))


def vneg(x):
    return tuple(-p for p in x)


def times_sqrt2(x):
    return vadd(mulw(x), vneg(mulwk(x, 3)))


def scale(x, n):
    for _ in range(n):
        x = times_sqrt2(x)
    return x


def canon(e):
    k, x = e
    if all(v == 0 for v in x):
        return ZERO
    if k > 0:
        y = times_sqrt2(x)
        if all(v % 2 == 0 for v in y):
            return canon((k - 1, tuple(v // 2 for v in y)))
    return (k, x)


def radd(e1, e2):
    k1, x1 = e1
    k2, x2 = e2
    k = max(k1, k2)
    return canon((k, vadd(scale(x1, k - k1), scale(x2, k - k2))))


def rneg(e):
    return (e[0], vneg(e[1]))


def rmulw(e, k):
    return canon((e[0], mulwk(e[1], k)))


def h_pair(a0, a1):
    s = radd(a0, a1)
    d = radd(a0, rneg(a1))
    return canon((s[0] + 1, s[1])), canon((d[0] + 1, d[1]))


# ---------- circuits ----------
ALIASES = {'t': 1, 's': 2, 'z': 4, 'sdg': 6, 'tdg': 7}


def norm_gate(g):
    n = g[0]
    if n in ALIASES:
        return ('rz', g[1], ALIASES[n])
    if n == 'cnot':
        return ('cx', g[1], g[2])
    if n == 'rz':
        return ('rz', g[1], g[2] % 8)
    return g


def norm(c):
    n, gs = c
    return (n, [norm_gate(g) for g in gs])


def wires(g):
    if g[0] == 'cx':
        return [g[1], g[2]]
    return [g[1]]


def apply_gate(state, g):
    st = list(state)
    if g[0] == 'rz':
        q, k = g[1], g[2]
        return [rmulw(a, k) if (i >> q) & 1 else a for i, a in enumerate(st)]
    if g[0] == 'x':
        q = g[1]
        return [st[i ^ (1 << q)] for i in range(len(st))]
    if g[0] == 'cx':
        c, t = g[1], g[2]
        return [st[i ^ (1 << t)] if (i >> c) & 1 else st[i] for i in range(len(st))]
    if g[0] == 'h':
        q = g[1]
        out = list(st)
        for i in range(len(st)):
            if not (i >> q) & 1:
                j = i | (1 << q)
                out[i], out[j] = h_pair(st[i], st[j])
        return out
    raise ValueError(g)


def unitary(c):
    n, gs = norm(c)
    cols = []
    for b in range(2 ** n):
        st = [ONE if i == b else ZERO for i in range(2 ** n)]
        for g in gs:
            st = apply_gate(st, g)
        cols.append(st)
    return cols


def equiv(c1, c2):
    return c1[0] == c2[0] and unitary(c1) == unitary(c2)


def tcount(c):
    return sum(1 for g in norm(c)[1] if g[0] == 'rz' and g[2] % 2 == 1)


def energy(c):
    return len(norm(c)[1]) + 3 * tcount(c)


# ---------- rewrites ----------
def next_on(gs, i, ws):
    for j in range(i + 1, len(gs)):
        if any(w in ws for w in wires(gs[j])):
            return j
    return None


def local_step(gs):
    for i, g in enumerate(gs):
        if g[0] == 'rz' and g[2] == 0:
            return 'drop_identity', gs[:i] + gs[i + 1:]
        if g[0] == 'rz':
            j = next_on(gs, i, [g[1]])
            if j is not None and gs[j][0] == 'rz' and gs[j][1] == g[1]:
                new = list(gs)
                new[i] = ('rz', g[1], (g[2] + gs[j][2]) % 8)
                del new[j]
                return 'fuse_phase', new
        if g[0] in ('h', 'x'):
            j = next_on(gs, i, [g[1]])
            if j is not None and gs[j] == g:
                new = [h for k, h in enumerate(gs) if k not in (i, j)]
                return 'cancel_' + g[0], new
        if g[0] == 'cx':
            j = next_on(gs, i, [g[1], g[2]])
            if j is not None and gs[j] == g:
                new = [h for k, h in enumerate(gs) if k not in (i, j)]
                return 'cancel_cx', new
    return None


def parities_before(gs, start, upto, n):
    par = {w: frozenset([w]) for w in range(n)}
    for k in range(start, upto):
        g = gs[k]
        if g[0] == 'cx':
            par[g[2]] = par[g[2]] ^ par[g[1]]
    return par


def merge_step(gs, n):
    for i, g in enumerate(gs):
        if g[0] != 'rz':
            continue
        start = i
        while start > 0 and gs[start - 1][0] in ('cx', 'rz'):
            start -= 1
        pi = parities_before(gs, start, i, n)[g[1]]
        par = parities_before(gs, start, i + 1, n)
        for j in range(i + 1, len(gs)):
            gj = gs[j]
            if gj[0] in ('h', 'x'):
                break
            if gj[0] == 'rz' and par[gj[1]] == pi:
                new = list(gs)
                new[i] = ('rz', g[1], (g[2] + gj[2]) % 8)
                del new[j]
                return 'merge_parity', new
            if gj[0] == 'cx':
                par[gj[2]] = par[gj[2]] ^ par[gj[1]]
    return None


def step(c):
    n, gs = c
    r = local_step(gs)
    if r is None:
        r = merge_step(gs, n)
    if r is None:
        return None
    return r[0], (n, r[1])


def simplify(c):
    c = norm(c)
    rules = []
    while True:
        r = step(c)
        if r is None:
            return rules, c
        rules.append(r[0])
        c = r[1]


def simplify_proved(c):
    c = norm(c)
    rules = []
    while True:
        r = step(c)
        if r is None:
            return rules, c
        assert equiv(c, r[1]), (c, r)
        rules.append(r[0])
        c = r[1]


# ---------- rendering ----------
LABEL = {0: 'I', 1: 'T', 2: 'S', 3: 'R3', 4: 'Z', 5: 'R5', 6: 'Sd', 7: 'Td'}


def cell(g, q):
    if q not in wires(g):
        return '----'
    if g[0] == 'h':
        lab = 'H'
    elif g[0] == 'x':
        lab = 'X'
    elif g[0] == 'rz':
        lab = LABEL[g[2]]
    else:
        lab = '*' if q == g[1] else '+'
    return '-' + lab + '-' * (3 - len(lab))


def render(c):
    n, gs = norm(c)
    return ['q%d: ' % q + ''.join(cell(g, q) for g in gs) for q in range(n)]


# ---------- compression and retrieval ----------
def lz78(s):
    seen = set()
    cur = ''
    count = 0
    for ch in s:
        cur += ch
        if cur not in seen:
            seen.add(cur)
            count += 1
            cur = ''
    if cur:
        count += 1
    return count


def ncd(x, y):
    cx, cy, cxy = lz78(x), lz78(y), lz78(x + y)
    num = cxy - min(cx, cy)
    den = max(cx, cy)
    if den == 0 or num == 0:
        return (0, 1)
    g = gcd(num, den)
    return (num // g, den // g)


def rank(query, contexts):
    keyed = []
    for idx, (name, text) in enumerate(contexts):
        keyed.append((ncd(query, text), idx, name))

    def less(a, b):
        (n1, d1), i1, _ = a
        (n2, d2), i2, _ = b
        return (n1 * d2, i1) < (n2 * d1, i2)

    import functools
    keyed.sort(key=functools.cmp_to_key(lambda a, b: -1 if less(a, b) else (1 if less(b, a) else 0)))
    return [k[2] for k in keyed]


def surface(c):
    toks = []
    for g in norm(c)[1]:
        if g[0] == 'cx':
            toks.append('cx%d%d' % (g[1], g[2]))
        elif g[0] == 'rz':
            toks.append('rz%d_%d' % (g[1], g[2]))
        else:
            toks.append('%s%d' % (g[0], g[1]))
    return ' '.join(toks)


def retrieve_exact(q, lib):
    return [name for name, c in lib if c[0] == q[0] and equiv(q, c)]


def retrieve_surface(q, lib):
    return rank(surface(q), [(name, surface(c)) for name, c in lib])[0]


def retrieve_normal_form(q, lib):
    sq = surface(simplify(q)[1])
    for name, c in lib:
        if surface(simplify(c)[1]) == sq:
            return name
    return retrieve_compressed(q, lib)


def retrieve_compressed(q, lib):
    sq = surface(simplify(q)[1])
    return rank(sq, [(name, surface(simplify(c)[1])) for name, c in lib])[0]


# ---------- deterministic generator (same LCG as Prolog) ----------
def lcg(s):
    return (s * 1103515245 + 12345) % 2147483648


def rand_below(s, n):
    s2 = lcg(s)
    return (s2 // 65536) % n, s2


def random_circuit(seed, n, length):
    gs = []
    s = seed
    for _ in range(length):
        kind, s = rand_below(s, 4)
        q, s = rand_below(s, n)
        if kind == 0:
            gs.append(('h', q))
        elif kind == 1:
            k, s = rand_below(s, 7)
            gs.append(('rz', q, k + 1))
        else:
            d, s = rand_below(s, n - 1)
            t = (q + d + 1) % n
            gs.append(('cx', q, t))
    return (n, gs), s


def disguise(c, seed, edits):
    n, gs = c
    gs = list(gs)
    s = seed
    for _ in range(edits):
        kind, s = rand_below(s, 3)
        pos, s = rand_below(s, len(gs) + 1)
        q, s = rand_below(s, n)
        if kind == 0:
            gs[pos:pos] = [('h', q), ('h', q)]
        elif kind == 1:
            a, s = rand_below(s, 7)
            gs[pos:pos] = [('rz', q, a + 1), ('rz', q, 8 - (a + 1))]
        else:
            d, s = rand_below(s, n - 1)
            t = (q + d + 1) % n
            gs[pos:pos] = [('cx', q, t), ('cx', q, t)]
    return (n, gs), s


def experiment(lib_size=12, queries=60, seed=7, n=2, length=6, edits=3):
    lib = []
    s = seed
    for i in range(lib_size):
        c, s = random_circuit(s, n, length)
        lib.append(('c%d' % i, c))
    hits = {'surface': 0, 'compressed': 0, 'normal_form': 0, 'exact': 0}
    for _ in range(queries):
        idx, s = rand_below(s, lib_size)
        target_name, target = lib[idx]
        q, s = disguise(target, s, edits)
        if retrieve_surface(q, lib) == target_name:
            hits['surface'] += 1
        if retrieve_compressed(q, lib) == target_name:
            hits['compressed'] += 1
        if retrieve_normal_form(q, lib) == target_name:
            hits['normal_form'] += 1
        if target_name in retrieve_exact(q, lib):
            hits['exact'] += 1
    return hits


def tcount_benchmark(trials=40, seed=11, n=3, length=14):
    s = seed
    before = after = 0
    for _ in range(trials):
        gs = []
        for _ in range(length):
            kind, s = rand_below(s, 2)
            q, s = rand_below(s, n)
            if kind == 0:
                k, s = rand_below(s, 7)
                gs.append(('rz', q, k + 1))
            else:
                d, s = rand_below(s, n - 1)
                gs.append(('cx', q, (q + d + 1) % n))
        c = (n, gs)
        before += tcount(c)
        after += tcount(simplify_proved(c)[1])
    return before, after


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'experiment':
        print(experiment())
        print(tcount_benchmark())
