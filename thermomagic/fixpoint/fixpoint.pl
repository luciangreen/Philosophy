/*  fixpoint.pl -- quantum circuit optimisation until no pass finds anything more.

    Load:   swipl thermomagic/fixpoint/fixpoint.pl
    Try:    ?- optimise(c(3,[cx(0,1),h(2),cx(1,2),cx(0,1)]), Log, F).
            ?- optimise(c(2,[x(0),h(0),rz(1,4),cx(1,0)]), Log, F).
            ?- pathsum(c(1,[h(0),s(0),h(0)]), PS), reduce_full(PS, R, F), ps_text(F, T).
            ?- fx_bench(B).
            ?- certify(1, 3, 9, R).
    Tests:  swipl -q -g run_tests -t halt thermomagic/fixpoint/tests/fx_pairs.pl

    optimise/3 repeats, until none applies:
      simplify      thermomagic's proven rewrites (rewrite.pl)
      peephole1     every run of single-qubit gates replaced by the cheapest equal run from
                    the exact table; global phases w^p are moved between runs (a DP over p mod
                    8), so a phase that one run cannot shed is absorbed by another
      peephole2     every two-qubit block replaced by the cheapest equal block from the table,
                    also after moving one gate past gates it commutes with
      resynth       a classical circuit rebuilt (resynth.pl)
      region        a classical region between Hadamards rebuilt (after moving Hadamards past
                    gates on other wires, and Paulis across Hadamards, in six orders)
    Each pass is kept only if it lowers the energy, and each step is checked by comparing
    exact matrices (equiv/2).  The energy falls at every step, so the loop ends.
*/

:- ensure_loaded('../bilingual/bilingual').
:- ensure_loaded(tables).
:- ensure_loaded(resynth).

inf_cost(1000000000).

% ---------- phase-aware single-qubit peephole ----------
runs_of(N, Gs, Runs) :-
    N1 is N - 1,
    findall(Q-Idx, ( between(0, N1, Q), q_runs(Gs, Q, Rs), member(Idx, Rs) ), Runs).

q_runs(Gs, Q, Runs) :- qr(Gs, 0, Q, [], Runs).
qr([], _, _, Cur, Runs) :- ( Cur == [] -> Runs = [] ; reverse(Cur, R), Runs = [R] ).
qr([G|Gs], I, Q, Cur, Runs) :-
    wires(G, W), I1 is I + 1,
    (   memberchk(Q, W)
    ->  (   W = [_] -> qr(Gs, I1, Q, [I|Cur], Runs)
        ;   Cur == [] -> qr(Gs, I1, Q, [], Runs)
        ;   reverse(Cur, R), Runs = [R|Rs], qr(Gs, I1, Q, [], Rs)
        )
    ;   qr(Gs, I1, Q, Cur, Runs)
    ).

run_options(U, Run, Costs, Circs) :-
    bound1(B), opt_table(1, B, T), inf_cost(Inf),
    findall(C-Ci, ( between(0, 7, P), phase_mul(U, P, U2),
                    ( get_assoc(U2, T, C-Ci) -> true ; C = Inf, Ci = none ) ), Ps),
    pairs_keys_values(Ps, Costs0, Circs0),
    (   Run == none -> Costs = Costs0, Circs = Circs0
    ;   energy(c(1,Run), E0), Costs0 = [C0|Cr], Circs0 = [_|Cir],
        (   C0 > E0 -> Costs = [E0|Cr], Circs = [Run|Cir] ; Costs = Costs0, Circs = Circs0 )
    ).

run_item(Gs, Q-Idx, item(Q, Idx, Costs, Circs, E0)) :-
    findall(G2, ( member(I, Idx), nth0(I, Gs, G), mapg(G, [Q-0], G2) ), Run),
    unitary(c(1,Run), U), run_options(U, Run, Costs, Circs), energy(c(1,Run), E0).

peephole1(C, c(N, Out)) :-
    norm(C, c(N, Gs)), runs_of(N, Gs, Runs),
    maplist(run_item(Gs), Runs, Items0),
    unitary(c(1,[]), I), run_options(I, none, Cs, Ci),
    append(Items0, [item(0, none, Cs, Ci, 0)], Items),
    foldl(dp_item, Items, [0-(0-[])], DP),
    memberchk(0-(Best-Choice), DP),
    aggregate_all(sum(E), member(item(_,_,_,_,E), Items), Orig),
    Best < Orig,
    rebuild1(Items, Choice, Gs, Out).

dp_item(item(_,_,Costs,_,_), DP0, DP) :-
    inf_cost(Inf),
    foldl([S-(Cst-Ch), ND0, ND]>>foldl(dp_p(S, Cst, Ch, Costs, Inf), [0,1,2,3,4,5,6,7], ND0, ND),
          DP0, [], DP).
dp_p(S, Cst, Ch, Costs, Inf, P, ND0, ND) :-
    nth0(P, Costs, CP),
    (   CP >= Inf -> ND = ND0
    ;   S2 is (S + P) mod 8, C2 is Cst + CP, append(Ch, [P], Ch2),
        nd_update(ND0, S2, C2, Ch2, ND)
    ).
nd_update([], S, C, Ch, [S-(C-Ch)]).
nd_update([S0-(C0-Ch0)|R], S, C, Ch, Out) :-
    (   S0 =:= S -> ( C0 > C -> Out = [S-(C-Ch)|R] ; Out = [S0-(C0-Ch0)|R] )
    ;   Out = [S0-(C0-Ch0)|R2], nd_update(R, S, C, Ch, R2)
    ).

rebuild1(Items, Choice, Gs, Out) :-
    pairs_items(Items, Choice, Repl, Drop, Tail),
    build_out(Gs, 0, Repl, Drop, Body),
    append(Body, Tail, Out).

pairs_items([], [], [], [], []).
pairs_items([item(Q,Idx,_,Circs,_)|Is], [P|Ps], Repl, Drop, Tail) :-
    nth0(P, Circs, Ci), maplist([G,G2]>>mapg(G, [0-Q], G2), Ci, New),
    pairs_items(Is, Ps, Repl0, Drop0, Tail0),
    (   Idx == none -> Repl = Repl0, Drop = Drop0, Tail = New
    ;   Idx = [I0|_], Repl = [I0-New|Repl0], append(Idx, Drop0, Drop), Tail = Tail0
    ).

build_out([], _, _, _, []).
build_out([G|Gs], I, Repl, Drop, Out) :-
    ( memberchk(I-R, Repl) -> append(R, O1, Out) ; Out = O1 ),
    ( memberchk(I, Drop) -> O1 = O2 ; O1 = [G|O2] ),
    I1 is I + 1, build_out(Gs, I1, Repl, Drop, O2).

% ---------- two-qubit window peephole ----------
blocks2(N, Gs, Bs) :-
    N1 is N - 1,
    findall(b(A,B,Idx), ( between(0, N1, A), between(0, N1, B), A < B,
                          ab_blocks(Gs, A, B, Ls), member(Idx, Ls) ), Bs).

ab_blocks(Gs, A, B, Bs) :- abb(Gs, 0, A, B, [], Bs).
abb([], _, _, _, Cur, Bs) :- ( Cur == [] -> Bs = [] ; reverse(Cur, R), Bs = [R] ).
abb([G|Gs], I, A, B, Cur, Bs) :-
    wires(G, W), I1 is I + 1,
    (   \+ memberchk(A, W), \+ memberchk(B, W) -> abb(Gs, I1, A, B, Cur, Bs)
    ;   forall(member(X, W), memberchk(X, [A,B])) -> abb(Gs, I1, A, B, [I|Cur], Bs)
    ;   Cur == [] -> abb(Gs, I1, A, B, [], Bs)
    ;   reverse(Cur, R), Bs = [R|Rs], abb(Gs, I1, A, B, [], Rs)
    ).

% commute(+G1, +G2): the two gates commute by one of these exact rules
commute(G1, G2) :- wires(G1, W1), wires(G2, W2), \+ ( member(X, W1), memberchk(X, W2) ), !.
commute(rz(_,_), rz(_,_)) :- !.
commute(G1, G2) :-
    (   comm_dir(G1, G2, R) -> R == true
    ;   comm_dir(G2, G1, R) -> R == true
    ).
comm_dir(cx(A1,A2), cx(C1,C2), R) :-
    ( A1 =:= C1, A2 =\= C2 ; A2 =:= C2, A1 =\= C1 ), !,
    ( A1 =\= C2, A2 =\= C1 -> R = true ; R = false ).
comm_dir(cx(A1,_), rz(Q,_), true) :- Q =:= A1, !.
comm_dir(cx(_,A2), x(Q), true) :- Q =:= A2, !.

% moves(+Gs, -Orders): one gate moved as far right, or left, as it commutes
moves(Gs, Os) :-
    length(Gs, L), L1 is L - 1,
    findall(O, ( between(0, L1, I), nth0(I, Gs, G),
                 ( move_right(Gs, I, G, O) ; move_left(Gs, I, G, O) ) ), Os).
move_right(Gs, I, G, O) :-
    far_right(Gs, G, I, J), J > I,
    length(Pre, I), append(Pre, [_|Post], Gs),
    K is J - I, length(Mid, K), append(Mid, Rest, Post),
    append([Pre, Mid, [G], Rest], O).
far_right(Gs, G, J0, J) :-
    (   J1 is J0 + 1, nth0(J1, Gs, G1), commute(G, G1) -> far_right(Gs, G, J1, J) ; J = J0 ).
move_left(Gs, I, G, O) :-
    far_left(Gs, G, I, J), J < I,
    length(A, J), append(A, B, Gs),
    K is I - J, length(Mid, K), append(Mid, [_|Rest], B),
    append([A, [G], Mid, Rest], O).
far_left(Gs, G, J0, J) :-
    (   J0 > 0, J1 is J0 - 1, nth0(J1, Gs, G1), commute(G, G1) -> far_left(Gs, G, J1, J) ; J = J0 ).

% peephole2: in the circuit's own order, or else after moving one commuting gate
peephole2(C, c(N, Out)) :-
    norm(C, c(N, Gs)), N >= 2,
    (   p2_order(N, Gs, Out) -> true
    ;   moves(Gs, Os), member(O, Os), p2_order(N, O, Out), !
    ).

p2_order(N, Gs, Out) :-
    bound2(E2), opt_table(2, E2, T),
    blocks2(N, Gs, Bs),
    member(b(A, B, Idx), Bs),
    findall(G2, ( member(I, Idx), nth0(I, Gs, G), mapg(G, [A-0, B-1], G2) ), Blk),
    unitary(c(2,Blk), U), get_assoc(U, T, E-Opt), energy(c(2,Blk), E0), E < E0, !,
    maplist([G,G2]>>mapg(G, [0-A, 1-B], G2), Opt, Rep),
    Idx = [I0|_],
    build_out(Gs, 0, [I0-Rep], Idx, Out).

% ---------- classical regions between Hadamards ----------
disjoint_g(A, B) :- wires(A, WA), wires(B, WB), \+ ( member(X, WA), memberchk(X, WB) ).
is_h(h(_)).

push_h(Gs, Dir, Out) :- push_pass(Gs, Dir, Gs1, Ch), ( Ch == true -> push_h(Gs1, Dir, Out) ; Out = Gs1 ).
push_pass(Gs, left, Out, Ch) :-
    length(Gs, L), L1 is L - 1, ( L1 >= 1 -> numlist(1, L1, Is) ; Is = [] ),
    foldl(swap_left, Is, Gs-false, Out-Ch).
push_pass(Gs, right, Out, Ch) :-
    length(Gs, L), L2 is L - 2, ( L2 >= 0 -> numlist(0, L2, Is0), reverse(Is0, Is) ; Is = [] ),
    foldl(swap_right, Is, Gs-false, Out-Ch).
swap_left(I, Gs-Ch, Out) :- J is I - 1, swap_if(Gs, I, J, Ch, Out).
swap_right(I, Gs-Ch, Out) :- J is I + 1, swap_if(Gs, I, J, Ch, Out).
swap_if(Gs, I, J, Ch, Out) :-
    nth0(I, Gs, GI), nth0(J, Gs, GJ),
    (   is_h(GI), \+ is_h(GJ), disjoint_g(GI, GJ)
    ->  replace_at(Gs, I, GJ, G1), replace_at(G1, J, GI, G2), Out = G2-true
    ;   Out = Gs-Ch
    ).

% A Pauli next to an H on its wire crosses it: [h,z] = [x,h] and [h,x] = [z,h].
pauli_g(x(Q), Q, rz(Q,4)).
pauli_g(rz(Q,4), Q, x(Q)).

pauli_left(Gs, Out) :- pl_pass(Gs, G1, Ch), ( Ch == true -> pauli_left(G1, Out) ; Out = G1 ).
pl_pass(Gs, Out, Ch) :-
    length(Gs, L), L1 is L - 1, ( L1 >= 1 -> numlist(1, L1, Is) ; Is = [] ),
    foldl(pl_at, Is, Gs-false, Out-Ch).
pl_at(I, Gs-Ch, Out) :-
    J is I - 1, nth0(J, Gs, A), nth0(I, Gs, G),
    (   A = h(Q), pauli_g(G, Q, G2)
    ->  replace_at(Gs, J, G2, G1), replace_at(G1, I, A, G3), Out = G3-true
    ;   Out = Gs-Ch
    ).

pauli_right(Gs, Out) :- pr_pass(Gs, G1, Ch), ( Ch == true -> pauli_right(G1, Out) ; Out = G1 ).
pr_pass(Gs, Out, Ch) :-
    length(Gs, L), L2 is L - 2, ( L2 >= 0 -> numlist(0, L2, Is) ; Is = [] ),
    foldl(pr_at, Is, Gs-false, Out-Ch).
pr_at(I, Gs-Ch, Out) :-
    J is I + 1, nth0(I, Gs, G), nth0(J, Gs, A),
    (   A = h(Q), pauli_g(G, Q, G2)
    ->  replace_at(Gs, I, A, G1), replace_at(G1, J, G2, G3), Out = G3-true
    ;   Out = Gs-Ch
    ).

region(Gs, I, Blk, Rest) :-
    length(Pre, I), append(Pre, Tail, Gs),
    foldl(reg_g, Tail, r([], [], []), r(_, RB, RR)),
    reverse(RB, Blk), reverse(RR, Rest).
reg_g(G, r(Cl, B, R), Out) :-
    wires(G, W),
    (   \+ is_h(G), \+ ( member(X, W), memberchk(X, Cl) )
    ->  Out = r(Cl, [G|B], R)
    ;   append(W, Cl, Cl2), Out = r(Cl2, B, [G|R])
    ).

region_resynth(C, Best) :-
    norm(C, c(N, Gs)), energy(c(N,Gs), E0),
    push_h(Gs, left, O1), push_h(Gs, right, O2),
    pauli_left(O2, O3), push_h(O3, left, O4),
    pauli_right(O1, O5), push_h(O5, right, O6),
    length(Gs, L), L1 is L - 1,
    findall(O-I, ( member(O, [O1, O2, O3, O4, O5, O6]), between(0, L1, I) ), Tries),
    foldl(reg_try(N, E0), Tries, none, Best),
    Best \== none.

reg_try(N, E0, O-I, B0, B) :-
    region(O, I, Blk, Rest), length(Blk, LB),
    (   LB >= 2, resynth(c(N,Blk), c(_, R))
    ->  length(Pre, I), append(Pre, _, O),
        append([Pre, R, Rest], All), simplify(c(N,All), _, Cand), energy(Cand, E),
        (   E < E0, ( B0 == none -> true ; energy(B0, EB), E < EB ) -> B = Cand ; B = B0 )
    ;   B = B0
    ).

% ---------- the fixpoint ----------
opt_step(C, peephole1, R) :- peephole1(C, R), !.
opt_step(C, peephole2, R) :- peephole2(C, R), !.
opt_step(C, resynth, R) :- resynth(C, R), energy(R, E), energy(C, E0), E < E0, !.
opt_step(C, region, R) :- region_resynth(C, R), !.

% optimise(+C, -Log, -F): passes until none lowers the energy; every step proved exact
optimise(C, Log, F) :- norm(C, C1), opt_loop(C1, Log, F).
opt_loop(C0, Log, F) :-
    simplify(C0, _, C),
    (   opt_step(C, R, C2)
    ->  (   equiv(C, C2) -> true ; throw(error(unsound_optimisation(R, C, C2), _)) ),
        Log = [R|Log1], opt_loop(C2, Log1, F)
    ;   Log = [], F = C
    ).

% ---------- experiments ----------
% fx_bench(-[E0,E1,E2, T0,T1,T2, G0,G1,G2]): 30 random 3-qubit circuits of 12 gates (seed 21):
% energy, T-count and gates before, after thermomagic's simplification, after optimise/3.
fx_bench(B) :- fx_bench(30, 21, 3, 12, B).
fx_bench(Trials, Seed, N, Len, [E0,E1,E2,T0,T1,T2,G0,G1,G2]) :-
    fx_loop(Trials, Seed, N, Len, z(0,0,0,0,0,0,0,0,0), z(E0,E1,E2,T0,T1,T2,G0,G1,G2)).
fx_loop(0, _, _, _, Z, Z) :- !.
fx_loop(K, S0, N, Len, z(A0,A1,A2,B0,B1,B2,C0,C1,C2), Out) :-
    random_circuit(S0, N, Len, C, S1),
    norm(C, NC), simplify(C, _, SC), optimise(C, _, OC),
    maplist(energy, [NC,SC,OC], [X0,X1,X2]),
    maplist(tcount, [NC,SC,OC], [Y0,Y1,Y2]),
    maplist([c(_,Gs),L]>>length(Gs, L), [NC,SC,OC], [Z0,Z1,Z2]),
    D0 is A0+X0, D1 is A1+X1, D2 is A2+X2, F0 is B0+Y0, F1 is B1+Y1, F2 is B2+Y2,
    H0 is C0+Z0, H1 is C1+Z1, H2 is C2+Z2,
    K1 is K - 1, fx_loop(K1, S1, N, Len, z(D0,D1,D2,F0,F1,F2,H0,H1,H2), Out).

% certify(+N, +MaxLen, +Emax, -gaps(Circuits, Gaps, BeyondTable)): every N-qubit circuit up
% to MaxLen gates; a gap is a circuit whose optimised energy is above the optimum that the
% exact table of bound Emax proves.
certify(N, MaxLen, Emax, gaps(Tot, Gaps, Unk)) :-
    opt_table(N, Emax, T), fx_gates(N, G),
    findall(C, ( between(0, MaxLen, L), length(Gs, L), maplist(member_of(G), Gs), C = c(N,Gs) ), Cs),
    length(Cs, Tot),
    aggregate_all(count, ( member(C, Cs), unitary(C, U), \+ get_assoc(U, T, _) ), Unk),
    aggregate_all(count, ( member(C, Cs), unitary(C, U), get_assoc(U, T, E-_),
                           optimise(C, _, O), energy(O, EO), EO > E ), Gaps).
