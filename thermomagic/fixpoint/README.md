# thermomagic/fixpoint: optimising quantum circuits until no pass finds more

`thermomagic` cools circuits with gate rewrites, and `bilingual` writes them as path sums. This package adds new optimisation passes and repeats all of them until none lowers the energy (gate count + 3 × T-count). It then searches for circuits it still leaves too expensive, using exact tables of optimal circuits as the yardstick. Each gap found suggested a new pass. The loop stopped when the remaining gaps were rare and needed ideas outside this package.

**What "none left" means here.** The result is a fixpoint for this set of passes, not an optimal compiler. Finding the cheapest circuit is intractable in general, and minimising T-count is believed to be hard. The tables certify optimality only up to an energy bound, for the gates H, X, rz(k·π/4) and CNOT.

## The passes

| Pass | What it does | Why it is exact |
|---|---|---|
| `simplify` | thermomagic's rewrites | proven gate identities |
| `peephole1` | Every run of single-qubit gates becomes the cheapest run from an exact table. Global phases w^p are moved between runs (a dynamic program over p mod 8), so a phase one run cannot shed is absorbed by another. | table entries are exact matrix matches |
| `peephole2` | Every two-qubit block becomes the cheapest block from an exact table. | as above |
| `resynth` | A classical circuit (no paths left in its path sum) is rebuilt. Shortest CNOT circuits come from a search over all invertible 0/1 matrices. The phase polynomial is rewritten using relations that are zero mod 8, choosing the parities the CNOTs pass through. X gates are placed at the best moment, and any leftover global phase goes to `peephole1`. | the outputs and phase are the same function |
| `region` | A classical region between Hadamards is rebuilt. Hadamards are first moved past gates on other wires and Paulis across Hadamards ([h,z] = [x,h]), in six orders. | gates on disjoint wires commute; H X = Z H |
| `omega` (path sums) | Σ_v w^(2v)(−1)^(vQ) = √2·w^(1+6Q) removes a path variable. Together with `elim` and `hh`, this completes Amy's rules for Clifford path sums. | algebraic identity |

`optimise/3` keeps a pass only if it lowers the energy, checks every step by comparing exact matrices (`equiv/2`), and stops when no pass applies. The energy is a whole number that falls at every step, so the loop always ends.

## The search for what is left

`reference/certify_run.py` compares the fixpoint with the optimum known from an exact table, built by Dijkstra's algorithm over exact matrices. A circuit "beyond the table" has an optimum above the bound, so it cannot be judged. The rounds went like this:

| Round | Gaps found | New pass that closed them |
|---|---|---|
| thermomagic only | 536 of 7,381 one-qubit circuits (H X H stays, though it equals Z) | `peephole1` |
| + peephole1 | 50 of 8,421 two-qubit circuits (Paulis around CNOTs) | `resynth`, `peephole2` |
| + global phase | T X T = w·X needs a phase moved to another qubit | phase DP in `peephole1` |
| 3 qubits | CNOT identities across three wires | optimal CNOT synthesis, `region` |
| longer circuits | parities not on any wire, X placement, constant phases | relation search, X layer, phase absorption |
| longest samples | Paulis trapped behind Hadamards; a gate blocking a two-qubit block | Pauli moves across H in `region`; commuting moves in `peephole2` |

With every pass in place, the final search found **no gaps**:

| Set | Circuits | Gaps | Beyond the table |
|---|---|---|---|
| all 1-qubit circuits up to 5 gates (table bound 9) | 66,430 | 0 | 1,484 |
| all 2-qubit circuits up to 3 gates (bound 7) | 8,421 | 0 | 1,248 |
| all 3-qubit circuits up to 2 gates (bound 6) | 1,123 | 0 | 96 |
| 12 random samples, 2 and 3 qubits, 3 to 8 gates | 21,000 | 0 | 11,000 |

Nothing is claimed about the 11,000 sampled circuits beyond the tables. The last rounds found new gaps only by sampling longer circuits, so longer samples may well find more.

## Results (reference model)

* **Random circuits** (`fx_bench/1`, 30 random 3-qubit circuits of 12 gates): energy went 528 → 394 under thermomagic → 350 at the fixpoint. T-count went 56 → 38 → 36, and gates 360 → 280 → 242.
* **Path sums**: with `omega`, path variables fell from 101 to 69, against 71 without it. A classical simulation adds up 205 paths instead of 213.

## Use

```
swipl thermomagic/fixpoint/fixpoint.pl
?- optimise(c(3,[cx(0,1),h(2),cx(1,2),cx(0,1)]), Log, F).
?- optimise(c(2,[x(0),h(0),rz(1,4),cx(1,0)]), Log, F).
?- pathsum(c(1,[h(0),s(0),h(0)]), PS), reduce_full(PS, R, F), ps_text(F, T).
?- fx_bench(B), certify(1, 3, 9, G).
?- set_bound2(7).          % a larger two-qubit table (slower to build)
```

The tables are built on first use and cached. The two-qubit table has bound 5 by default, about 9,000 entries. The paper's certification used bound 7 in the Python model.

## Tests: 200 input/output pairs

```
swipl -q -g run_tests -t halt thermomagic/fixpoint/tests/fx_pairs.pl
```

They are listed in [`fx_pairs.md`](fx_pairs.md). They cover the omega rule, table sizes and optimal circuits, both peepholes, parities and relations, shortest CNOT circuits, resynthesis, regions, 59 full optimisations, exactness, the benchmark and two exhaustive certifications.

**Status.** SWI-Prolog could not be installed where this was written, so the Prolog has not been run yet. The expected outputs come from `reference/fixpoint_ref.py`, a Python model that follows the Prolog step for step. In the model every optimisation step is checked by exact matrix comparison. Running the tests above will be the first check of the Prolog itself.

## Files

| File | What it is |
|---|---|
| `fixpoint.pl` | loads thermomagic and bilingual; peepholes, regions, the fixpoint, experiments |
| `tables.pl` | exact optimal tables (Dijkstra), qubit renaming, the omega rule |
| `resynth.pl` | parities, relation search, shortest CNOT circuits, rebuilding classical circuits |
| `tests/fx_pairs.pl`, `fx_pairs.md` | the 200 pairs |
| `reference/` | the Python model, the pair generator and the gap search |

Lucian Green and Claude Opus 5.5, December 2026.
