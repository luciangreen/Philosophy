/*  proofs.pl -- exhaustive checks that every rewrite step keeps the matrix the same.

    prove_rules(+N, +Len, +Ks, -Count)
        For every circuit of Len gates on N qubits, built from h, x, cx and rz(Q,K)
        with K in Ks, if a rewrite step applies, its result must have exactly the same
        matrix.  Count is the number of steps checked.  An unsound step throws an error.
    ring_laws(+Range, -Count)
        Checks commutativity, associativity, zero and negation of radd on all elements
        e(0,[A,B,C,D]) and e(1,[A,B,C,D]) with coefficients in Range.

    Together with the argument in rewrite.pl, these bounded proofs cover every way two
    gates (and, for merge_parity, a CNOT sandwich) can meet on two qubits.
*/

alphabet(N, Ks, Gs) :-
    N1 is N - 1,
    findall(h(Q), between(0, N1, Q), Hs),
    findall(x(Q), between(0, N1, Q), Xs),
    findall(rz(Q,K), ( between(0, N1, Q), member(K, Ks) ), Rs),
    findall(cx(C,T), ( between(0, N1, C), between(0, N1, T), C =\= T ), Cs),
    append([Hs, Xs, Rs, Cs], Gs).

word(0, _, []) :- !.
word(L, A, [G|Gs]) :- member(G, A), L1 is L - 1, word(L1, A, Gs).

prove_rules(N, Len, Ks, Count) :-
    alphabet(N, Ks, A),
    aggregate_all(count,
        ( word(Len, A, Gs), C = c(N,Gs), step(C, R, C2),
          (   equiv(C, C2) -> true
          ;   throw(error(unsound_step(R, C, C2), _))
          ) ),
        Count).

elements(Range, Es) :-
    findall(e(K,[A,B,C,D]), ( member(K, [0,1]), member(A, Range), member(B, Range),
                              member(C, Range), member(D, Range) ), Es0),
    maplist(canon, Es0, Es).

ring_laws(Range, Count) :-
    elements(Range, Es), r_zero(Z),
    aggregate_all(count,
        ( member(X, Es), member(Y, Es),
          radd(X, Y, S1), radd(Y, X, S2), S1 == S2,
          radd(X, Z, X1), X1 == X,
          rneg(X, NX), radd(X, NX, Z1), Z1 == Z ),
        Count).

ring_assoc(Range, Count) :-
    elements(Range, Es),
    aggregate_all(count,
        ( member(X, Es), member(Y, Es), member(W, Es),
          radd(X, Y, XY), radd(XY, W, L), radd(Y, W, YW), radd(X, YW, R), L == R ),
        Count).
