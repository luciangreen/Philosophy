# thermomagic/bilingual: quantum and classical computations in one language

Quantum physics looks very different from classical physics, but written in the same mathematics the two are close. This package uses that idea on circuits. Every quantum circuit is translated into a **path sum**: a classical sum over paths, where each path has a weight and an output that a classical program computes. A classical random computation is the *same* sum over the *same* paths, with positive weights instead of roots of unity. The only difference is that quantum paths can cancel each other (interference).

Once quantum and classical computations are written in one language, they can be translated into each other and optimised together. The rules work on the whole sum, not on neighbouring gates, so they reach further than the gate-by-gate rewrites in `thermomagic`.

| Direction | Predicate | What it does |
|---|---|---|
| quantum → classical | `pathsum/2`, `ps_text/2` | Always works: the circuit becomes a sum of 2^paths classical terms, `U\|x> = sqrt2^(-K) Σ_v w^Phase(x,v) \|Outs(x,v)>`. Phase is a polynomial mod 8; each output is a Boolean (XOR/AND) formula. |
| quantum → classical | `to_classical/2`, `classical_text/2` | When the optimised path sum has no paths left, the circuit *is* a classical program. Its output formulas are printed, e.g. `y2 = x2^x0*x1`. |
| classical → quantum | `expand_rev/2` | A reversible classical program (`x`, `cx`, `ccx`) becomes a Clifford+T circuit. Each Toffoli is the standard 15-gate circuit with 7 T gates. |
| both at once | `prob_rows/3`, `interferes/2` | For one input, each output's quantum probability \|amplitude\|² next to its classical-shadow probability (every H is a fair coin and phases are ignored). Both come from the same paths. |
| both at once, while optimising | `lockstep/2` | For every proven step of thermomagic's simplification, it shows the gates, the T-count, the paths, the paths left after path-sum optimisation, and whether every representation still agrees exactly. |

## Optimising in the classical language

| Rule | Identity used |
|---|---|
| `elim(V)` | v is in no phase term and no output, so Σ_v 1 = 2. Remove v; K drops by 2. |
| `hh(V,U)` | v is in no output, and every phase term with v has coefficient 4, so the phase is P′ + 4·v·Q. Then Σ_v (−1)^(vQ) = 2·[Q = 0]. If Q = u ⊕ R for a path variable u that appears nowhere else in Q, set u = R everywhere and remove u and v. K drops by 2. |

**Proofs.** `reduce_proved/3` adds up the paths after every step and checks that the whole matrix is unchanged, in exact arithmetic (`ring.pl`, no rounding). `agrees/2` checks a path sum against the circuit's matrix. `prove_bilingual/1` checks every 1-qubit circuit of up to 5 gates and every 2-qubit circuit of up to 3 gates: 4,726 circuits. Multilinear forms are unique, so when the phase polynomial comes out as `[]` the phase really is zero for every input.

## What it finds that gate rewriting cannot

| Circuit | thermomagic (gate rewrites) | bilingual (path sum) |
|---|---|---|
| `H Z H` | 3 gates, unchanged | `y0 = 1^x0`: it is NOT, a classical program |
| `H⊗H · CX(0,1) · H⊗H` | 5 gates, unchanged | `y0 = x0^x1; y1 = x1`: a CNOT the other way round |
| Toffoli (15 gates, 7 T) | 15 gates, 7 T | `y2 = x2^x0*x1`, no phase: the classical Toffoli, proved exactly |
| two Toffolis | 30 → 23 gates, T 14 → 4 | `y0 = x0; y1 = x1; y2 = x2`: the identity |

Inside the Toffoli the 7 T gates collapse to a single phase term, `4*x0*x1*v3`, which is a controlled-controlled-Z. This is thermomagic's "cooling" done in the classical language.

## Results (reference model)

* **Random circuits** (`bench/1`): 30 random 3-qubit circuits of 12 gates, using thermomagic's generator. Path variables went from 101 to 71 in total. Adding 2^paths over the circuits, a classical simulation goes from 528 paths per input to 213. The T-count went from 56 to 38 under thermomagic's simplification. 1 of the 30 circuits turned out to be a classical function.
* **Round trips** (`adder_bench/1`): 5 of 5 reversible classical programs went classical → quantum → classical and came back as the same function with no phase. The programs were Toffoli networks, including a one-bit full adder.
* **Lockstep**: in every example, every representation agrees exactly at every optimisation step.

**Limits.** Translating to classical does not make quantum computing classically easy. A classical simulation still adds up 2^(paths left) terms. The paths that remain are those whose signs interfere, and that is where a quantum computer's advantage, if any, would come from. The rules shrink that number; they do not remove it in general.

## Use

```
swipl thermomagic/bilingual/bilingual.pl
?- pathsum(c(1,[h(0),h(0)]), PS), ps_text(PS, T), reduce_proved(PS, R, F), ps_text(F, T2).
?- expand_rev(c(3,[ccx(0,1,2)]), Q), classical_text(Q, Text).
?- prob_rows(c(1,[h(0),z(0),h(0)]), 1, Rows).
?- lockstep(c(2,[h(1),t(1),h(1),h(1),tdg(1),h(1)]), Rows).
?- bench(B), adder_bench(A), prove_bilingual(P).
```

## Tests: 200 input/output pairs

```
swipl -q -g run_tests -t halt thermomagic/bilingual/tests/bi_pairs.pl
```

They are listed in [`bi_pairs.md`](bi_pairs.md). They cover polynomials, XOR forms and substitution, path sums and their text, exact agreement, 25 proven optimisations, matrices and amplitudes, both directions of translation, quantum vs classical probabilities, lockstep, simulation cost, the experiments and the exhaustive proofs.

**Status.** SWI-Prolog could not be installed where this was written, so the Prolog has not been run yet. The expected outputs come from `reference/bilingual_ref.py`, a Python model that follows the Prolog step for step. In that model, path sums and every optimisation step were checked by exact matrix comparison on 1,500 random circuits and on the 4,726 exhaustive ones. Running the test command above will be the first check of the Prolog itself.

## Files

| File | What it is |
|---|---|
| `bilingual.pl` | loads thermomagic and this package; experiments and exhaustive proofs |
| `poly.pl` | polynomials mod 8, XOR (ANF) forms, substitution, evaluation, text |
| `pathsum.pl` | circuit → path sum, adding up paths exactly, the optimisation rules, proven reduction |
| `translate.pl` | classical ↔ quantum, probabilities, lockstep, cost |
| `tests/bi_pairs.pl`, `bi_pairs.md` | the 200 pairs |
| `reference/` | the Python reference model and the pair generator |

Lucian Green and Claude Opus 5.5, December 2026. The path-sum rules follow M. Amy, "Towards Large-scale Functional Verification of Universal Quantum Circuits" (QPL 2018).
