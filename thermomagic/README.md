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
| `pqsign.pl` | post-quantum (hash-based) signatures for proof certificates |
| `tests/pq_pairs.pl`, `pq_pairs.md` | 50 pairs for the signatures |
| `tests/io_pairs.pl`, `io_pairs.md` | the 200 pairs |
| `reference/` | the Python reference model and the script that wrote the pairs |

Part of the Philosophy repository. Lucian Green and Claude Opus 5.5, December 2026.

## Post-quantum signed proofs (`pqsign.pl`)

A simplification can be handed to someone else as a **signed certificate**: the starting circuit, the rules applied, the result and a signature. `verify_certificate/2` replays the rules, checks the two matrices are exactly equal, and checks the signature against the signer's public key (a 32-byte Merkle root).

The signatures are **hash-based**, built only from SHA-256: WOTS one-time keys (w = 16, 67 chains) under a Merkle tree of 16 keys, the same design as the stateful schemes XMSS and LMS approved in NIST SP 800-208. Their security rests only on the hash function. Shor's algorithm, which breaks RSA and elliptic curves, does not apply, and Grover's search only halves the security in bits. That is what makes them post-quantum.

```
?- public_root(myseed, Root),
   sign_proof(myseed, 0, c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]), Cert),
   verify_certificate(Root, Cert).
```

* **Stateful:** each of the 16 one-time keys may sign only once. `sign_next/3` tracks used keys and refuses a 17th signature.
* **Teaching code:** it follows XMSS/LMS in structure but not their exact byte encodings, and has not been reviewed. Do not use it to protect anything valuable.
* 50 pairs: `swipl -q -g run_pq_tests -t halt thermomagic/tests/pq_pairs.pl` (expected values from `reference/pqsign_ref.py`; like the rest, not yet run in SWI-Prolog).

## For a new audience (Year 10)

Many recipes make the same cake: "add 2 eggs" and "add 1 egg, then another egg" look different but do the same thing. Programs, and the circuits that instruct quantum computers, are the same, which makes them hard to search for and hard to understand.

* **Cooling.** Hot things settle into calm, low-energy states. We give each circuit an energy (more steps, more energy) and apply tidy-up rules, like "two flips cancel out", that only lower it. The circuit cools to its simplest form, and the program draws each step.
* **Exact maths.** Instead of rounding (0.333…), numbers are kept exactly, so each step is *proved* not to change what the circuit does.
* **Magic.** The steps that give quantum computers their power (T gates) are called magic. They can't be simplified away, so what is left after cooling is the circuit's essential magic, like a fingerprint. Cooling cut the magic about in half in our tests.
* **Result.** Searching for 60 disguised circuits: comparing raw text found 7; comparing cooled forms found 59; comparing what they actually do found 60. Simplify before you compare.
* **Signatures.** A signed certificate lets anyone check who did the simplification and that it is correct, using locks made only from hashing, which quantum computers can't pick quickly.

## Quantum ⇄ classical translation (`bilingual/`)

[`bilingual/`](bilingual/README.md) writes every circuit as a path sum, a classical sum over paths. The same paths with positive weights give the classical random computation, so quantum and classical are translated into each other and optimised together. It proves, for example, that the 7-T Toffoli circuit is exactly the classical function `y2 = x2^x0*x1`, and that two Toffolis are the identity, where gate rewriting stops at 23 gates. It has 200 more pairs: `swipl -q -g run_tests -t halt thermomagic/bilingual/tests/bi_pairs.pl`.

## Optimising until no pass finds more (`fixpoint/`)

[`fixpoint/`](fixpoint/README.md) adds single- and two-qubit peepholes from exact optimal tables, resynthesis of classical circuits and classical regions, and the omega rule. It repeats every pass until none lowers the energy. It then searches for circuits it leaves above the proven optimum, and each gap found led to a new pass. It has 200 more pairs: `swipl -q -g run_tests -t halt thermomagic/fixpoint/tests/fx_pairs.pl`. Paper 312 describes it.

## Paper

*Thermomagic: Compression, Exact Mathematics and Magic Circuits for Finding Context and Seeing Functions Change with a Socratic Critique* (paper 310) is in `Socratic research PDFs/`. Its plain text, the text before paraphrasing, the paraphraser port and the PDF script are in `paper/`.
