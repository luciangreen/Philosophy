"""Searches for remaining gaps: circuits where the fixpoint does not reach the optimum energy
known from an exact table.  Run: python3 certify_run.py  (several minutes; uses BOUND2 = 7)."""
import os, pickle, random, sys
import fixpoint_ref as f
HERE = os.path.dirname(os.path.abspath(__file__))
f.BOUND2 = 7
CACHE = os.environ.get('DBCACHE', HERE)


def db(n, emax):
    fn = os.path.join(CACHE, 'db_%d_%d.pkl' % (n, emax))
    if os.path.exists(fn):
        return pickle.load(open(fn, 'rb'))
    return f.table(n, emax)


def run(n, cases, emax, label):
    d = db(n, emax)
    gaps = unk = tot = 0
    for gs in cases:
        c = (n, list(gs)); tot += 1
        o = f.optimise(c)[1]
        k = f.key(f.t.unitary(c))
        if k not in d:
            unk += 1
        elif f.energy(o) > d[k][0]:
            gaps += 1
            print('GAP', gs, o[1], d[k][1], flush=True)
    print(label, 'circuits', tot, 'gaps', gaps, 'beyond_table', unk, flush=True)


def exhaustive(n, L):
    G = f.gates(n)
    for ln in range(L + 1):
        for gs in f.product(G, repeat=ln):
            yield gs


def sample(n, L, N, seed):
    G = f.gates(n); r = random.Random(seed)
    for _ in range(N):
        yield [r.choice(G) for _ in range(L)]


if __name__ == '__main__':
    run(1, exhaustive(1, 5), 9, 'exhaustive n=1 L<=5 E<=9')
    run(2, exhaustive(2, 3), 7, 'exhaustive n=2 L<=3 E<=7')
    run(3, exhaustive(3, 2), 6, 'exhaustive n=3 L<=2 E<=6')
    for L, N, seed in [(5, 3000, 5), (6, 2000, 6)]:
        run(2, sample(2, L, N, seed), 7, 'sample n=2 L=%d seed %d E<=7' % (L, seed))
    for L, N, seed in [(3, 1500, 1), (4, 1500, 3), (5, 1500, 7), (6, 1000, 11)]:
        run(3, sample(3, L, N, seed), 6, 'sample n=3 L=%d seed %d E<=6' % (L, seed))
