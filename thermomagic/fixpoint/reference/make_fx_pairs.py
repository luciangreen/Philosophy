"""Writes ../tests/fx_pairs.pl and ../fx_pairs.md: 200 queries with the reference model's outputs.
Uses the Prolog defaults (single-qubit table bound 9, two-qubit table bound 5).
Run from this folder: python3 make_fx_pairs.py
"""
import os
import re
import fixpoint_ref as f
t, b = f.t, f.b

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
assert f.BOUND1 == 9 and f.BOUND2 == 5


class A:
    def __init__(self, s): self.s = s


class T:
    def __init__(self, fn, *args): self.f, self.args = fn, list(args)


def q(s):
    return s if re.fullmatch(r'[a-z][a-zA-Z0-9_]*', s) else "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def pl(x):
    if isinstance(x, bool): return 'true' if x else 'false'
    if isinstance(x, int): return str(x)
    if isinstance(x, A): return q(x.s)
    if isinstance(x, T):
        if x.f in ('-', '/') and len(x.args) == 2:
            return '%s%s%s' % (pl(x.args[0]), x.f, pl(x.args[1]))
        return '%s(%s)' % (q(x.f), ','.join(pl(a) for a in x.args))
    if isinstance(x, (list, tuple)): return '[' + ','.join(pl(a) for a in x) + ']'
    raise TypeError(x)


def G(g): return T(g[0], *g[1:])
def C(c): return T('c', c[0], [G(g) for g in c[1]])
def P(p): return [T('-', c, list(m)) for c, m in p]
def AN(a): return [list(m) for m in a]
def RULE(r): return T(r[0], *r[1:])
def ATOMS(xs): return [A(x) for x in xs]


pairs = []


def add(cat, title, goal, exp):
    pairs.append((cat, title, goal, pl(exp)))


TOF = b.expand_rev((3, [('ccx', 0, 1, 2)]))
TOF2 = b.expand_rev((3, [('ccx', 0, 1, 2), ('ccx', 0, 1, 2)]))

# ---------- A. omega rule (15) ----------
om = [(1, [('h', 0), ('s', 0), ('h', 0)]), (1, [('h', 0), ('sdg', 0), ('h', 0)]),
      (1, [('h', 0), ('s', 0), ('h', 0), ('s', 0), ('h', 0)]), (1, [('h', 0), ('t', 0), ('h', 0)]),
      (1, [('h', 0), ('h', 0)]), (2, [('h', 0), ('s', 0), ('cx', 0, 1), ('h', 0)]),
      (2, [('h', 0), ('cx', 0, 1), ('s', 1), ('h', 1)]), (1, [('s', 0), ('h', 0), ('s', 0), ('h', 0), ('s', 0)]),
      (2, [('h', 0), ('h', 1), ('s', 0), ('s', 1), ('h', 0), ('h', 1)]), (1, [('h', 0), ('z', 0), ('h', 0)]),
      TOF, (2, [('h', 1), ('s', 1), ('h', 1), ('cx', 0, 1)]), (1, [('h', 0), ('s', 0), ('s', 0), ('h', 0)]),
      (3, [('h', 0), ('h', 1), ('h', 2), ('s', 0), ('s', 1), ('s', 2), ('h', 0), ('h', 1), ('h', 2)]),
      (2, [('h', 0), ('t', 0), ('h', 0), ('h', 1), ('s', 1), ('h', 1)])]
for c in om:
    rules, fps = f.reduce_full(b.pathsum(c))
    add('pathsum/omega', 'Path-sum optimisation with elim, hh and omega of %s' % pl(C(c)),
        'pathsum(%s,PS), reduce_full(PS,R,F), ps_text(F,FT), Out = [R,FT]' % pl(C(c)),
        [[RULE(r) for r in rules], A(b.ps_text(fps))])

# ---------- B. table sizes (13) ----------
for e in range(10):
    add('tables/size', 'Distinct one-qubit unitaries made by circuits of energy at most %d' % e,
        'table_size(1,%d,Out)' % e, len(f.table(1, e)))
for e in [3, 4, 5]:
    add('tables/size', 'Distinct two-qubit unitaries made by circuits of energy at most %d' % e,
        'table_size(2,%d,Out)' % e, len(f.table(2, e)))

# ---------- C. optimal circuits from the tables (12) ----------
oc = [(1, [('h', 0), ('x', 0), ('h', 0)]), (1, [('t', 0), ('x', 0), ('t', 0)]), (1, [('t', 0), ('t', 0), ('t', 0), ('t', 0)]),
      (1, [('h', 0), ('s', 0), ('h', 0), ('s', 0), ('h', 0), ('s', 0)]), (1, [('x', 0), ('h', 0), ('z', 0)]),
      (1, [('s', 0), ('x', 0), ('s', 0), ('x', 0)]), (2, [('h', 0), ('h', 1), ('cx', 0, 1), ('h', 0), ('h', 1)]),
      (2, [('cx', 0, 1), ('cx', 1, 0), ('cx', 0, 1)]), (2, [('x', 0), ('cx', 0, 1)]), (2, [('z', 1), ('cx', 0, 1)]),
      (2, [('h', 1), ('cx', 0, 1), ('h', 1)]), (2, [('x', 0), ('h', 0), ('rz', 1, 4), ('cx', 1, 0)])]
for c in oc:
    n = c[0]
    db = f.table(n, f.BOUND1 if n == 1 else f.BOUND2)
    k = f.key(t.unitary(c))
    exp = C((n, db[k][1])) if k in db else A('none')
    add('tables/optimal', 'Cheapest circuit with exactly the matrix of %s' % pl(C(c)),
        '( opt_circuit(%s,O) -> Out = O ; Out = none )' % pl(C(c)), exp)

# ---------- D. phase-aware single-qubit peephole (15) ----------
p1 = [(1, [('t', 0), ('x', 0), ('t', 0)]), (2, [('h', 0), ('t', 1), ('x', 1), ('t', 1)]),
      (1, [('h', 0), ('x', 0), ('h', 0)]), (2, [('x', 0), ('h', 0), ('cx', 0, 1), ('h', 0), ('x', 0)]),
      (1, [('h', 0)]), (2, [('rz', 0, 1), ('x', 0), ('cx', 0, 1), ('rz', 0, 1)]),
      (1, [('x', 0), ('h', 0), ('rz', 0, 4)]), (2, [('t', 0), ('x', 0), ('t', 0), ('t', 1), ('x', 1), ('t', 1)]),
      (1, [('s', 0), ('x', 0), ('s', 0), ('x', 0)]), (3, [('h', 0), ('rz', 1, 1), ('x', 1), ('rz', 1, 1), ('cx', 0, 2)]),
      (1, [('h', 0), ('s', 0), ('h', 0), ('s', 0), ('h', 0), ('s', 0)]), (2, [('cx', 0, 1)]),
      (1, [('tdg', 0), ('x', 0), ('tdg', 0)]), (2, [('h', 1), ('z', 1), ('h', 1), ('x', 0)]),
      (1, [('t', 0), ('h', 0), ('t', 0), ('h', 0)])]
for c in p1:
    r = f.peephole1(c)
    add('passes/peephole1', 'Phase-aware single-qubit peephole on %s' % pl(C(c)),
        '( peephole1(%s,R) -> Out = R ; Out = none )' % pl(C(c)), C(r) if r else A('none'))

# ---------- E. two-qubit window peephole (12) ----------
p2 = [(2, [('h', 0), ('h', 1), ('cx', 0, 1), ('h', 0), ('h', 1)]), (2, [('x', 0), ('x', 1), ('cx', 0, 1)]),
      (2, [('x', 0), ('cx', 1, 0), ('x', 1)]), (2, [('z', 0), ('z', 1), ('cx', 0, 1)]),
      (3, [('h', 0), ('h', 2), ('cx', 0, 2), ('h', 0), ('h', 2), ('x', 1)]), (2, [('cx', 0, 1), ('cx', 1, 0), ('cx', 0, 1)]),
      (2, [('h', 0), ('h', 1), ('cx', 0, 1), ('h', 0)]), (3, [('cx', 0, 1), ('cx', 1, 2)]),
      (2, [('x', 0), ('h', 0), ('rz', 1, 4), ('cx', 1, 0)]), (3, [('x', 0), ('cx', 0, 1), ('x', 0), ('cx', 1, 2), ('x', 2), ('cx', 1, 2)]),
      (2, [('cx', 0, 1)]), (2, [('h', 1), ('cx', 0, 1), ('h', 1), ('h', 1), ('cx', 0, 1), ('h', 1)])]
for c in p2:
    r = f.peephole2(c)
    add('passes/peephole2', 'Two-qubit window peephole on %s' % pl(C(c)),
        '( peephole2(%s,R) -> Out = R ; Out = none )' % pl(C(c)), C(r) if r else A('none'))

# ---------- F. phases, parities and CNOT circuits (28) ----------
tps = [[(1, (0,))], [(2, (0, 1))], [(6, (0, 1)), (2, (0,)), (1, (1,))], [(4, (0, 1, 2))], [(1, (0, 1))],
       [(3, ()), (4, (0,)), (4, (1,))], [(4, (0, 1)), (4, (0,))], [(2, (0, 1, 2))]]
for p in tps:
    r = f.to_parity(p)
    exp = T('-', r[0], [T('-', m, a) for m, a in sorted(r[1].items())]) if r else A('none')
    add('resynth/to_parity', 'Phase polynomial %s as phases on parities (mask-coefficient)' % pl(P(p)),
        '( to_parity(%s,K,Tm) -> assoc_to_list(Tm,L0), include([_-X]>>(X =\\= 0),L0,L), Out = K-L ; Out = none )' % pl(P(p)), exp)
ips = [({1: 4, 2: 4, 4: 2}, 3, [1, 2, 4, 6, 7]), ({1: 5, 2: 4, 3: 5}, 2, [1, 2, 3]), ({1: 4, 2: 4}, 2, [1, 2]),
       ({1: 4, 2: 4}, 2, [1, 2, 3]), ({1: 1, 2: 1, 3: 1}, 2, [1, 2, 3]), ({1: 4, 7: 4}, 3, [1, 2, 4, 6, 7]),
       ({1: 2, 2: 2, 4: 2, 3: 6, 5: 6, 6: 6}, 3, [1, 2, 4]), ({1: 3}, 1, [1])]
for d, n, av in ips:
    lst = sorted(d.items())
    r = f.improve_parity(d, n, set(av))
    add('resynth/improve', 'Cheapest form of parity phases %s on %d qubits with parities %s on wires' % (pl([T('-', m, a) for m, a in lst]), n, pl(av)),
        'list_to_assoc(%s,D), improve_parity(D,%d,%s,Out)' % (pl([T('-', m, a) for m, a in lst]), n, pl(av)),
        [T('-', m, a) for m, a in r])
for n, rows in [(2, (2, 1)), (2, (3, 2)), (2, (1, 3)), (3, (7, 6, 4)), (3, (5, 2, 4)), (3, (2, 4, 1)), (3, (1, 3, 6)), (2, (1, 2))]:
    ls = f.shortest_lins(n, list(rows))
    add('resynth/cnot', 'Every shortest CNOT circuit (up to 32) for rows %s' % pl(list(rows)),
        'shortest_lins(%d,%s,Out)' % (n, pl(list(rows))), [[G(g) for g in l] for l in ls])
for outs in [[[(0,)], [(0,), (1,)]], [[(), (1,)], [(0,)]], [[(0,), (1,), (2,)], [(1,)], [(), (2,)]], [[(0, 1)], [(1,)]]]:
    r = f.affine_rows(outs)
    add('resynth/affine', 'Outputs %s as linear rows and constant bits' % pl([AN(o) for o in outs]),
        '( affine_rows(%s,R,Bt) -> Out = R-Bt ; Out = none )' % pl([AN(o) for o in outs]),
        T('-', r[0], r[1]) if r else A('none'))

# ---------- G. resynthesis of classical circuits (18) ----------
rs = [(1, [('h', 0), ('z', 0), ('h', 0)]), (2, [('h', 0), ('h', 1), ('cx', 0, 1), ('h', 0), ('h', 1)]), TOF2,
      (2, [('t', 0), ('cx', 0, 1), ('t', 1)]), (3, [('cx', 2, 1), ('cx', 0, 1), ('cx', 0, 2)]),
      (3, [('cx', 2, 0), ('cx', 1, 0), ('cx', 2, 1), ('rz', 0, 4), ('rz', 2, 6)]),
      (3, [('rz', 0, 4), ('cx', 1, 2), ('cx', 0, 2), ('rz', 2, 4)]),
      (3, [('x', 2), ('cx', 1, 0), ('rz', 2, 2), ('cx', 2, 1), ('x', 1), ('x', 0)]),
      (3, [('cx', 2, 1), ('rz', 2, 6), ('cx', 0, 1), ('x', 2), ('x', 1)]),
      (3, [('cx', 2, 0), ('cx', 0, 1), ('cx', 2, 1), ('x', 0), ('rz', 0, 6)]), TOF, (1, [('h', 0)]),
      (2, [('cx', 0, 1), ('cx', 1, 0), ('cx', 0, 1)]), (2, [('x', 0), ('t', 0), ('x', 0)]),
      (2, [('t', 1), ('cx', 0, 1), ('t', 1), ('cx', 0, 1), ('t', 1)]), (3, [('cx', 0, 1), ('cx', 1, 2), ('cx', 0, 1), ('cx', 1, 2)]),
      (2, [('s', 0), ('s', 1), ('cx', 0, 1), ('s', 1), ('cx', 0, 1)]), (1, [('x', 0), ('s', 0), ('x', 0), ('s', 0)])]
for c in rs:
    r = f.resynth(c)
    add('resynth/classical', 'Classical circuit %s rebuilt' % pl(C(c)),
        '( resynth(%s,R) -> Out = R ; Out = none )' % pl(C(c)), C(r) if r else A('none'))

# ---------- H. regions between Hadamards (20) ----------
for gs, left in [([('cx', 0, 1), ('h', 2), ('cx', 1, 2)], True), ([('cx', 0, 1), ('h', 2), ('cx', 1, 2)], False),
                 ([('x', 0), ('h', 1), ('h', 0)], True), ([('h', 0), ('cx', 1, 2), ('t', 2)], False),
                 ([('h', 1), ('h', 0), ('x', 2)], True), ([('t', 0), ('cx', 0, 1), ('h', 2), ('h', 2)], True)]:
    add('region/push_h', 'Hadamards of %s moved %s past gates on other wires' % (pl([G(g) for g in gs]), 'left' if left else 'right'),
        'push_h(%s,%s,Out)' % (pl([G(g) for g in gs]), 'left' if left else 'right'), [G(g) for g in f.push_h(gs, left)])
for gs, i in [([('cx', 0, 1), ('h', 2), ('cx', 1, 2), ('cx', 0, 1)], 0), ([('h', 2), ('cx', 0, 1), ('cx', 1, 2), ('cx', 0, 1)], 1),
              ([('t', 0), ('h', 0), ('t', 0), ('cx', 1, 2)], 0), ([('x', 0), ('h', 1), ('cx', 0, 1), ('x', 0)], 0),
              ([('h', 0), ('h', 1)], 0), ([('cx', 0, 1), ('rz', 1, 3), ('h', 1), ('rz', 0, 5), ('cx', 0, 1)], 1)]:
    blk, rest = f.region(gs, i)
    add('region/region', 'Classical region of %s from gate %d, and the rest' % (pl([G(g) for g in gs]), i),
        'region(%s,%d,B,R), Out = B-R' % (pl([G(g) for g in gs]), i), T('-', [G(g) for g in blk], [G(g) for g in rest]))
for c in [(3, [('cx', 0, 1), ('h', 2), ('cx', 1, 2), ('cx', 0, 1)]), (3, [('h', 0), ('cx', 1, 2), ('cx', 2, 1), ('cx', 1, 2)]),
          (2, [('h', 0), ('t', 1), ('cx', 0, 1), ('cx', 0, 1), ('t', 1)]), (3, [('h', 2), ('cx', 0, 1), ('cx', 1, 0), ('cx', 0, 1), ('h', 2)]),
          (2, [('h', 0), ('h', 1)]), (3, [('t', 0), ('cx', 0, 1), ('h', 2), ('cx', 1, 2), ('t', 0), ('cx', 0, 1)]),
          (3, [('x', 0), ('h', 1), ('cx', 0, 2), ('x', 0), ('cx', 0, 2)]), (2, [('h', 0), ('cx', 0, 1), ('h', 0)])]:
    r = f.region_resynth(c)
    add('region/resynth', 'Cheaper circuit from rebuilding a classical region of %s' % pl(C(c)),
        '( region_resynth(%s,R) -> Out = R ; Out = none )' % pl(C(c)), C(r) if r else A('none'))

# ---------- I. the fixpoint (59) ----------
opt_cs = [TOF, TOF2, (1, [('h', 0), ('z', 0), ('h', 0)]), (2, [('h', 0), ('h', 1), ('cx', 0, 1), ('h', 0), ('h', 1)]),
          (3, [('cx', 0, 1), ('h', 2), ('cx', 1, 2), ('cx', 0, 1)]), (2, [('x', 0), ('h', 0), ('rz', 1, 4), ('cx', 1, 0)]),
          (2, [('h', 0), ('t', 1), ('x', 1), ('t', 1)]), (3, [('rz', 0, 4), ('cx', 1, 2), ('cx', 0, 2), ('rz', 2, 4)]),
          (2, [('h', 1), ('t', 1), ('h', 1), ('h', 1), ('tdg', 1), ('h', 1)]), (2, [('t', 1), ('cnot', 0, 1), ('t', 1), ('cnot', 0, 1), ('t', 1)])]
opt_cs += [b.expand_rev(r) for r in [(3, [('x', 0), ('ccx', 0, 1, 2), ('x', 0)]),
                                     (4, [('ccx', 0, 1, 3), ('cx', 0, 1), ('ccx', 1, 2, 3), ('cx', 1, 2), ('cx', 0, 1)])]]
s = 101
for i in range(32):
    c, s = t.random_circuit(s, 2 + i % 2, 6 + i % 7)
    opt_cs.append(c)
s = 303
for i in range(25):
    c, s = t.random_circuit(s, 3, 10)
    opt_cs.append(c)
for c in opt_cs[:59]:
    lg, o = f.optimise(c)
    add('fixpoint/optimise', 'Optimise %s until no pass helps: passes used and result' % pl(C(c)),
        'optimise(%s,Lg,F), Out = [Lg,F]' % pl(C(c)), [ATOMS(lg), C(o)])

# ---------- J. exactness (5) ----------
for c in opt_cs[59:64]:
    add('fixpoint/exact', 'Is the optimised %s exactly equal to it, and how much energy was saved?' % pl(C(c)),
        "optimise(%s,_,F), ( equiv(%s,F) -> Eq = true ; Eq = false ), energy(%s,E0), energy(F,E1), D is E0-E1, Out = Eq-D" % (pl(C(c)), pl(C(c)), pl(C(c))),
        T('-', True, t.energy(c) - t.energy(f.optimise(c)[1])))

# ---------- K. experiments (3) ----------
add('experiment/bench', 'Energy, T-count and gates over 30 random 3-qubit circuits: before, thermomagic, fixpoint',
    'fx_bench(Out)', f.bench())
for n, L, e in [(1, 3, 9), (2, 2, 5)]:
    tot, gaps, unk = f.certify(n, L, e)
    add('experiment/certify', 'Every %d-qubit circuit up to %d gates against the exact table of energy %d: circuits, gaps, beyond the table' % (n, L, e),
        'certify(%d,%d,%d,Out)' % (n, L, e), T('gaps', tot, gaps, unk))

assert len(pairs) == 200, len(pairs)
with open(os.path.join(ROOT, 'tests', 'fx_pairs.pl'), 'w') as fh:
    fh.write('''/*  fx_pairs.pl -- 200 input/output pairs for thermomagic/fixpoint.
    Generated by reference/make_fx_pairs.py from the Python reference model.
    Run: swipl -q -g run_tests -t halt thermomagic/fixpoint/tests/fx_pairs.pl
    io(Id, Category, Title, Goal, Out, Expected): Goal must bind Out to Expected. */

:- ensure_loaded('../fixpoint').

run_tests :-
    findall(Id, io(Id,_,_,_,_,_), Ids), length(Ids, Total),
    aggregate_all(count, ( io(Id,_,_,G,O,E), check(Id, G, O, E) ), Passed),
    format("Passed ~w of ~w~n", [Passed, Total]),
    ( Passed =:= Total -> true ; halt(1) ).

check(Id, G, O, E) :-
    (   catch(once(G), Err, (print_message(error, Err), fail)), O == E
    ->  true
    ;   format("FAILED ~w~n", [Id]), fail
    ).

''')
    for i, (cat, title, goal, exp) in enumerate(pairs, 1):
        fh.write('io(%d, %s, %s, (%s), Out, %s).\n' % (i, q(cat), q(title), goal, exp))
with open(os.path.join(ROOT, 'fx_pairs.md'), 'w') as fh:
    fh.write('# thermomagic/fixpoint: 200 input/output pairs\n\nGenerated by `reference/make_fx_pairs.py`. Run them with\n'
             '`swipl -q -g run_tests -t halt thermomagic/fixpoint/tests/fx_pairs.pl`.\n\n| # | Category | Query | Expected |\n|---|---|---|---|\n')
    for i, (cat, title, goal, exp) in enumerate(pairs, 1):
        cl = lambda s: s.replace('|', '\\|')
        fh.write('| %d | %s | %s<br>`%s` | `%s` |\n' % (i, cat, cl(title), cl(goal), cl(exp)))
print(len(pairs), 'pairs')
