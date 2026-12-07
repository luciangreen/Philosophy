"""Python reference model of thermomagic/bilingual, step for step with the Prolog.

Quantum circuit  <->  path sum (a classical sum over paths)  <->  classical programs.

Monomial: sorted tuple of variable ids (qubit q is variable q; path variables are N, N+1, ...).
Order of monomials: (length, tuple) -- the Prolog uses keys k(Len, Mono) and keysort.
Z8 polynomial: list of (coef 1..7, mono), sorted by mono order, one entry per mono.
ANF (XOR of monomials): list of monos, sorted, each at most once.
Path sum: (N, K, Vars, Phase, Outs) meaning
    U|x> = (1/sqrt2^K) * sum over Vars of w^Phase(x,v) |Outs(x,v)>.
"""
import os
import sys
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'reference'))
import thermomagic_ref as t  # noqa: E402


def mkey(m):
    return (len(m), tuple(m))


# ---------- Z8 polynomials ----------
def pnorm(terms):
    acc = {}
    for c, m in terms:
        m = tuple(m)
        acc[m] = (acc.get(m, 0) + c) % 8
    return sorted([(c, m) for m, c in acc.items() if c != 0], key=lambda cm: mkey(cm[1]))


def padd(p, q):
    return pnorm(list(p) + list(q))


def pscale(k, p):
    return pnorm([(k * c, m) for c, m in p])


def munion(a, b):
    return tuple(sorted(set(a) | set(b)))


def pmul(p, q):
    return pnorm([(c1 * c2, munion(m1, m2)) for c1, m1 in p for c2, m2 in q])


# ---------- ANF ----------
def anorm(ms):
    cnt = {}
    for m in ms:
        m = tuple(m)
        cnt[m] = cnt.get(m, 0) ^ 1
    return sorted([m for m, b in cnt.items() if b], key=mkey)


def axor(a, b):
    return anorm(list(a) + list(b))


def amul(a, b):
    return anorm([munion(m1, m2) for m1 in a for m2 in b])


def arith(a):
    """ANF -> Z8 polynomial with the same 0/1 values: x xor y = x + y - 2xy."""
    acc = []
    for m in a:
        mp = [(1, m)]
        acc = padd(padd(acc, mp), pscale(6, pmul(acc, mp)))  # -2 = 6 mod 8
    return acc


def occurs_p(v, p):
    return any(v in m for _, m in p)


def occurs_a(v, a):
    return any(v in m for m in a)


def mremove(m, v):
    return tuple(x for x in m if x != v)


def subst_p(p, u, r_arith):
    out = []
    for c, m in p:
        if u in m:
            out = padd(out, pscale(c, pmul([(1, mremove(m, u))], r_arith)))
        else:
            out = padd(out, [(c, m)])
    return out


def subst_a(a, u, r):
    out = []
    for m in a:
        if u in m:
            out = axor(out, amul([mremove(m, u)], r))
        else:
            out = axor(out, [m])
    return out


# ---------- circuit -> path sum ----------
def pathsum(c):
    n, gs = t.norm(c)
    outs = [[(q,)] for q in range(n)]
    phase, vs, k, nxt = [], [], 0, n
    for g in gs:
        if g[0] == 'x':
            outs[g[1]] = axor(outs[g[1]], [()])
        elif g[0] == 'cx':
            outs[g[2]] = axor(outs[g[2]], outs[g[1]])
        elif g[0] == 'rz':
            phase = padd(phase, pscale(g[2], arith(outs[g[1]])))
        elif g[0] == 'h':
            v = nxt
            nxt += 1
            phase = padd(phase, pscale(4, pmul(arith(outs[g[1]]), [(1, (v,))])))
            outs[g[1]] = [(v,)]
            vs.append(v)
            k += 1
    return (n, k, vs, phase, outs)


# ---------- evaluating a path sum classically ----------
def mval(m, env):
    return all(env[x] for x in m)


def peval(p, env):
    return sum(c for c, m in p if mval(m, env)) % 8


def aeval(a, env):
    return sum(1 for m in a if mval(m, env)) % 2


def wpow(p):
    num = [0, 0, 0, 0]
    num[p % 4] = 1 if p < 4 else -1
    return num


def finish(k, num):
    if k < 0:
        return t.canon((0, t.scale(tuple(num), -k)))
    return t.canon((k, tuple(num)))


def ps_column(ps, b):
    n, k, vs, phase, outs = ps
    nums = [[0, 0, 0, 0] for _ in range(2 ** n)]
    for bits in product([0, 1], repeat=len(vs)):
        env = {q: (b >> q) & 1 for q in range(n)}
        for v, x in zip(vs, bits):
            env[v] = x
        y = sum(aeval(o, env) << q for q, o in enumerate(outs))
        nums[y] = t.vadd(nums[y], wpow(peval(phase, env)))
    return [finish(k, tuple(x)) for x in nums]


def ps_matrix(ps):
    return [ps_column(ps, b) for b in range(2 ** ps[0])]


def ps_amplitude(ps, x, y):
    return ps_column(ps, x)[y]


def agrees(c, ps):
    return t.unitary(c) == ps_matrix(ps)


# ---------- reducing a path sum (optimisation in the classical language) ----------
def try_var(ps, v):
    n, k, vs, phase, outs = ps
    if any(occurs_a(v, o) for o in outs):
        return None
    vterms = [(c, m) for c, m in phase if v in m]
    if not vterms:
        return ('elim', v), (n, k - 2, [x for x in vs if x != v], phase, outs)
    if any(c != 4 for c, _ in vterms):
        return None
    q = anorm([mremove(m, v) for _, m in vterms])
    for u in vs:
        if u == v or (u,) not in q:
            continue
        if sum(1 for m in q if u in m) != 1:
            continue
        r = [m for m in q if m != (u,)]
        rest = [(c, m) for c, m in phase if v not in m]
        phase2 = subst_p(rest, u, arith(r))
        outs2 = [subst_a(o, u, r) for o in outs]
        return ('hh', v, u), (n, k - 2, [x for x in vs if x not in (u, v)], phase2, outs2)
    return None


def ps_step(ps):
    for v in ps[2]:
        r = try_var(ps, v)
        if r is not None:
            return r
    return None


def reduce_ps(ps):
    rules = []
    while True:
        r = ps_step(ps)
        if r is None:
            return rules, ps
        rules.append(r[0])
        ps = r[1]


def reduce_proved(ps):
    rules = []
    m0 = ps_matrix(ps)
    while True:
        r = ps_step(ps)
        if r is None:
            return rules, ps
        assert ps_matrix(r[1]) == m0, r
        rules.append(r[0])
        ps = r[1]


# ---------- translations ----------
def to_classical(c):
    """A quantum circuit that is really classical: reduced path sum with no path variables."""
    _, ps = reduce_ps(pathsum(c))
    n, k, vs, phase, outs = ps
    if vs or k != 0:
        return None
    return outs, phase


TOFFOLI = lambda a, b, tt: [('h', tt), ('cx', b, tt), ('tdg', tt), ('cx', a, tt), ('t', tt),
                            ('cx', b, tt), ('tdg', tt), ('cx', a, tt), ('t', b), ('t', tt),
                            ('h', tt), ('cx', a, b), ('t', a), ('tdg', b), ('cx', a, b)]


def expand_rev(c):
    n, gs = c
    out = []
    for g in gs:
        if g[0] == 'ccx':
            out += TOFFOLI(g[1], g[2], g[3])
        else:
            out.append(g)
    return (n, out)


def rev_run(c, x):
    """Run a reversible classical circuit (x, cx, ccx) on input bits x."""
    n, gs = c
    for g in gs:
        if g[0] == 'x':
            x ^= 1 << g[1]
        elif g[0] in ('cx', 'cnot'):
            if (x >> g[1]) & 1:
                x ^= 1 << g[2]
        elif g[0] == 'ccx':
            if (x >> g[1]) & 1 and (x >> g[2]) & 1:
                x ^= 1 << g[3]
    return x


def anf_table(outs, n):
    res = []
    for x in range(2 ** n):
        env = {q: (x >> q) & 1 for q in range(n)}
        res.append(sum(aeval(o, env) << q for q, o in enumerate(outs)))
    return res


# ---------- probabilities: quantum vs classical shadow ----------
def nmul(a, b):
    r = [0, 0, 0, 0]
    for i in range(4):
        for j in range(4):
            x = a[i] * b[j]
            p = i + j
            if p >= 4:
                r[p - 4] -= x
            else:
                r[p] += x
    return r


def nconj(a):
    return [a[0], -a[3], -a[2], -a[1]]


def gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def qprob(e):
    """|amplitude|^2 as q(A,B,D) meaning (A + B*sqrt2)/D, in lowest terms."""
    k, num = e
    p = nmul(list(num), nconj(list(num)))
    assert p[2] == 0 and p[1] == -p[3], p
    a, b, d = p[0], p[1], 2 ** k
    g = gcd(gcd(a, b), d)
    return (a // g, b // g, d // g)


def shadow_prob(c, x, y):
    """Probability of y in the classical shadow: every H is a fair coin, phases are invisible."""
    n, k, vs, phase, outs = pathsum(c)
    hits = 0
    for bits in product([0, 1], repeat=len(vs)):
        env = {q: (x >> q) & 1 for q in range(n)}
        for v, b in zip(vs, bits):
            env[v] = b
        if sum(aeval(o, env) << q for q, o in enumerate(outs)) == y:
            hits += 1
    d = 2 ** len(vs)
    g = gcd(hits, d)
    return (hits // g, d // g)


def prob_rows(c, x):
    n = c[0]
    ps = pathsum(c)
    col = ps_column(ps, x)
    return [(y, qprob(col[y]), shadow_prob(c, x, y)) for y in range(2 ** n)]


def interferes(c, x):
    """True when some output's quantum probability differs from its classical-shadow one."""
    for y, (a, b, d), (h, dd) in prob_rows(c, x):
        if not (b == 0 and a * dd == h * d):
            return True
    return False


# ---------- simultaneous translation during optimisation ----------
def lockstep(c):
    c = t.norm(c)
    frames = [('start', c)]
    cur = c
    while True:
        r = t.step(cur)
        if r is None:
            break
        frames.append(r)
        cur = r[1]
    rows = []
    for rule, fc in frames:
        ps = pathsum(fc)
        _, red = reduce_ps(ps)
        agree = t.unitary(fc) == ps_matrix(red)
        rows.append((rule, len(fc[1]), t.tcount(fc), len(ps[2]), len(red[2]), agree))
    return rows


def classical_cost(c):
    """Paths a classical simulation must add up: before and after reduction (2^vars)."""
    ps = pathsum(c)
    _, red = reduce_ps(ps)
    return 2 ** len(ps[2]), 2 ** len(red[2])


def bench(trials=30, seed=21, n=3, length=12):
    """Random circuits: total H-paths before/after path-sum reduction, after thermomagic
    simplification then reduction, T-count before/after, and how many became classical."""
    s = seed
    tot = [0, 0, 0, 0, 0, 0]
    for _ in range(trials):
        c, s = t.random_circuit(s, n, length)
        ps = pathsum(c)
        _, red = reduce_ps(ps)
        _, sc = t.simplify(c)
        _, red2 = reduce_ps(pathsum(sc))
        tot[0] += len(ps[2])
        tot[1] += len(red[2])
        tot[2] += len(red2[2])
        tot[3] += t.tcount(c)
        tot[4] += t.tcount(sc)
        tot[5] += 1 if (not red2[2] and red2[1] == 0) else 0
    return tuple(tot)


def adder_bench():
    """Reversible classical programs -> quantum (Toffoli = 7 T) -> back to classical."""
    progs = [
        (3, [('ccx', 0, 1, 2)]),
        (3, [('ccx', 0, 1, 2), ('ccx', 0, 1, 2)]),
        (4, [('ccx', 0, 1, 3), ('cx', 0, 1), ('ccx', 1, 2, 3), ('cx', 1, 2), ('cx', 0, 1)]),
        (3, [('x', 0), ('ccx', 0, 1, 2), ('x', 0)]),
        (4, [('ccx', 0, 1, 2), ('ccx', 1, 2, 3), ('ccx', 0, 1, 2)]),
    ]
    ok = 0
    for p in progs:
        qc = expand_rev(p)
        r = to_classical(qc)
        if r is not None and not r[1] and anf_table(r[0], p[0]) == [rev_run(p, x) for x in range(2 ** p[0])]:
            ok += 1
    return ok, len(progs)


if __name__ == '__main__':
    print(pathsum((1, [('h', 0), ('h', 0)])))
    print(reduce_proved(pathsum((1, [('h', 0), ('h', 0)]))))
    tof = expand_rev((3, [('ccx', 0, 1, 2)]))
    print('toffoli exact:', t.unitary(tof) == t.unitary((3, [])) or None,
          [rev_run((3, [('ccx', 0, 1, 2)]), x) for x in range(8)])
    print(to_classical(tof))
    print(adder_bench())
    print(lockstep((2, [('h', 1), ('t', 1), ('h', 1), ('h', 1), ('tdg', 1), ('h', 1)])))
    print(bench())
    print(prob_rows((1, [('h', 0), ('h', 0)]), 0), interferes((1, [('h', 0), ('h', 0)]), 0))


# ---------- text (mirrors poly.pl / pathsum.pl / translate.pl) ----------
def var_text(n, v):
    return ('x%d' if v < n else 'v%d') % v


def mono_text(n, m):
    return '1' if not m else '*'.join(var_text(n, v) for v in m)


def poly_text(n, p):
    return '0' if not p else ' + '.join('%d*%s' % (c, mono_text(n, m)) for c, m in p)


def anf_text(n, a):
    return '0' if not a else '^'.join(mono_text(n, m) for m in a)


def ps_text(ps):
    n, k, vs, phase, outs = ps
    parts = []
    if vs:
        parts.append('sum(%s)' % ','.join(var_text(n, v) for v in vs))
    if k != 0:
        parts.append('sqrt2^(%d)' % (-k))
    if phase:
        parts.append('w^(%s)' % poly_text(n, phase))
    parts.append('|%s>' % ', '.join(anf_text(n, o) for o in outs))
    return ' '.join(parts)


def classical_text(c):
    r = to_classical(c)
    if r is None:
        return None
    outs, phase = r
    n = c[0]
    lines = ['y%d = %s' % (q, anf_text(n, a)) for q, a in enumerate(outs)]
    if phase:
        lines.append('phase = %s' % poly_text(n, phase))
    return '; '.join(lines)


def rev_table(c):
    return [rev_run(c, x) for x in range(2 ** c[0])]


def round_trip(rev):
    r = to_classical(expand_rev(rev))
    return r is not None and r[1] == [] and anf_table(r[0], rev[0]) == rev_table(rev)


GATES1 = [('h', 0), ('x', 0), ('rz', 0, 1), ('rz', 0, 2), ('rz', 0, 7)]
GATES2 = [('h', 0), ('h', 1), ('x', 0), ('x', 1), ('rz', 0, 1), ('rz', 1, 1), ('rz', 0, 2),
          ('cx', 0, 1), ('cx', 1, 0)]


def bi_check(c):
    ps = pathsum(c)
    if not agrees(c, ps):
        return False
    try:
        _, f = reduce_proved(ps)
    except AssertionError:
        return False
    return t.unitary(c) == ps_matrix(f)


def prove_bilingual():
    cs = []
    for n, gates, mx in [(1, GATES1, 5), (2, GATES2, 3)]:
        for L in range(mx + 1):
            for gs in product(gates, repeat=L):
                cs.append((n, list(gs)))
    return sum(1 for c in cs if bi_check(c)), len(cs)
