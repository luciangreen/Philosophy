/*  bilingual.pl -- quantum and classical computations as one language, optimised together.

    Load:   swipl thermomagic/bilingual/bilingual.pl
    Try:    ?- pathsum(c(1,[h(0),h(0)]), PS), ps_text(PS, T), reduce_proved(PS, R, F), ps_text(F, T2).
            ?- expand_rev(c(3,[ccx(0,1,2)]), Q), classical_text(Q, Text).
            ?- prob_rows(c(1,[h(0),h(0)]), 0, Rows).
            ?- lockstep(c(2,[h(1),t(1),h(1),h(1),tdg(1),h(1)]), Rows).
            ?- bench(B), adder_bench(A), prove_bilingual(P).
    Tests:  swipl -q -g run_tests -t halt thermomagic/bilingual/tests/bi_pairs.pl
*/

:- ensure_loaded('../thermomagic').
:- ensure_loaded(poly).
:- ensure_loaded(pathsum).
:- ensure_loaded(translate).

% bench(-bench(H0, H1, H2, T0, T1, Classical)):
%   30 random 3-qubit circuits of 12 gates (thermomagic's generator, seed 21).
%   H0 paths variables, H1 after path-sum optimisation, H2 after thermomagic's proven
%   simplification and then path-sum optimisation, T0/T1 T-count before/after
%   simplification, Classical = how many turned out to be classical functions.
bench(B) :- bench(30, 21, 3, 12, B).
bench(Trials, Seed, N, Len, bench(H0, H1, H2, T0, T1, Cl)) :-
    bench_loop(Trials, Seed, N, Len, t(0,0,0,0,0,0), t(H0, H1, H2, T0, T1, Cl)).

bench_loop(0, _, _, _, Acc, Acc) :- !.
bench_loop(I, S0, N, Len, t(A0,A1,A2,A3,A4,A5), Out) :-
    random_circuit(S0, N, Len, C, S1),
    pathsum(C, PS), PS = ps(_,_,Vs,_,_), reduce_ps(PS, _, ps(_,_,Vr,_,_)),
    simplify(C, _, SC), pathsum(SC, PS2), reduce_ps(PS2, _, ps(_,K2,Vr2,_,_)),
    tcount(C, T0), tcount(SC, T1),
    length(Vs, L0), length(Vr, L1), length(Vr2, L2),
    ( Vr2 == [], K2 =:= 0 -> Cl = 1 ; Cl = 0 ),
    B0 is A0 + L0, B1 is A1 + L1, B2 is A2 + L2, B3 is A3 + T0, B4 is A4 + T1, B5 is A5 + Cl,
    I1 is I - 1, bench_loop(I1, S1, N, Len, t(B0,B1,B2,B3,B4,B5), Out).

% adder_bench(-ok(Passed, Total)): reversible classical programs (Toffoli networks,
% including a one-bit full adder) go to Clifford+T and come back as the same function.
adder_programs([ c(3,[ccx(0,1,2)]),
                 c(3,[ccx(0,1,2),ccx(0,1,2)]),
                 c(4,[ccx(0,1,3),cx(0,1),ccx(1,2,3),cx(1,2),cx(0,1)]),
                 c(3,[x(0),ccx(0,1,2),x(0)]),
                 c(4,[ccx(0,1,2),ccx(1,2,3),ccx(0,1,2)]) ]).

adder_bench(ok(P, T)) :-
    adder_programs(Ps), length(Ps, T),
    aggregate_all(count, ( member(R, Ps), round_trip(R) ), P).

% ---------- exhaustive proofs ----------
% Every circuit up to a length over a gate set: the path sum agrees exactly with the
% circuit's matrix, and every optimisation step keeps that matrix (reduce_proved).
gates1([h(0), x(0), rz(0,1), rz(0,2), rz(0,7)]).
gates2([h(0), h(1), x(0), x(1), rz(0,1), rz(1,1), rz(0,2), cx(0,1), cx(1,0)]).

circuit_upto(N, Gates, Max, c(N, Gs)) :-
    between(0, Max, L), length(Gs, L), maplist(member_of(Gates), Gs).
member_of(Gates, G) :- member(G, Gates).

bi_check(C) :-
    pathsum(C, PS), agrees(C, PS),
    catch(reduce_proved(PS, _, F), _, fail),
    unitary(C, U), ps_matrix(F, M), U == M.

% prove_bilingual(-checked(Passed, Total))
prove_bilingual(checked(P, T)) :-
    gates1(G1), gates2(G2),
    findall(C, ( circuit_upto(1, G1, 5, C) ; circuit_upto(2, G2, 3, C) ), Cs),
    length(Cs, T),
    aggregate_all(count, ( member(C, Cs), bi_check(C) ), P).
