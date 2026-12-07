"""Writes ../tests/bi_pairs.pl and ../bi_pairs.md: 200 queries with the reference model's outputs.

Run from this folder: python3 make_bi_pairs.py
"""
import os
import re
import bilingual_ref as b
import thermomagic_ref as t

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


class A:  # atom
    def __init__(self, s):
        self.s = s


class T:  # compound term
    def __init__(self, f, *args):
        self.f, self.args = f, list(args)


def q(s):
    if re.fullmatch(r'[a-z][a-zA-Z0-9_]*', s):
        return s
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def pl(x):
    if isinstance(x, bool):
        return 'true' if x else 'false'
    if isinstance(x, int):
        return str(x)
    if isinstance(x, str):
        return q(x)
    if isinstance(x, A):
        return q(x.s)
    if isinstance(x, T):
        if x.f in ('-', '/') and len(x.args) == 2:
            return '%s%s%s' % (pl(x.args[0]), x.f, pl(x.args[1]))
        return '%s(%s)' % (q(x.f), ','.join(pl(a) for a in x.args))
    if isinstance(x, (list, tuple)):
        return '[' + ','.join(pl(a) for a in x) + ']'
    raise TypeError(x)


def G(g):
    return T(g[0], *g[1:])


def C(c):
    return T('c', c[0], [G(g) for g in c[1]])


def E(e):
    return T('e', e[0], list(e[1]))


def P(p):
    return [T('-', c, list(m)) for c, m in p]


def AN(a):
    return [list(m) for m in a]


def PS(ps):
    n, k, vs, phase, outs = ps
    return T('ps', n, k, list(vs), P(phase), [AN(o) for o in outs])


def RULE(r):
    return T(r[0], *r[1:])


pairs = []


def add(cat, title, goal, expected):
    pairs.append((cat, title, goal, pl(expected)))


# ---------------- A. Z8 polynomials (20) ----------------
for terms in [[(1, (0,)), (1, (0,))], [(4, (0,)), (4, (0,))], [(3, (1,)), (2, ()), (5, (0, 1))],
              [(7, (2,)), (1, (2,)), (1, (0,))], [(9, (0, 1)), (6, ())]]:
    add('poly/pnorm', 'Canonical Z8 polynomial of %s' % pl(P(terms)),
        'pnorm(%s,Out)' % pl(P(terms)), P(b.pnorm(terms)))
for p1, p2 in [([(1, (0,))], [(7, (0,))]), ([(2, (0,))], [(3, (1,))]), ([(4, (0, 1))], [(4, (0, 1)), (1, ())])]:
    add('poly/padd', 'Sum of %s and %s' % (pl(P(p1)), pl(P(p2))),
        'padd(%s,%s,Out)' % (pl(P(p1)), pl(P(p2))), P(b.padd(p1, p2)))
for p1, p2 in [([(1, (0,))], [(1, (0,))]), ([(1, (0,)), (1, (1,))], [(1, (0,)), (1, (1,))]),
               ([(2, (0,))], [(4, (1,))]), ([(3, ()), (1, (0,))], [(5, (1,))])]:
    add('poly/pmul', 'Product of %s and %s' % (pl(P(p1)), pl(P(p2))),
        'pmul(%s,%s,Out)' % (pl(P(p1)), pl(P(p2))), P(b.pmul(p1, p2)))
for a in [[(0,)], [(0,), (1,)], [(0,), (1,), (2,)], [(), (0,)], [(0, 1), (2,)]]:
    add('poly/arith', 'XOR %s as a Z8 polynomial' % pl(AN(a)),
        'arith(%s,Out)' % pl(AN(a)), P(b.arith(a)))
for k, p in [(2, [(3, (0,))]), (4, [(2, (0,)), (1, (1,))]), (7, [(1, ())])]:
    add('poly/pscale', '%d times %s' % (k, pl(P(p))),
        'pscale(%d,%s,Out)' % (k, pl(P(p))), P(b.pscale(k, p)))

# ---------------- B. ANF and substitution (15) ----------------
for ms in [[(0,), (0,)], [(1,), (0,), ()], [(0, 1), (0,), (0, 1), (2,)]]:
    add('anf/anorm', 'Canonical XOR of %s' % pl(AN(ms)), 'anorm(%s,Out)' % pl(AN(ms)), AN(b.anorm(ms)))
for x, y in [([(0,)], [(0,)]), ([(0,)], [()]), ([(0,), (1,)], [(1,), (2,)])]:
    add('anf/axor', 'XOR of %s and %s' % (pl(AN(x)), pl(AN(y))),
        'axor(%s,%s,Out)' % (pl(AN(x)), pl(AN(y))), AN(b.axor(x, y)))
for x, y in [([(0,)], [(1,)]), ([(0,), ()], [(0,)]), ([(0,), (1,)], [(0,), (1,)])]:
    add('anf/amul', 'AND of %s and %s' % (pl(AN(x)), pl(AN(y))),
        'amul(%s,%s,Out)' % (pl(AN(x)), pl(AN(y))), AN(b.amul(x, y)))
for u, r, a in [(2, [(0,)], [(2,)]), (2, [(0,), (1,)], [(2,), (0,)]), (3, [(0, 1)], [(3,), (2, 3)])]:
    add('anf/subst', 'Put %s for variable %d in %s' % (pl(AN(r)), u, pl(AN(a))),
        'subst_a(%d,%s,%s,Out)' % (u, pl(AN(r)), pl(AN(a))), AN(b.subst_a(a, u, r)))
for u, r, p in [(2, [(0,)], [(4, (1, 2))]), (2, [(0,), (1,)], [(1, (2,))]), (3, [(0, 1)], [(2, (3,)), (1, (0,))])]:
    add('poly/subst', 'Put XOR %s for variable %d in %s' % (pl(AN(r)), u, pl(P(p))),
        'arith(%s,RA), subst_p(%d,RA,%s,Out)' % (pl(AN(r)), u, pl(P(p))),
        P(b.subst_p(p, u, b.arith(r))))

# ---------------- circuits used below ----------------
TOF = b.expand_rev((3, [('ccx', 0, 1, 2)]))
circuits = [
    (1, []), (1, [('x', 0)]), (1, [('h', 0)]), (1, [('t', 0)]), (1, [('h', 0), ('h', 0)]),
    (1, [('h', 0), ('t', 0), ('h', 0)]), (1, [('h', 0), ('z', 0), ('h', 0)]), (1, [('h', 0), ('s', 0), ('h', 0)]),
    (2, [('cnot', 0, 1)]), (2, [('h', 0), ('cnot', 0, 1)]), (2, [('t', 0), ('cnot', 0, 1), ('t', 1)]),
    (2, [('h', 1), ('cnot', 0, 1), ('h', 1)]), (2, [('h', 0), ('h', 1), ('cnot', 0, 1), ('h', 0), ('h', 1)]),
    (2, [('h', 0), ('cnot', 0, 1), ('cnot', 0, 1), ('h', 0)]), (2, [('x', 0), ('h', 1), ('t', 1), ('h', 1)]),
    (2, [('h', 0), ('t', 0), ('h', 0), ('h', 0), ('tdg', 0), ('h', 0)]),
    (2, [('h', 0), ('h', 1), ('cx', 1, 0), ('rz', 0, 3), ('cx', 1, 0), ('h', 1)]),
    (3, [('ccx_placeholder',)]),
    (3, [('h', 2), ('cx', 0, 2), ('cx', 1, 2), ('h', 2)]),
    (2, [('h', 0), ('s', 0), ('h', 0), ('s', 0), ('h', 0), ('s', 0)]),
]
circuits[17] = TOF

# ---------------- C. path sums (20) ----------------
for c in circuits:
    add('pathsum/build', 'Path sum of %s' % pl(C(c)), 'pathsum(%s,Out)' % pl(C(c)), PS(b.pathsum(c)))

# ---------------- D. path sums as text (15) ----------------
for c in circuits[:15]:
    add('pathsum/text', 'Path sum of %s, written out' % pl(C(c)),
        'pathsum(%s,PS), ps_text(PS,Out)' % pl(C(c)), A(b.ps_text(b.pathsum(c))))

# ---------------- E. exact agreement with the circuit (10) ----------------
for c in circuits[5:15]:
    add('pathsum/agrees', 'Does the path sum of %s give exactly its matrix?' % pl(C(c)),
        'pathsum(%s,PS), ( agrees(%s,PS) -> Out = true ; Out = false )' % (pl(C(c)), pl(C(c))),
        b.agrees(c, b.pathsum(c)))

# ---------------- F. optimisation of path sums (25) ----------------
red_circs = circuits[:20] + [
    (2, [('h', 0), ('h', 0), ('h', 1), ('h', 1)]),
    (1, [('h', 0), ('t', 0), ('t', 0), ('h', 0)]),
    (2, [('h', 0), ('cx', 0, 1), ('h', 0), ('h', 0), ('cx', 0, 1), ('h', 0)]),
    b.expand_rev((3, [('ccx', 0, 1, 2), ('ccx', 0, 1, 2)])),
    b.expand_rev((3, [('x', 0), ('ccx', 0, 1, 2), ('x', 0)])),
]
for c in red_circs:
    rules, f = b.reduce_proved(b.pathsum(c))
    add('pathsum/reduce', 'Proven path-sum optimisation of %s: rules and result' % pl(C(c)),
        'pathsum(%s,PS), reduce_proved(PS,R,F), ps_text(F,FT), Out = [R,FT]' % pl(C(c)),
        [[RULE(r) for r in rules], A(b.ps_text(f))])

# ---------------- G. matrices and amplitudes from paths (10) ----------------
for c in [(1, [('h', 0)]), (1, [('h', 0), ('t', 0), ('h', 0)]), (2, [('h', 0), ('cnot', 0, 1)]),
          (1, [('h', 0), ('s', 0), ('h', 0)]), (1, [('t', 0), ('x', 0)])]:
    _, f = b.reduce_ps(b.pathsum(c))
    add('pathsum/matrix', 'Matrix of %s by adding up its optimised paths' % pl(C(c)),
        'pathsum(%s,PS), reduce_ps(PS,_,F), ps_matrix(F,Out)' % pl(C(c)),
        [[E(e) for e in col] for col in b.ps_matrix(f)])
for c, x, y in [(TOF, 3, 7), (TOF, 3, 3), (TOF, 6, 6), ((2, [('h', 0), ('cnot', 0, 1)]), 0, 3),
                ((1, [('h', 0), ('t', 0), ('h', 0)]), 0, 1)]:
    add('pathsum/amplitude', 'Amplitude <%d|U|%d> of %s from its paths' % (y, x, pl(C(c))),
        'pathsum(%s,PS), ps_amplitude(PS,%d,%d,Out)' % (pl(C(c)), x, y), E(b.ps_amplitude(b.pathsum(c), x, y)))

# ---------------- H. quantum -> classical (15) ----------------
cl_circs = [TOF, (2, [('cnot', 0, 1)]), (2, [('t', 0), ('cnot', 0, 1)]), (1, [('h', 0), ('h', 0)]),
            (1, [('h', 0), ('z', 0), ('h', 0)]), (2, [('h', 1), ('cnot', 0, 1), ('h', 1)]),
            (2, [('h', 0), ('h', 1), ('cnot', 0, 1), ('h', 0), ('h', 1)]),
            b.expand_rev((4, [('ccx', 0, 1, 3), ('cx', 0, 1), ('ccx', 1, 2, 3), ('cx', 1, 2), ('cx', 0, 1)])),
            b.expand_rev((3, [('ccx', 0, 1, 2), ('ccx', 0, 1, 2)])),
            (1, [('h', 0)]), (1, [('h', 0), ('t', 0), ('h', 0)]), (2, [('h', 0), ('cnot', 0, 1)]),
            (3, [('h', 2), ('cx', 0, 2), ('cx', 1, 2), ('h', 2)]),
            (1, [('h', 0), ('s', 0), ('h', 0)]),
            b.expand_rev((4, [('ccx', 0, 1, 2), ('ccx', 1, 2, 3), ('ccx', 0, 1, 2)]))]
for c in cl_circs:
    r = b.classical_text(c)
    add('translate/to_classical', 'Is %s a classical program, and which?' % pl(C(c)),
        '( classical_text(%s,T) -> Out = T ; Out = none )' % pl(C(c)), A(r) if r is not None else A('none'))

# ---------------- I. classical -> quantum (15) ----------------
revs = [(3, [('ccx', 0, 1, 2)]), (3, [('x', 0), ('ccx', 0, 1, 2), ('x', 0)]),
        (4, [('ccx', 0, 1, 3), ('cx', 0, 1), ('ccx', 1, 2, 3), ('cx', 1, 2), ('cx', 0, 1)]),
        (4, [('ccx', 0, 1, 2), ('ccx', 1, 2, 3), ('ccx', 0, 1, 2)]), (2, [('cx', 0, 1), ('cx', 1, 0), ('cx', 0, 1)])]
for r in revs:
    add('translate/rev_table', 'Truth table of the reversible program %s' % pl(C(r)),
        'rev_table(%s,Out)' % pl(C(r)), b.rev_table(r))
for r in revs:
    add('translate/round_trip', 'Does %s survive classical -> quantum -> classical?' % pl(C(r)),
        '( round_trip(%s) -> Out = true ; Out = false )' % pl(C(r)), b.round_trip(r))
for r in revs:
    qc = b.expand_rev(r)
    add('translate/expand', 'Gates and T-count of %s as a Clifford+T circuit' % pl(C(r)),
        'expand_rev(%s,Q), Q = c(_,Gs), length(Gs,L), tcount(Q,Tc), Out = L-Tc' % pl(C(r)),
        T('-', len(qc[1]), t.tcount(qc)))

# ---------------- J. quantum vs classical probabilities (20) ----------------
for e in [(1, (1, 0, 0, 0)), (2, (1, 1, 0, 0)), (2, (1, -1, 0, 0)), (0, (0, 0, 0, 1)), (3, (1, 1, 1, 1))]:
    add('prob/quantum', 'Probability |a|^2 of amplitude %s as (A + B sqrt2)/D' % pl(E(e)),
        'qprob(%s,Out)' % pl(E(e)), T('q', *b.qprob(e)))
for c, x, y in [((1, [('h', 0), ('h', 0)]), 0, 0), ((1, [('h', 0), ('h', 0)]), 0, 1), ((1, [('h', 0)]), 1, 0),
                (TOF, 3, 7), ((2, [('h', 0), ('cnot', 0, 1)]), 0, 3)]:
    h, d = b.shadow_prob(c, x, y)
    add('prob/shadow', 'Classical-shadow probability of %d from %d in %s' % (y, x, pl(C(c))),
        'shadow_prob(%s,%d,%d,Out)' % (pl(C(c)), x, y), T('/', h, d))
for c, x in [((1, [('h', 0), ('h', 0)]), 0), ((1, [('h', 0)]), 0), ((1, [('h', 0), ('t', 0), ('h', 0)]), 0),
             ((2, [('h', 0), ('cnot', 0, 1)]), 0), ((1, [('h', 0), ('z', 0), ('h', 0)]), 1)]:
    rows = [T('row', y, T('q', *qp), T('/', *sp)) for y, qp, sp in b.prob_rows(c, x)]
    add('prob/rows', 'Quantum and classical-shadow probabilities of %s on input %d' % (pl(C(c)), x),
        'prob_rows(%s,%d,Out)' % (pl(C(c)), x), rows)
for c, x in [((1, [('h', 0), ('h', 0)]), 0), ((1, [('h', 0)]), 0), ((2, [('h', 0), ('cnot', 0, 1)]), 0),
             ((1, [('h', 0), ('t', 0), ('h', 0)]), 0), (TOF, 5)]:
    add('prob/interferes', 'Does %s on input %d show interference (quantum != classical shadow)?' % (pl(C(c)), x),
        '( interferes(%s,%d) -> Out = true ; Out = false )' % (pl(C(c)), x), b.interferes(c, x))

# ---------------- K. simultaneous translation during optimisation (10) ----------------
lock_circs = [(2, [('h', 1), ('t', 1), ('h', 1), ('h', 1), ('tdg', 1), ('h', 1)]),
              (2, [('t', 1), ('cnot', 0, 1), ('cnot', 0, 1), ('t', 1)]),
              (2, [('t', 1), ('cnot', 0, 1), ('t', 1), ('cnot', 0, 1), ('t', 1)]),
              (1, [('h', 0), ('h', 0), ('t', 0)]),
              (2, [('h', 0), ('cx', 0, 1), ('cx', 0, 1), ('h', 0), ('s', 1)]),
              TOF,
              b.expand_rev((3, [('ccx', 0, 1, 2), ('ccx', 0, 1, 2)])),
              (2, [('h', 0), ('t', 0), ('tdg', 0), ('h', 0), ('h', 1)]),
              (3, [('h', 0), ('cx', 0, 1), ('cx', 1, 2), ('rz', 2, 4), ('cx', 1, 2), ('cx', 0, 1), ('h', 0)]),
              (1, [('h', 0), ('x', 0), ('x', 0), ('h', 0)])]
for c in lock_circs:
    rows = [T('row', A(r[0]), *r[1:5], r[5]) for r in b.lockstep(c)]
    add('translate/lockstep', 'Every representation of %s, step by step through optimisation' % pl(C(c)),
        'lockstep(%s,Out)' % pl(C(c)), rows)

# ---------------- L. classical simulation cost (10) ----------------
for c in [(1, [('h', 0), ('h', 0)]), TOF, (2, [('h', 0), ('cnot', 0, 1)]),
          (1, [('h', 0), ('t', 0), ('h', 0)]), (2, [('h', 0), ('h', 1), ('cnot', 0, 1), ('h', 0), ('h', 1)]),
          b.expand_rev((3, [('ccx', 0, 1, 2), ('ccx', 0, 1, 2)])),
          (2, [('h', 0), ('t', 0), ('h', 0), ('h', 0), ('tdg', 0), ('h', 0)]),
          (3, [('h', 0), ('h', 1), ('h', 2)]),
          (1, [('h', 0), ('s', 0), ('h', 0), ('s', 0), ('h', 0)]),
          (2, [('h', 0), ('h', 0), ('h', 1), ('h', 1)])]:
    bb, aa = b.classical_cost(c)
    add('translate/cost', 'Paths to add up classically for %s, before and after optimisation' % pl(C(c)),
        'classical_cost(%s,Out)' % pl(C(c)), T('cost', bb, aa))

# ---------------- M. evaluation (10) ----------------
for p, env in [([(1, (0,)), (4, (0, 1))], [(0, 1), (1, 1)]), ([(3, ()), (5, (1,))], [(0, 0), (1, 1)]),
               ([(4, (0, 1, 2))], [(0, 1), (1, 1), (2, 1)])]:
    envd = dict(env)
    add('poly/eval', 'Value mod 8 of %s at %s' % (pl(P(p)), pl([T('-', a, c) for a, c in env])),
        'peval(%s,%s,Out)' % (pl(P(p)), pl([T('-', a, c) for a, c in env])), b.peval(p, envd))
for a, env in [([(0,), (1,)], [(0, 1), (1, 1)]), ([(), (0, 1)], [(0, 1), (1, 1)])]:
    envd = dict(env)
    add('anf/eval', 'Value of XOR %s at %s' % (pl(AN(a)), pl([T('-', x, c) for x, c in env])),
        'aeval(%s,%s,Out)' % (pl(AN(a)), pl([T('-', x, c) for x, c in env])), b.aeval(a, envd))
for c, x, y in [((2, [('h', 0), ('h', 1), ('cnot', 0, 1), ('h', 0), ('h', 1)]), 2, 3),
                ((1, [('h', 0), ('t', 0), ('h', 0)]), 1, 1), (TOF, 7, 3),
                (b.expand_rev((4, [('ccx', 0, 1, 3), ('cx', 0, 1), ('ccx', 1, 2, 3), ('cx', 1, 2), ('cx', 0, 1)])), 7, 15),
                ((3, [('h', 0), ('h', 1), ('h', 2)]), 0, 5)]:
    add('pathsum/amplitude', 'Amplitude <%d|U|%d> of %s from its paths' % (y, x, pl(C(c))),
        'pathsum(%s,PS), ps_amplitude(PS,%d,%d,Out)' % (pl(C(c)), x, y), E(b.ps_amplitude(b.pathsum(c), x, y)))

# ---------------- N. experiments and proofs (5) ----------------
add('experiment/bench', 'Paths and T-count over 30 random 3-qubit circuits, before and after optimisation',
    'bench(Out)', T('bench', *b.bench()))
add('experiment/bench', 'The same over 20 random 2-qubit circuits of 10 gates (seed 5)',
    'bench(20,5,2,10,Out)', T('bench', *b.bench(20, 5, 2, 10)))
ok, tot = b.adder_bench()
add('experiment/adder', 'Reversible classical programs that survive classical -> quantum -> classical',
    'adder_bench(Out)', T('ok', ok, tot))
pp, pt = b.prove_bilingual()
add('proofs/exhaustive', 'Every 1-qubit circuit up to 5 gates and 2-qubit circuit up to 3 gates: path sum and every optimisation step exact',
    'prove_bilingual(Out)', T('checked', pp, pt))
add('proofs/toffoli', 'The 7-T Toffoli circuit is exactly the classical Toffoli (y2 = x2 xor x0 x1)',
    "expand_rev(c(3,[ccx(0,1,2)]),Q), ( to_classical(Q,fn(O,[])) -> anf_table(O,3,Out) ; Out = none )",
    b.anf_table(b.to_classical(TOF)[0], 3))

assert len(pairs) == 200, len(pairs)

# ---------------- write ----------------
with open(os.path.join(ROOT, 'tests', 'bi_pairs.pl'), 'w') as f:
    f.write('''/*  bi_pairs.pl -- 200 input/output pairs for thermomagic/bilingual.
    Generated by reference/make_bi_pairs.py from the Python reference model.
    Run: swipl -q -g run_tests -t halt thermomagic/bilingual/tests/bi_pairs.pl
    io(Id, Category, Title, Goal, Out, Expected): Goal must bind Out to Expected. */

:- ensure_loaded('../bilingual').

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
        f.write('io(%d, %s, %s, (%s), Out, %s).\n' % (i, q(cat), q(title), goal, exp))

with open(os.path.join(ROOT, 'bi_pairs.md'), 'w') as f:
    f.write('# thermomagic/bilingual: 200 input/output pairs\n\n'
            'Generated by `reference/make_bi_pairs.py`. Run them with\n'
            '`swipl -q -g run_tests -t halt thermomagic/bilingual/tests/bi_pairs.pl`.\n\n'
            '| # | Category | Query | Expected |\n|---|---|---|---|\n')
    for i, (cat, title, goal, exp) in enumerate(pairs, 1):
        cell = lambda s: s.replace('|', '\\|')
        f.write('| %d | %s | %s<br>`%s` | `%s` |\n' % (i, cat, cell(title), cell(goal), cell(exp)))
print(len(pairs), 'pairs written')
