/*  ring.pl -- exact arithmetic in Z[w]/sqrt(2)^k, where w = e^(i*pi/4).

    An element is e(K, [A0,A1,A2,A3]) and means (A0 + A1 w + A2 w^2 + A3 w^3) / sqrt(2)^K.
    Every entry of a Clifford+T circuit's matrix has this form, so two circuits can be
    compared exactly, with no floating point.

    Facts used:  w^4 = -1,  sqrt(2) = w - w^3.
    Canonical form: K is as small as possible (the numerator is not divisible by sqrt(2)),
    and zero is e(0,[0,0,0,0]).  Equal numbers have identical canonical forms, so ==
    decides equality.
*/

r_zero(e(0,[0,0,0,0])).
r_one(e(0,[1,0,0,0])).

% multiply the numerator by w
mulw([A,B,C,D], [ND,A,B,C]) :- ND is -D.

% multiply the numerator by w^K
mulwk(X, K, Y) :- K1 is K mod 8, mulwk_(K1, X, Y).
mulwk_(0, X, X) :- !.
mulwk_(K, X, Y) :- mulw(X, X1), K1 is K - 1, mulwk_(K1, X1, Y).

vadd([], [], []).
vadd([A|As], [B|Bs], [C|Cs]) :- C is A + B, vadd(As, Bs, Cs).

vneg([], []).
vneg([A|As], [B|Bs]) :- B is -A, vneg(As, Bs).

% multiply the numerator by sqrt(2) = w - w^3
times_sqrt2(X, Y) :- mulw(X, A), mulwk(X, 3, B), vneg(B, NB), vadd(A, NB, Y).

scale(X, 0, X) :- !.
scale(X, N, Y) :- times_sqrt2(X, X1), N1 is N - 1, scale(X1, N1, Y).

all_zero([]).
all_zero([0|Xs]) :- all_zero(Xs).

all_even([]).
all_even([X|Xs]) :- 0 =:= X mod 2, all_even(Xs).

halve([], []).
halve([X|Xs], [Y|Ys]) :- Y is X // 2, halve(Xs, Ys).

canon(e(_, X), e(0,[0,0,0,0])) :- all_zero(X), !.
canon(e(K, X), E) :-
    K > 0, times_sqrt2(X, Y), all_even(Y), !,
    halve(Y, Z), K1 is K - 1, canon(e(K1, Z), E).
canon(E, E).

radd(e(K1,X1), e(K2,X2), E) :-
    K is max(K1, K2), D1 is K - K1, D2 is K - K2,
    scale(X1, D1, Y1), scale(X2, D2, Y2), vadd(Y1, Y2, S),
    canon(e(K, S), E).

rneg(e(K,X), e(K,Y)) :- vneg(X, Y).

% multiply an element by w^N
rmulw(e(K,X), N, E) :- mulwk(X, N, Y), canon(e(K,Y), E).

% Hadamard on a pair of amplitudes: ((a0+a1)/sqrt2, (a0-a1)/sqrt2)
h_pair(A0, A1, B0, B1) :-
    radd(A0, A1, e(K1,S)), rneg(A1, N1), radd(A0, N1, e(K2,D)),
    Ks is K1 + 1, canon(e(Ks,S), B0),
    Kd is K2 + 1, canon(e(Kd,D), B1).
