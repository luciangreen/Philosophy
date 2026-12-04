"""Writes tests/io_pairs.pl and io_pairs.md: 200 queries with the outputs the reference model gives.

Run from this folder: python3 make_pairs.py
"""
import itertools
import os
import re
import thermomagic_ref as t

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


class Atom:
    def __init__(self, s):
        self.s = s


class Term:
    def __init__(self, f, args):
        self.f, self.args = f, args


def q(s):
    if re.fullmatch(r'[a-z][a-zA-Z0-9_]*', s):
        return s
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def pl(x):
    if isinstance(x, bool):
        return 'true' if x else 'false'
    if isinstance(x, int):
        return str(x)
    if isinstance(x, Atom):
        return q(x.s)
    if isinstance(x, Term):
        if x.f == '/' and len(x.args) == 2:
            return '%s/%s' % (pl(x.args[0]), pl(x.args[1]))
        return '%s(%s)' % (q(x.f), ','.join(pl(a) for a in x.args))
    if isinstance(x, list):
        return '[' + ','.join(pl(a) for a in x) + ']'
    raise TypeError(x)


def G(g):
    return Term(g[0], list(g[1:]))


def C(c):
    return Term('c', [c[0], [G(g) for g in c[1]]])


def E(e):
    return Term('e', [e[0], list(e[1])])


def F(fr):
    return Term('/', [fr[0], fr[1]])


def atoms(xs):
    return [Atom(x) for x in xs]


pairs = []


def add(cat, title, goal, expected):
    pairs.append((cat, title, goal, pl(expected)))


# ---------------- ring ----------------
ring_cases = [
    ((0, (1, 0, 0, 0)), (0, (1, 0, 0, 0))),
    ((0, (1, 0, 0, 0)), (0, (-1, 0, 0, 0))),
    ((0, (0, 1, 0, 0)), (0, (0, 0, 0, 1))),
    ((0, (0, 1, 0, 0)), (0, (0, 0, 0, -1))),
    ((1, (1, 0, 0, 0)), (1, (1, 0, 0, 0))),
    ((1, (1, 0, 0, 0)), (0, (1, 0, 0, 0))),
    ((2, (1, 0, 0, 0)), (2, (1, 0, 0, 0))),
    ((1, (0, 1, 0, 0)), (1, (0, 0, 0, -1))),
    ((0, (2, 3, -1, 4)), (0, (-2, 1, 1, 0))),
    ((3, (1, 1, 1, 1)), (1, (0, 1, 0, 0))),
]
for a, b in ring_cases:
    add('ring/add', 'Exact sum of %s and %s' % (pl(E(a)), pl(E(b))),
        'radd(%s,%s,Out)' % (pl(E(a)), pl(E(b))), E(t.radd(a, b)))

for k, x in [(0, (1, 0, 0, 0)), (0, (0, 1, 0, -1)), (2, (2, 0, 0, 0)), (1, (0, 1, 0, -1)),
             (3, (2, 0, 0, 0)), (2, (0, 2, 0, -2)), (0, (0, 0, 0, 0)), (4, (4, 0, 0, 0))]:
    add('ring/canon', 'Canonical form of %s' % pl(E((k, x))),
        'canon(%s,Out)' % pl(E((k, x))), E(t.canon((k, x))))

for x in [(1, 0, 0, 0), (0, 1, 0, 0), (1, 2, 3, 4)]:
    add('ring/sqrt2', 'Numerator %s times sqrt 2' % pl(list(x)),
        'times_sqrt2(%s,Out)' % pl(list(x)), list(t.times_sqrt2(x)))

for a, b in [((0, (1, 0, 0, 0)), (0, (0, 0, 0, 0))), ((0, (1, 0, 0, 0)), (0, (1, 0, 0, 0))),
             ((1, (1, 0, 0, 0)), (1, (1, 0, 0, 0))), ((0, (0, 1, 0, 0)), (0, (1, 0, 0, 0)))]:
    b0, b1 = t.h_pair(a, b)
    add('ring/hadamard', 'Hadamard on amplitudes %s and %s' % (pl(E(a)), pl(E(b))),
        'h_pair(%s,%s,B0,B1), Out = [B0,B1]' % (pl(E(a)), pl(E(b))), [E(b0), E(b1)])

# ---------------- unitary ----------------
for c in [(1, [('h', 0)]), (1, [('t', 0)]), (1, [('x', 0)]), (2, [('cnot', 0, 1)]),
          (1, [('h', 0), ('t', 0), ('h', 0)])]:
    U = t.unitary(c)
    add('circuit/unitary', 'Exact matrix (columns) of %s' % pl(C(c)),
        'unitary(%s,Out)' % pl(C(c)), [[E(e) for e in col] for col in U])

# ---------------- equivalence ----------------
eq_cases = [
    ((1, [('h', 0), ('h', 0)]), (1, [])),
    ((1, [('t', 0), ('t', 0)]), (1, [('s', 0)])),
    ((1, [('s', 0), ('s', 0)]), (1, [('z', 0)])),
    ((1, [('t', 0)]), (1, [])),
    ((1, [('h', 0), ('z', 0), ('h', 0)]), (1, [('x', 0)])),
    ((1, [('h', 0), ('x', 0), ('h', 0)]), (1, [('z', 0)])),
    ((1, [('t', 0), ('tdg', 0)]), (1, [])),
    ((1, [('s', 0), ('sdg', 0)]), (1, [])),
    ((1, [('x', 0), ('z', 0)]), (1, [('z', 0), ('x', 0)])),
    ((1, [('x', 0), ('t', 0), ('x', 0)]), (1, [('tdg', 0)])),
    ((2, [('cnot', 0, 1), ('cnot', 0, 1)]), (2, [])),
    ((2, [('cnot', 0, 1), ('cnot', 1, 0), ('cnot', 0, 1)]), (2, [('cnot', 1, 0), ('cnot', 0, 1), ('cnot', 1, 0)])),
    ((2, [('h', 0), ('h', 1), ('cnot', 0, 1), ('h', 0), ('h', 1)]), (2, [('cnot', 1, 0)])),
    ((2, [('t', 0), ('cnot', 0, 1)]), (2, [('cnot', 0, 1), ('t', 0)])),
    ((2, [('t', 1), ('cnot', 0, 1)]), (2, [('cnot', 0, 1), ('t', 1)])),
    ((2, [('x', 0), ('cnot', 0, 1)]), (2, [('cnot', 0, 1), ('x', 0), ('x', 1)])),
    ((2, [('z', 1), ('cnot', 0, 1)]), (2, [('cnot', 0, 1), ('z', 0), ('z', 1)])),
    ((2, [('h', 0), ('cnot', 0, 1)]), (2, [('cnot', 0, 1), ('h', 0)])),
    ((3, [('cnot', 0, 1), ('cnot', 1, 2), ('cnot', 0, 1)]), (3, [('cnot', 1, 2), ('cnot', 0, 2)])),
    ((3, [('t', 2), ('h', 0), ('cnot', 0, 1)]), (3, [('h', 0), ('cnot', 0, 1), ('t', 2)])),
    ((1, [('rz', 0, 3), ('rz', 0, 5)]), (1, [])),
    ((1, [('rz', 0, 9)]), (1, [('t', 0)])),
    ((1, [('rz', 0, -1)]), (1, [('tdg', 0)])),
    ((2, [('t', 0)]), (1, [('t', 0)])),
    ((2, [('cnot', 1, 0), ('t', 0), ('cnot', 1, 0)]), (2, [('cnot', 0, 1), ('t', 0), ('cnot', 0, 1)])),
]
for a, b in eq_cases:
    add('circuit/equiv', 'Are %s and %s exactly equal?' % (pl(C(a)), pl(C(b))),
        '( equiv(%s,%s) -> Out = true ; Out = false )' % (pl(C(a)), pl(C(b))),
        Atom('true' if t.equiv(a, b) else 'false'))

# ---------------- magic and energy ----------------
me_cases = [
    (1, [('t', 0)]), (1, [('s', 0)]), (1, [('t', 0), ('t', 0)]), (1, [('rz', 0, 3), ('h', 0), ('rz', 0, 5)]),
    (2, [('t', 0), ('cnot', 0, 1), ('tdg', 1)]), (2, []), (3, [('h', 0), ('h', 1), ('h', 2)]),
    (2, [('rz', 1, 7), ('rz', 1, 6), ('rz', 1, 5), ('z', 0)]),
    (3, [('t', 0), ('t', 1), ('t', 2), ('cnot', 0, 1), ('cnot', 1, 2), ('tdg', 2)]),
    (1, [('rz', 0, 0), ('rz', 0, 8), ('rz', 0, 9)]),
]
for c in me_cases:
    add('magic/tcount', 'T-count (magic) of %s' % pl(C(c)), 'tcount(%s,Out)' % pl(C(c)), t.tcount(c))
    add('magic/energy', 'Energy (gates + 3 x T-count) of %s' % pl(C(c)), 'energy(%s,Out)' % pl(C(c)), t.energy(c))

# ---------------- simplification ----------------
hand = [
    (1, [('t', 0), ('t', 0)]),
    (1, [('h', 0), ('h', 0)]),
    (1, [('x', 0), ('t', 0), ('x', 0)]),
    (1, [('t', 0), ('h', 0), ('h', 0), ('tdg', 0)]),
    (1, [('rz', 0, 0)]),
    (1, [('t', 0), ('t', 0), ('t', 0), ('t', 0), ('t', 0), ('t', 0), ('t', 0), ('t', 0)]),
    (2, [('t', 1), ('cnot', 0, 1), ('cnot', 0, 1), ('t', 1)]),
    (2, [('cnot', 0, 1), ('t', 1), ('cnot', 1, 0), ('cnot', 0, 1), ('t', 0)]),
    (2, [('t', 0), ('cnot', 0, 1), ('t', 0)]),
    (2, [('t', 1), ('cnot', 0, 1), ('t', 1), ('cnot', 0, 1), ('t', 1)]),
    (2, [('cnot', 0, 1), ('t', 1), ('cnot', 1, 0), ('t', 0), ('cnot', 1, 0), ('cnot', 0, 1), ('t', 1)]),
    (2, [('h', 0), ('cnot', 0, 1), ('h', 1), ('h', 1), ('cnot', 0, 1), ('h', 0)]),
    (2, [('t', 0), ('cnot', 0, 1), ('h', 1), ('h', 1), ('cnot', 0, 1), ('t', 0)]),
    (2, [('cnot', 0, 1), ('t', 1), ('h', 0), ('cnot', 0, 1), ('tdg', 1)]),
    (3, [('cnot', 0, 2), ('cnot', 1, 2), ('t', 2), ('cnot', 1, 2), ('cnot', 0, 2)]),
    (3, [('cnot', 0, 2), ('t', 2), ('cnot', 1, 2), ('t', 2), ('cnot', 0, 2), ('t', 2), ('cnot', 1, 2), ('t', 2)]),
    (3, [('t', 0), ('t', 1), ('cnot', 0, 1), ('cnot', 1, 2), ('cnot', 0, 1), ('t', 1), ('cnot', 1, 2), ('t', 0)]),
    (3, [('h', 2), ('cnot', 1, 2), ('tdg', 2), ('cnot', 0, 2), ('t', 2), ('cnot', 1, 2), ('tdg', 2),
         ('cnot', 0, 2), ('t', 1), ('t', 2), ('h', 2), ('cnot', 0, 1), ('t', 0), ('tdg', 1), ('cnot', 0, 1)]),
    (2, [('x', 0), ('x', 0), ('x', 1), ('t', 1), ('x', 1)]),
    (2, [('rz', 0, 3), ('rz', 1, 5), ('cnot', 1, 0), ('rz', 0, 5), ('cnot', 1, 0), ('rz', 0, 3)]),
]
for c in hand:
    rules, fin = t.simplify_proved(c)
    add('rewrite/simplify', 'Proven simplification of %s' % pl(C(c)),
        'simplify_proved(%s,Rules,F), Out = r(Rules,F)' % pl(C(c)),
        Term('r', [atoms(rules), C(fin)]))

s = 2026
for i in range(30):
    n = 1 + (i % 3)
    length = 4 + (i % 9)
    c, s = t.random_circuit(s, max(n, 2), length)
    rules, fin = t.simplify_proved(c)
    add('rewrite/random', 'Proven simplification of random circuit %d' % (i + 1),
        'simplify_proved(%s,Rules,F), tcount(%s,T0), tcount(F,T1), Out = r(Rules,F,T0,T1)' % (pl(C(c)), pl(C(c))),
        Term('r', [atoms(rules), C(fin), t.tcount(c), t.tcount(fin)]))

# ---------------- drawing ----------------
draw = [
    (1, [('h', 0), ('t', 0), ('tdg', 0)]),
    (2, [('h', 0), ('cnot', 0, 1), ('t', 1)]),
    (2, [('cnot', 1, 0), ('s', 0), ('sdg', 1)]),
    (3, [('x', 0), ('cnot', 0, 2), ('rz', 1, 3), ('z', 2), ('rz', 0, 5)]),
    (2, []),
    (3, [('h', 2), ('cnot', 1, 2), ('tdg', 2), ('cnot', 0, 2), ('t', 2)]),
    (1, [('rz', 0, 0), ('rz', 0, 6)]),
    (2, [('cnot', 0, 1), ('cnot', 1, 0), ('cnot', 0, 1)]),
    (3, [('t', 0), ('t', 1), ('t', 2)]),
    (2, [('x', 1), ('h', 0), ('rz', 1, 4)]),
]
for c in draw:
    add('visual/render', 'Drawing of %s' % pl(C(c)), 'render(%s,Out)' % pl(C(c)), atoms(t.render(c)))


def frames(c):
    c = t.norm(c)
    fs = [Term('frame', [Atom('start'), atoms(t.render(c))])]
    while True:
        r = t.step(c)
        if r is None:
            return fs
        c = r[1]
        fs.append(Term('frame', [Atom(r[0]), atoms(t.render(c))]))


for c in [(1, [('t', 0), ('h', 0), ('h', 0), ('t', 0)]),
          (2, [('t', 1), ('cnot', 0, 1), ('cnot', 0, 1), ('t', 1)]),
          (2, [('t', 1), ('cnot', 0, 1), ('t', 1), ('cnot', 0, 1), ('t', 1)]),
          (2, [('x', 0), ('cnot', 0, 1), ('cnot', 0, 1), ('x', 0)]),
          (3, [('cnot', 0, 2), ('t', 2), ('cnot', 1, 2), ('cnot', 1, 2), ('cnot', 0, 2), ('tdg', 0)])]:
    add('visual/trace', 'Step-by-step drawings while simplifying %s' % pl(C(c)),
        'trace_frames(%s,Out)' % pl(C(c)), frames(c))

# ---------------- compression and retrieval ----------------
texts = ['', 'a', 'aaaa', 'abababab', 'abcabcabcabc', 'the cat sat on the mat',
         'h0 h0 cx01 cx01', 'rz0_1 rz0_1 rz0_1 rz0_1', 'abcdefgh', 'mississippi']
for x in texts:
    add('compress/lz78', 'LZ78 phrase count of %s' % q(x), 'lz78(%s,Out)' % q(x), t.lz78(x))

ncd_cases = [('abcabc', 'abcabd'), ('abcabc', 'abcabc'), ('aaaa', 'bbbb'), ('', 'abc'),
             ('the cat sat', 'the cat sat on the mat'), ('h0 cx01 rz1_1', 'h0 cx01 rz1_7'),
             ('mississippi', 'missouri'), ('abababab', 'babababa'), ('xyz', 'abc'),
             ('rz0_1 cx01 rz1_1', 'cx01 rz1_1 rz0_1'), ('thermo', 'thermodynamic'), ('a', 'a')]
for x, y in ncd_cases:
    add('compress/ncd', 'Normalised compression distance between %s and %s' % (q(x), q(y)),
        'ncd(%s,%s,Out)' % (q(x), q(y)), F(t.ncd(x, y)))

rank_cases = [
    ('the cat sat', [('a', 'the dog ran'), ('b', 'the cat sat down'), ('c', 'a bird flew')]),
    ('h0 cx01 rz1_1', [('bell', 'h0 cx01'), ('tgate', 'rz1_1'), ('mixed', 'h0 cx01 rz1_1 h0')]),
    ('abcabc', [('p', 'xyzxyz'), ('q', 'abcabc'), ('r', 'abcxyz')]),
    ('compression', [('t1', 'compress'), ('t2', 'expression'), ('t3', 'decompression')]),
    ('aaaa', [('x', 'bbbb'), ('y', 'cccc'), ('z', 'dddd')]),
    ('rz0_1 rz0_1', [('s', 'rz0_2'), ('tt', 'rz0_1 rz0_1'), ('id', '')]),
    ('magic circuit', [('m1', 'magic square'), ('m2', 'logic circuit'), ('m3', 'magic circuits')]),
    ('mississippi', [('a', 'missouri'), ('b', 'mississippi river'), ('c', 'misty')]),
]
for qy, ctx in rank_cases:
    ctx_pl = '[' + ','.join('%s-%s' % (q(n), q(tx)) for n, tx in ctx) + ']'
    add('retrieve/rank', 'Contexts ranked by compression distance to %s' % q(qy),
        'rank(%s,%s,Out)' % (q(qy), ctx_pl), atoms(t.rank(qy, ctx)))

lib = [('bell', (2, [('h', 0), ('cnot', 0, 1)])),
       ('tpair', (2, [('t', 0), ('t', 1)])),
       ('swap', (2, [('cnot', 0, 1), ('cnot', 1, 0), ('cnot', 0, 1)])),
       ('phase', (2, [('s', 0), ('cnot', 0, 1)])),
       ('ident', (2, []))]
lib_pl = '[' + ','.join('%s-%s' % (n, pl(C(c))) for n, c in lib) + ']'
queries = [
    (2, [('h', 0), ('h', 1), ('h', 1), ('cnot', 0, 1)]),
    (2, [('t', 1), ('t', 0)]),
    (2, [('cnot', 1, 0), ('cnot', 0, 1), ('cnot', 1, 0)]),
    (2, [('t', 0), ('t', 0), ('cnot', 0, 1)]),
    (2, [('h', 0), ('h', 0), ('x', 1), ('x', 1)]),
    (2, [('cnot', 0, 1), ('s', 0)]),
]
for qc in queries:
    add('retrieve/exact', 'Library circuits with exactly the same matrix as %s' % pl(C(qc)),
        'retrieve_exact(%s,%s,Out)' % (pl(C(qc)), lib_pl), atoms(t.retrieve_exact(qc, lib)))
for qc in queries[:3]:
    add('retrieve/normal_form', 'Library circuit whose simplified text equals that of %s' % pl(C(qc)),
        'retrieve_normal_form(%s,%s,Out)' % (pl(C(qc)), lib_pl), Atom(t.retrieve_normal_form(qc, lib)))
for qc in queries[:4]:
    add('retrieve/surface', 'Best text match (no simplification) for %s' % pl(C(qc)),
        'retrieve_surface(%s,%s,Out)' % (pl(C(qc)), lib_pl), Atom(t.retrieve_surface(qc, lib)))
    add('retrieve/compressed', 'Best text match after simplification for %s' % pl(C(qc)),
        'retrieve_compressed(%s,%s,Out)' % (pl(C(qc)), lib_pl), Atom(t.retrieve_compressed(qc, lib)))

# ---------------- experiments ----------------
h = t.experiment()
add('experiment/retrieval', 'Retrieval accuracy: 60 disguised queries, 12 circuits (surface, compressed, normal form, exact)',
    'experiment(Out)', Term('hits', [h['surface'], h['compressed'], h['normal_form'], h['exact']]))
h2 = t.experiment(lib_size=8, queries=30, seed=99, n=3, length=5, edits=2)
add('experiment/retrieval', 'Retrieval accuracy: 30 queries, 8 three-qubit circuits',
    'experiment(8,30,99,3,5,2,Out)', Term('hits', [h2['surface'], h2['compressed'], h2['normal_form'], h2['exact']]))
b, a = t.tcount_benchmark()
add('experiment/tcount', 'Total T-count of 40 random 3-qubit cx/rz circuits, before and after',
    'tcount_benchmark(B,A), Out = B-A', Term('-', [b, a]))
b, a = t.tcount_benchmark(trials=20, seed=5, n=2, length=10)
add('experiment/tcount', 'Total T-count of 20 random 2-qubit cx/rz circuits, before and after',
    'tcount_benchmark(20,5,2,10,B,A), Out = B-A', Term('-', [b, a]))
for seed in [1, 2, 3]:
    c, _ = t.random_circuit(seed, 2, 5)
    add('experiment/generator', 'Random 2-qubit circuit of 5 gates from seed %d' % seed,
        'random_circuit(%d,2,5,Out,_)' % seed, C(c))


# ---------------- proofs ----------------
def alphabet(n, ks):
    out = [('h', q_) for q_ in range(n)] + [('x', q_) for q_ in range(n)]
    out += [('rz', q_, k) for q_ in range(n) for k in ks]
    out += [('cx', c_, t_) for c_ in range(n) for t_ in range(n) if c_ != t_]
    return out


def prove_rules(n, length, ks):
    count = 0
    for w in itertools.product(alphabet(n, ks), repeat=length):
        c = (n, list(w))
        r = t.step(c)
        if r is not None:
            assert t.equiv(c, r[1])
            count += 1
    return count


def elements(rng):
    return [t.canon((k, (a, b, c, d))) for k in [0, 1] for a in rng for b in rng for c in rng for d in rng]


def ring_laws(rng):
    es = elements(rng)
    n = 0
    for x in es:
        for y in es:
            if t.radd(x, y) == t.radd(y, x) and t.radd(x, t.ZERO) == x and t.radd(x, t.rneg(x)) == t.ZERO:
                n += 1
    return n


def ring_assoc(rng):
    es = elements(rng)
    n = 0
    for x in es:
        for y in es:
            for w in es:
                if t.radd(t.radd(x, y), w) == t.radd(x, t.radd(y, w)):
                    n += 1
    return n


for args in [(1, 2, [0, 1, 2, 3, 4, 5, 6, 7]), (2, 2, [0, 1, 2, 4, 7]), (2, 3, [0, 1, 7]), (3, 2, [0, 1])]:
    n, length, ks = args
    add('proof/rules', 'Every step on %d-gate circuits over %d qubits (phases %s) checked exactly' % (length, n, pl(ks)),
        'prove_rules(%d,%d,%s,Out)' % (n, length, pl(ks)), prove_rules(n, length, ks))
add('proof/ring', 'Commutativity, zero and negation checked on 162 elements', 'ring_laws([-1,0,1],Out)', ring_laws([-1, 0, 1]))
add('proof/ring', 'Associativity checked on 32 elements', 'ring_assoc([0,1],Out)', ring_assoc([0, 1]))

assert len(pairs) == 200, len(pairs)

# ---------------- write files ----------------
lines = ['/*  io_pairs.pl -- 200 input/output pairs for thermomagic.',
         '    Generated by reference/make_pairs.py from the Python reference model.',
         '    Run: swipl -q -g run_tests -t halt thermomagic/tests/io_pairs.pl',
         '    io(Id, Category, Title, Goal, Out, Expected): Goal must bind Out to Expected. */',
         '',
         ":- ensure_loaded('../thermomagic').",
         '',
         'run_tests :-',
         '    findall(Id, io(Id,_,_,_,_,_), Ids), length(Ids, Total),',
         '    aggregate_all(count, ( io(Id,_,_,G,O,E), check(Id, G, O, E) ), Passed),',
         '    format("Passed ~w of ~w~n", [Passed, Total]),',
         '    ( Passed =:= Total -> true ; halt(1) ).',
         '',
         'check(Id, G, O, E) :-',
         '    (   catch(once(G), Err, (print_message(error, Err), fail)), O == E',
         '    ->  true',
         '    ;   format("FAILED ~w~n", [Id]), fail',
         '    ).',
         '']
for i, (cat, title, goal, exp) in enumerate(pairs, 1):
    lines.append('io(%d, %s, %s, (%s), Out, %s).' % (i, q(cat), q(title), goal, exp))
with open(os.path.join(ROOT, 'tests', 'io_pairs.pl'), 'w') as f:
    f.write('\n'.join(lines) + '\n')

md = ['# thermomagic: 200 input/output pairs', '',
      'Each query binds `Out`; the expected value is what the Python reference model gives.',
      'Run them against the Prolog code with `swipl -q -g run_tests -t halt thermomagic/tests/io_pairs.pl`.', '']
cats = {}
for cat, *_ in pairs:
    cats[cat] = cats.get(cat, 0) + 1
md.append('| Category | Pairs |')
md.append('|---|---|')
for k, v in cats.items():
    md.append('| %s | %d |' % (k, v))
md.append('')
for i, (cat, title, goal, exp) in enumerate(pairs, 1):
    md += ['## %d. %s' % (i, title), '', 'Category: `%s`' % cat, '', '```prolog', '?- %s.' % goal,
           'Out = %s' % exp, '```', '']
with open(os.path.join(ROOT, 'io_pairs.md'), 'w') as f:
    f.write('\n'.join(md))
print('wrote', len(pairs), 'pairs;', cats)
