# thermomagic

Thermodynamic compression, pure mathematics and magic circuits, in Prolog: proven rewrites that "cool" a circuit to its irreducible magic, drawings of each step, and context finding by compression and by invariants.

| Idea | In the code |
|---|---|
| **Pure mathematics**: exact arithmetic | `ring.pl`: numbers (a + b w + c w² + d w³)/√2ᵏ with w = e^(iπ/4). Every entry of a Clifford+T circuit's matrix has this form, so circuits are compared exactly, with no rounding. |
| **Magic** | `circuit.pl`: the T-count (rz gates with an odd phase). Clifford gates can be simulated efficiently (Gottesman–Knill); the T gates are the part that cannot be compressed away. |
| **Thermodynamic compression** | `rewrite.pl`: energy = gate count + 3 × T-count. Rewrites only lower it. The circuit cools to a form where only its magic is left. |
| **Proofs** | Each rewrite rule is an exact matrix equality (argument in `rewrite.pl`). `simplify_proved/3` checks every step by comparing exact matrices, and `proofs.pl` checks every rule on all small circuits. |
| **Visual transformation** | `render/2` draws a circuit; `trace_frames/2` and `print_trace/1` draw it after every proven step. |
| **Context finding** | `retrieval.pl`: LZ78 compressed size, normalised compression distance (exact fractions), ranking, retrieval by normal form, and retrieval by exact matrix (an invariant). |

## Rewrite rules

| Rule | Effect |
|---|---|
| `drop_identity` | removes `rz(Q,0)` |
| `fuse_phase` | `rz(Q,A) … rz(Q,B)` with nothing on Q between → `rz(Q,(A+B) mod 8)` |
| `cancel_h`, `cancel_x` | `h h`, `x x` on a wire with nothing between → removed |
| `cancel_cx` | `cx(C,T) … cx(C,T)` with nothing on C or T between → removed |
| `merge_parity` | in a run of `cx`/`rz` gates, two `rz` on wires carrying the same XOR of inputs are merged. This lowers the T-count across CNOTs. |

## Use

```
swipl thermomagic/thermomagic.pl
?- print_trace(c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)])).
?- simplify_proved(c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]), Rules, F), tcount(F, T).
?- retrieve_exact(c(2,[t(1),t(0)]), [tpair-c(2,[t(0),t(1)]), ident-c(2,[])], Names).
?- experiment(Hits).
```

Gates: `h(Q)`, `x(Q)`, `cx(C,T)` or `cnot(C,T)`, `rz(Q,K)` (phase w^K on |1⟩), and `t`, `tdg`, `s`, `sdg`, `z`.

## Tests: 200 input/output pairs

```
swipl -q -g run_tests -t halt thermomagic/tests/io_pairs.pl
```

`tests/io_pairs.pl` holds the 200 pairs and the runner, and [`io_pairs.md`](io_pairs.md) shows them. They cover the exact ring, matrices, equivalence, magic and energy, 50 proven simplifications, drawings, compression, ranking, retrieval, the experiments and the exhaustive proofs.

**Status.** SWI-Prolog could not be installed where this was written, so the Prolog has not been run yet. The expected outputs come from `reference/thermomagic_ref.py`, a Python model that follows the Prolog step for step, written by the same author in the same session. In that model, every rewrite step on 1,500 random circuits was checked by exact matrix comparison. Running the test command above is the first check of the Prolog itself.

## Results (from the reference model)

* **Context finding.** 12 random two-qubit circuits; 60 queries, each a library circuit disguised by three identity insertions (H H, rz(a) rz(8−a), CX CX). Correct top-1 retrieval: plain text matching by compression distance **7/60**; the same after proven simplification **40/60**; exact match of the simplified text (normal form) **59/60**; exact matrix **60/60**. In 19 of the 20 misses after simplification, the query had already simplified to exactly the target's text: on short texts, compression distance, not the rewriting, was the weak link.
* **Compression of magic.** 40 random three-qubit cx/rz circuits of 14 gates: total T-count **154 → 76** after proven simplification.

See `experiment.pl` for the deterministic generator (the same one is in the Python model).

## Files

| File | What it is |
|---|---|
| `thermomagic.pl` | loads everything |
| `ring.pl` | exact arithmetic in Z[w]/√2ᵏ |
| `circuit.pl` | gates, exact matrices, equivalence, T-count, energy, drawings, text form |
| `rewrite.pl` | the rules, simplification, proven simplification, step-by-step frames |
| `retrieval.pl` | LZ78, compression distance, ranking, retrieval |
| `experiment.pl` | deterministic experiments |
| `proofs.pl` | exhaustive checks of the rules and the ring |
| `tests/io_pairs.pl`, `io_pairs.md` | the 200 pairs |
| `reference/` | the Python reference model and the script that wrote the pairs |

Part of the Philosophy repository. Lucian Green and Claude Opus 5.5, December 2026.

## Paper

*Thermomagic: Compression, Exact Mathematics and Magic Circuits for Finding Context and Seeing Functions Change with a Socratic Critique* (paper 310) is in `Socratic research PDFs/`. Its plain text, the text before paraphrasing, the paraphraser port and the PDF script are in `paper/`.
