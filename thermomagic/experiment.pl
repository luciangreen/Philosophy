/*  experiment.pl -- deterministic experiments (the same generator as reference/thermomagic_ref.py).

    experiment(-hits(Surface, Compressed, NormalForm, Exact))
        12 random 2-qubit circuits of 6 gates form a library.  60 queries are library
        circuits disguised by 3 random identity insertions (H H, rz(a) rz(8-a), CX CX).
        Each method must return the original circuit.
    tcount_benchmark(-Before, -After)
        40 random 3-qubit cx/rz circuits of 14 gates: total T-count before and after
        proven simplification.
*/

lcg(S, S2) :- S2 is (S*1103515245 + 12345) mod 2147483648.
rand_below(S, N, R, S2) :- lcg(S, S2), R is (S2 // 65536) mod N.

random_circuit(Seed, N, Len, c(N,Gs), S) :- rc(Len, N, Seed, Gs, S).
rc(0, _, S, [], S) :- !.
rc(L, N, S0, [G|Gs], S) :-
    rand_below(S0, 4, Kind, S1), rand_below(S1, N, Q, S2),
    rgate(Kind, Q, N, S2, G, S3),
    L1 is L - 1, rc(L1, N, S3, Gs, S).

rgate(0, Q, _, S, h(Q), S) :- !.
rgate(1, Q, _, S0, rz(Q,K), S) :- !, rand_below(S0, 7, K0, S), K is K0 + 1.
rgate(_, Q, N, S0, cx(Q,T), S) :- N1 is N - 1, rand_below(S0, N1, D, S), T is (Q + D + 1) mod N.

disguise(C, Seed, Edits, Out, S) :- dis(Edits, C, Seed, Out, S).
dis(0, C, S, C, S) :- !.
dis(E, c(N,Gs), S0, Out, S) :-
    rand_below(S0, 3, Kind, S1), length(Gs, L), L1 is L + 1,
    rand_below(S1, L1, Pos, S2), rand_below(S2, N, Q, S3),
    ins(Kind, Q, N, S3, Ins, S4),
    length(Pre, Pos), append(Pre, Post, Gs), append([Pre, Ins, Post], Gs2),
    E1 is E - 1, dis(E1, c(N,Gs2), S4, Out, S).

ins(0, Q, _, S, [h(Q),h(Q)], S) :- !.
ins(1, Q, _, S0, [rz(Q,A),rz(Q,B)], S) :- !, rand_below(S0, 7, A0, S), A is A0 + 1, B is 8 - A.
ins(_, Q, N, S0, [cx(Q,T),cx(Q,T)], S) :- N1 is N - 1, rand_below(S0, N1, D, S), T is (Q + D + 1) mod N.

build_lib(I, Size, _, _, S, [], S) :- I >= Size, !.
build_lib(I, Size, N, Len, S0, [Name-C|Lib], S) :-
    random_circuit(S0, N, Len, C, S1), format(atom(Name), 'c~w', [I]),
    I1 is I + 1, build_lib(I1, Size, N, Len, S1, Lib, S).

experiment(Hits) :- experiment(12, 60, 7, 2, 6, 3, Hits).
experiment(Size, Queries, Seed, N, Len, Edits, Hits) :-
    build_lib(0, Size, N, Len, Seed, Lib, S),
    queries(Queries, Size, Edits, Lib, S, hits(0,0,0,0), Hits).

queries(0, _, _, _, _, H, H) :- !.
queries(K, Size, Edits, Lib, S0, hits(A0,B0,N0,C0), H) :-
    rand_below(S0, Size, Idx, S1), nth0(Idx, Lib, TName-Target),
    disguise(Target, S1, Edits, Q, S2),
    ( retrieve_surface(Q, Lib, TName) -> A is A0 + 1 ; A = A0 ),
    ( retrieve_compressed(Q, Lib, TName) -> B is B0 + 1 ; B = B0 ),
    ( retrieve_normal_form(Q, Lib, TName) -> N is N0 + 1 ; N = N0 ),
    ( retrieve_exact(Q, Lib, Ns), memberchk(TName, Ns) -> C is C0 + 1 ; C = C0 ),
    K1 is K - 1, queries(K1, Size, Edits, Lib, S2, hits(A,B,N,C), H).

tcount_benchmark(Before, After) :- tcount_benchmark(40, 11, 3, 14, Before, After).
tcount_benchmark(Trials, Seed, N, Len, Before, After) :- tb(Trials, Seed, N, Len, 0, 0, Before, After).
tb(0, _, _, _, B, A, B, A) :- !.
tb(K, S0, N, Len, B0, A0, B, A) :-
    pc(Len, N, S0, Gs, S1), C = c(N,Gs),
    tcount(C, T0), simplify_proved(C, _, F), tcount(F, T1),
    B1 is B0 + T0, A1 is A0 + T1, K1 is K - 1,
    tb(K1, S1, N, Len, B1, A1, B, A).

pc(0, _, S, [], S) :- !.
pc(L, N, S0, [G|Gs], S) :-
    rand_below(S0, 2, Kind, S1), rand_below(S1, N, Q, S2),
    (   Kind =:= 0
    ->  rand_below(S2, 7, K0, S3), K is K0 + 1, G = rz(Q,K)
    ;   N1 is N - 1, rand_below(S2, N1, D, S3), T is (Q + D + 1) mod N, G = cx(Q,T)
    ),
    L1 is L - 1, pc(L1, N, S3, Gs, S).
