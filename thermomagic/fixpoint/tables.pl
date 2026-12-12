/*  tables.pl -- exact optimal circuit tables, and the omega rule for path sums.

    opt_table(N, Emax, T): every N-qubit unitary that some circuit of energy <= Emax makes,
    mapped to the cheapest such circuit (energy = gates + 3 x T gates).  Built by Dijkstra's
    algorithm over exact matrices (ring.pl), so a lookup is a proof of optimality up to Emax.
    Ties are broken by the order circuits are found, as in reference/fixpoint_ref.py.
*/

:- use_module(library(heaps)).
:- use_module(library(assoc)).

:- dynamic bound1/1, bound2/1, table_cache/3, lin_cache/2.
bound1(9).
bound2(5).

set_bound2(B) :- retractall(bound2(_)), assertz(bound2(B)).

% ---------- gates and costs ----------
fx_gates(N, Gs) :-
    N1 is N - 1,
    findall(G, ( between(0, N1, Q),
                 ( G = h(Q) ; G = x(Q) ; between(1, 7, K), G = rz(Q,K) ) ), G1),
    findall(cx(C,T), ( between(0, N1, C), between(0, N1, T), C =\= T ), G2),
    append(G1, G2, Gs).

gcost(rz(_,K), 4) :- 1 =:= K mod 2, !.
gcost(_, 1).

apply_col(G, Col, New) :- apply_gate(Col, G, New).

% ---------- Dijkstra ----------
build_table(N, Emax, Best) :-
    fx_gates(N, G), unitary(c(N,[]), U0),
    list_to_assoc([U0-(0-[])], B0),
    singleton_heap(H0, p(0,0), U0-[]),
    dijk(H0, G, Emax, 0, B0, Best).

dijk(H, G, Emax, Cnt, B, Best) :-
    (   get_from_heap(H, p(E,_), U-Gs, H1)
    ->  get_assoc(U, B, E0-_),
        (   E0 < E
        ->  dijk(H1, G, Emax, Cnt, B, Best)
        ;   foldl(relax(U, E, Gs, Emax), G, s(H1,Cnt,B), s(H2,Cnt2,B2)),
            dijk(H2, G, Emax, Cnt2, B2, Best)
        )
    ;   Best = B
    ).

relax(U, E, Gs, Emax, G1, s(H,C,B), Out) :-
    gcost(G1, GC), E2 is E + GC,
    (   E2 > Emax -> Out = s(H,C,B)
    ;   maplist(apply_col(G1), U, U2),
        (   get_assoc(U2, B, E3-_), E3 =< E2
        ->  Out = s(H,C,B)
        ;   append(Gs, [G1], Gs2), put_assoc(U2, B, E2-Gs2, B2),
            C2 is C + 1, add_to_heap(H, p(E2,C2), U2-Gs2, H2),
            Out = s(H2,C2,B2)
        )
    ).

opt_table(N, E, T) :- table_cache(N, E, T), !.
opt_table(N, E, T) :- build_table(N, E, T), assertz(table_cache(N, E, T)).

table_size(N, E, S) :- opt_table(N, E, T), assoc_to_keys(T, Ks), length(Ks, S).

% opt_circuit(+C, -Opt): the cheapest circuit with exactly C's matrix, if within the table
opt_circuit(c(N,Gs), c(N,Opt)) :-
    ( N =:= 1 -> bound1(E) ; bound2(E) ),
    opt_table(N, E, T), unitary(c(N,Gs), U), get_assoc(U, T, _-Opt).

phase_mul(U, P, U2) :- maplist(maplist(rmulw_p(P)), U, U2).
rmulw_p(P, E, E2) :- rmulw(E, P, E2).

% mapg(+G, +Map, -G2): rename G's qubits by Map, a list of From-To
mapg(G, Map, G2) :-
    G =.. [F|As], wires(G, W), length(W, L), length(Ws, L),
    append(Ws, Rest, As), maplist(mapq(Map), Ws, Ws2),
    append(Ws2, Rest, As2), G2 =.. [F|As2].
mapq(Map, Q, Q2) :- memberchk(Q-Q2, Map).

% ---------- path sums: the omega rule ----------
% v in no output, one phase term 2v or 6v, every other term with v has coefficient 4:
%   sum_v w^(2v) (-1)^(vQ) = sqrt2 w^(1 + 6Q)   and   sum_v w^(6v) (-1)^(vQ) = sqrt2 w^(7 + 2Q).
try_omega(ps(N, K, Vs, P, O), V, omega(V), ps(N, K2, Vs2, P2, O)) :-
    \+ in_outs(V, O),
    include(has_var(V), P, VT),
    include(lin_term(V), VT, [C-[V]]), memberchk(C, [2,6]),
    exclude(lin_term(V), VT, R4),
    forall(member(C4-_, R4), C4 =:= 4),
    findall(M2, ( member(_-M, R4), mremove(M, V, M2) ), Ms), anorm(Ms, Q),
    exclude(has_var(V), P, Rest), arith(Q, AQ),
    (   C =:= 2 -> pscale(6, AQ, S), padd([1-[]], S, Add)
    ;   pscale(2, AQ, S), padd([7-[]], S, Add)
    ),
    padd(Rest, Add, P2), K2 is K - 1, exclude(==(V), Vs, Vs2).

lin_term(V, _-[V]).

step_full(PS, R, PS2) :- ps_step(PS, R, PS2), !.
step_full(PS, R, PS2) :- PS = ps(_,_,Vs,_,_), member(V, Vs), try_omega(PS, V, R, PS2), !.

% reduce_full(+PS, -Rules, -F): elim, hh and omega until none applies, each step proved
reduce_full(PS, Rules, F) :- ps_matrix(PS, M0), red_f(PS, M0, Rules, F).
red_f(PS, M0, [R|Rs], F) :-
    step_full(PS, R, PS2), !,
    ps_matrix(PS2, M2),
    (   M2 == M0 -> true ; throw(error(unsound_path_step(R, PS, PS2), _)) ),
    red_f(PS2, M0, Rs, F).
red_f(PS, _, [], PS).
