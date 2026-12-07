/*  resynth.pl -- rebuilding classical circuits (and classical regions) more cheaply.

    A circuit whose path sum has no paths left is classical (bilingual/translate.pl):
    outputs y = A x xor b and a phase polynomial.  It is rebuilt as
      * the linear part A by a shortest CNOT circuit (breadth-first search over all
        invertible 0/1 matrices, n <= 4; every shortest circuit up to 32 is tried);
      * each phase term on a parity, as rz on a wire at a moment it carries that parity,
        or else as a CNOT gadget; the phase polynomial is first rewritten with relations
        that are zero mod 8, 4(a + b + a^b) and 2(a + b + c - a^b - a^c - b^c + a^b^c),
        to the cheapest form for the parities that the CNOT circuit passes through;
      * X gates placed once, at the best moment (an X flips a wire, so a phase on it changes
        sign and adds a constant).
    Every candidate is simplified and the cheapest is kept; the optimiser keeps it only if
    it is cheaper than the circuit and has exactly the same matrix.
*/

% ---------- phase polynomial -> parities ----------
mask_of(S, M) :- foldl([Q,A0,A]>>(A is A0 \/ (1 << Q)), S, 0, M).

nonempty_subset(M, S) :- sub_list(M, S), S \== [].
sub_list([], []).
sub_list([X|Xs], [X|Ys]) :- sub_list(Xs, Ys).
sub_list([_|Xs], Ys) :- sub_list(Xs, Ys).

assoc_addmod(K, A, T0, T) :-
    ( get_assoc(K, T0, V0) -> true ; V0 = 0 ),
    V is (V0 + A) mod 8, put_assoc(K, T0, V, T).

% to_parity(+Phase, -Const, -Terms): Terms is an assoc Mask -> coefficient mod 8
to_parity(P, Const, Terms) :-
    empty_assoc(E0),
    foldl(par_term, P, c(0, E0), c(Const, Terms)).
par_term(C-[], c(K0, T), c(K, T)) :- !, K is (K0 + C) mod 8.
par_term(C-M, c(K, T0), c(K, T)) :-
    length(M, D), F is 1 << (D - 1), C mod F =:= 0, A is C // F,
    findall(S, nonempty_subset(M, S), Ss),
    foldl(par_sub(A), Ss, T0, T).
par_sub(A, S, T0, T) :-
    length(S, R), ( R mod 2 =:= 1 -> X = A ; X is -A ),
    mask_of(S, Mk), assoc_addmod(Mk, X, T0, T).

% ---------- cheapest equivalent phase polynomial ----------
pcost(D, Avail, C) :-
    assoc_to_list(D, L),
    aggregate_all(sum(X), ( member(M-A, L), A mod 8 =\= 0,
                            ( A mod 2 =:= 1 -> G = 4 ; G = 1 ),
                            ( memberchk(M, Avail) -> W = 0 ; W is 2*(popcount(M) - 1) ),
                            X is G + W ), C).

relations(N, R4, R2) :-
    Max is (1 << N) - 1,
    findall([A-4, B-4, X-4], ( between(1, Max, A), between(1, Max, B), A < B, X is A xor B ), R4),
    findall(R, ( between(1, Max, A), between(1, Max, B), between(1, Max, C), A < B, B < C,
                 AB is A xor B, AC is A xor C, BC is B xor C, ABC is AB xor C,
                 sort([A,B,C,AB,AC,BC,ABC], S7), length(S7, 7),
                 ( R = [A-2,B-2,C-2,AB-6,AC-6,BC-6,ABC-2]
                 ; R = [A-6,B-6,C-6,AB-2,AC-2,BC-2,ABC-6] ) ), R2).

apply_rel(D, R, D2) :- foldl([M-A,T0,T]>>assoc_addmod(M, A, T0, T), R, D, D2).

improve_parity(T0, N, Avail, Out) :-
    relations(N, R4, R2), append(R4, R2, Rs),
    imp_loop(T0, R4, Rs, Avail, T),
    assoc_to_list(T, L), include([_-A]>>(A mod 8 =\= 0), L, Out).

imp_loop(D, R4, Rs, Avail, Out) :-
    pcost(D, Avail, C0),
    foldl(try_rel(D, Avail), Rs, b(C0, none), b(C1, BD1)),
    (   BD1 == none
    ->  foldl(try_rel2(D, R4, Avail), R4, b(C1, none), b(_, BD))
    ;   BD = BD1
    ),
    (   BD == none -> Out = D ; imp_loop(BD, R4, Rs, Avail, Out) ).

try_rel(D, Avail, R, b(C, BD), Out) :-
    apply_rel(D, R, D2), pcost(D2, Avail, C2),
    ( C2 < C -> Out = b(C2, D2) ; Out = b(C, BD) ).
try_rel2(D, R4, Avail, R, B0, B) :-
    apply_rel(D, R, D1), foldl(try_rel(D1, Avail), R4, B0, B).

% ---------- shortest CNOT circuits ----------
lin_table(N, T) :- lin_cache(N, T), !.
lin_table(N, T) :-
    N1 is N - 1, findall(R, ( between(0, N1, Q), R is 1 << Q ), Start),
    list_to_assoc([Start-[]], T0),
    lin_bfs([Start], [], N, T0, T), assertz(lin_cache(N, T)).

lin_bfs([], [], _, T, T) :- !.
lin_bfs([], Back, N, T0, T) :- !, reverse(Back, Q), lin_bfs(Q, [], N, T0, T).
lin_bfs([M|Q], Back, N, T0, T) :-
    get_assoc(M, T0, Path), N1 is N - 1,
    findall(cx(C,TT)-M2, ( between(0, N1, C), between(0, N1, TT), C =\= TT,
                           lin_apply(M, C, TT, M2) ), Succ),
    foldl(lin_add(Path), Succ, s(Back, T0), s(Back2, T1)),
    lin_bfs(Q, Back2, N, T1, T).
lin_add(Path, G-M2, s(B, T0), s(B2, T)) :-
    (   get_assoc(M2, T0, _) -> B2 = B, T = T0
    ;   append(Path, [G], P2), put_assoc(M2, T0, P2, T), B2 = [M2|B]
    ).
lin_apply(M, C, TT, M2) :- nth0(C, M, RC), nth0(TT, M, RT), R is RT xor RC, replace_at(M, TT, R, M2).

shortest_lins(N, Rows, Lins) :-
    lin_table(N, T), findall(P, limit(32, lin_back(N, T, Rows, [], P)), Lins).
lin_back(N, T, M, Suf, P) :-
    get_assoc(M, T, Path), length(Path, D),
    (   D =:= 0 -> P = Suf
    ;   D1 is D - 1, N1 is N - 1,
        between(0, N1, C), between(0, N1, TT), C =\= TT,
        lin_apply(M, C, TT, Pm), get_assoc(Pm, T, PP), length(PP, D1),
        lin_back(N, T, Pm, [cx(C,TT)|Suf], P)
    ).

% ---------- rebuilding ----------
affine_rows(Outs, Rows, Bits) :- maplist(affine_row, Outs, Rows, Bits).
affine_row(A, Mask, Bit) :- foldl(aff_m, A, 0-0, Mask-Bit).
aff_m([], M-B, M-B2) :- !, B2 is B xor 1.
aff_m([Q], M-B, M2-B) :- !, M2 is M \/ (1 << Q).

gadget(N, Mask-K, Gs) :-
    N1 is N - 1, findall(Q, ( between(0, N1, Q), Mask >> Q /\ 1 =:= 1 ), [S0|Ss]),
    findall(cx(Q,S0), member(Q, Ss), P), reverse(P, RP),
    append([P, [rz(S0,K)], RP], Gs).

% cand(+N, +Lin, +Terms, +Const, +Bits, +J, +A, -C): one way of building the circuit
cand(N, Lin, Terms, Const, Bits, J, A, C) :-
    N1 is N - 1, findall(R, ( between(0, N1, Q), R is 1 << Q ), Cur0),
    findall(0, between(0, N1, _), Cb0),
    length(Lin, L),
    numlist(0, L, Stages),
    foldl(stage(N, Lin, J, A), Stages, st(Terms, Cur0, Cb0, Const, []), st(Pend, _, Cb, C0, RevGs)),
    reverse(RevGs, Gs),
    maplist(gadget(N), Pend, Pre0), append(Pre0, Pre),
    findall(x(Q), ( between(0, N1, Q), nth0(Q, Bits, B), nth0(Q, Cb, X), B =\= X ), Xs),
    (   C0 =:= 0 -> Fix = [] ; Fix = [rz(0,C0), x(0), rz(0,C0), x(0)] ),
    append([Pre, Gs, Xs, Fix], All),
    simplify(c(N, All), _, C1),
    (   C0 =:= 0 -> C = C1 ; ph_loop(C1, C) ).

% a leftover global phase is cheaper to absorb into single-qubit runs than as a gadget
ph_loop(C0, C) :- ( peephole1(C0, R) -> simplify(R, _, C1), ph_loop(C1, C) ; C = C0 ).

stage(N, Lin, J, A, St, S0, S) :-
    emit(N, S0, S1),
    (   St =:= J, A =\= 0 -> xlayer(N, A, S1, S2), emit(N, S2, S3) ; S3 = S1 ),
    (   nth0(St, Lin, G) -> lin_step(G, S3, S) ; S = S3 ).

emit(N, S0, S) :- N1 is N - 1, numlist(0, N1, Qs), foldl(emit_q, Qs, S0, S).
emit_q(Q, st(P, Cur, Cb, C0, Gs), S) :-
    nth0(Q, Cur, M),
    (   selectchk(M-K, P, P2)
    ->  nth0(Q, Cb, B),
        (   B =:= 1 -> K2 is (-K) mod 8, C1 is (C0 + K) mod 8, S = st(P2, Cur, Cb, C1, [rz(Q,K2)|Gs])
        ;   S = st(P2, Cur, Cb, C0, [rz(Q,K)|Gs])
        )
    ;   S = st(P, Cur, Cb, C0, Gs)
    ).

xlayer(N, A, st(P, Cur, Cb, C0, Gs), st(P, Cur, Cb2, C0, Gs2)) :-
    N1 is N - 1, numlist(0, N1, Qs), foldl(xq(A), Qs, Cb-Gs, Cb2-Gs2).
xq(A, Q, Cb-Gs, Cb2-Gs2) :-
    (   A >> Q /\ 1 =:= 1
    ->  nth0(Q, Cb, B), B2 is B xor 1, replace_at(Cb, Q, B2, Cb2), Gs2 = [x(Q)|Gs]
    ;   Cb2 = Cb, Gs2 = Gs
    ).

lin_step(cx(C,T), st(P, Cur, Cb, C0, Gs), st(P, Cur2, Cb2, C0, [cx(C,T)|Gs])) :-
    nth0(C, Cur, MC), nth0(T, Cur, MT), M2 is MT xor MC, replace_at(Cur, T, M2, Cur2),
    nth0(C, Cb, BC), nth0(T, Cb, BT), B2 is BT xor BC, replace_at(Cb, T, B2, Cb2).

avail(N, Lin, Avail) :-
    N1 is N - 1, findall(R, ( between(0, N1, Q), R is 1 << Q ), Cur0),
    foldl([cx(C,T),Cur-Av,Cur2-Av2]>>( nth0(C, Cur, MC), nth0(T, Cur, MT), M2 is MT xor MC,
                                        replace_at(Cur, T, M2, Cur2), append(Av, Cur2, Av2) ),
          Lin, Cur0-Cur0, _-Av0),
    sort(Av0, Avail).

% resynth(+C, -Best): C rebuilt as cheaply as these constructions allow (n <= 4)
resynth(C, Best) :-
    C = c(N, _), N =< 4,
    to_classical(C, fn(Outs, Phase)),
    affine_rows(Outs, Rows, Bits),
    to_parity(Phase, Const, T0),
    shortest_lins(N, Rows, Lins),
    Amax is (1 << N) - 1,
    foldl(rs_lin(N, T0, Const, Bits, Amax), Lins, none, Best),
    Best \== none.

rs_lin(N, T0, Const, Bits, Amax, Lin, B0, B) :-
    avail(N, Lin, Av), improve_parity(T0, N, Av, Terms),
    length(Lin, L),
    findall(J-A, ( between(0, L, J), between(0, Amax, A) ), JAs),
    foldl(rs_cand(N, Lin, Terms, Const, Bits), JAs, B0, B).

rs_cand(N, Lin, Terms, Const, Bits, J-A, B0, B) :-
    cand(N, Lin, Terms, Const, Bits, J, A, C),
    (   B0 == none -> B = C
    ;   energy(C, E), energy(B0, E0), ( E < E0 -> B = C ; B = B0 )
    ).
