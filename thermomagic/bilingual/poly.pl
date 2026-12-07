/*  poly.pl -- the classical language that quantum circuits translate into.

    Variables are integers: qubit Q's input is variable Q; path variables are N, N+1, ...
    A monomial is a sorted list of variables (a product of 0/1 values); [] is the constant 1.
    Monomials are ordered by k(Length, Monomial), so smaller products come first.

    Z8 polynomial  (phases, as powers of w = e^(i*pi/4)):
        a sorted list of C-M, C in 1..7, one entry per monomial.  Value mod 8.
    ANF  (algebraic normal form, Boolean values):
        a sorted list of monomials, XORed together.  [] is 0, [[]] is 1.

    Both are unique: a function from {0,1}^n to Z8 (or to {0,1}) has exactly one
    multilinear form, so == decides equality of the functions.
*/

:- use_module(library(lists)).
:- use_module(library(ordsets)).
:- use_module(library(apply)).
:- use_module(library(aggregate)).

mkey(M, k(L, M)) :- length(M, L).

% ---------- Z8 polynomials ----------
% pnorm(+Terms, -Poly): Terms is any list of C-M; Poly is canonical
pnorm(Terms, Poly) :-
    findall(K-C, ( member(C-M, Terms), mkey(M, K) ), KCs),
    keysort(KCs, Sorted),
    psum(Sorted, Poly).

psum([], []).
psum([K-C|Rest], Out) :-
    take_same(K, Rest, C, Tot, Rest2),
    T is Tot mod 8,
    (   T =:= 0 -> Out = Out1
    ;   K = k(_, M), Out = [T-M|Out1]
    ),
    psum(Rest2, Out1).

take_same(K, [K2-C2|R], Acc, Tot, R2) :- K2 == K, !,
    Acc1 is Acc + C2, take_same(K, R, Acc1, Tot, R2).
take_same(_, R, Acc, Acc, R).

padd(P, Q, R) :- append(P, Q, T), pnorm(T, R).

pscale(K, P, R) :- findall(C2-M, ( member(C-M, P), C2 is K*C ), T), pnorm(T, R).

pmul(P, Q, R) :-
    findall(C-M, ( member(C1-M1, P), member(C2-M2, Q),
                   C is C1*C2, ord_union(M1, M2, M) ), T),
    pnorm(T, R).

% ---------- ANF ----------
anorm(Ms, A) :-
    findall(K-1, ( member(M, Ms), mkey(M, K) ), KCs),
    keysort(KCs, Sorted),
    asum(Sorted, A).

asum([], []).
asum([K-C|Rest], Out) :-
    take_same(K, Rest, C, Tot, Rest2),
    (   Tot mod 2 =:= 0 -> Out = Out1
    ;   K = k(_, M), Out = [M|Out1]
    ),
    asum(Rest2, Out1).

axor(A, B, C) :- append(A, B, T), anorm(T, C).

amul(A, B, C) :-
    findall(M, ( member(M1, A), member(M2, B), ord_union(M1, M2, M) ), Ms),
    anorm(Ms, C).

% arith(+ANF, -Poly): the same 0/1 function as a Z8 polynomial, x xor y = x + y - 2xy
arith(A, P) :- foldl(arith_step, A, [], P).
arith_step(M, Acc, P) :-
    MP = [1-M],
    padd(Acc, MP, S), pmul(Acc, MP, Pr), pscale(6, Pr, Pr6), padd(S, Pr6, P).

% ---------- occurrence and substitution ----------
has_var(V, _-M) :- memberchk(V, M).

occurs_a(V, A) :- member(M, A), memberchk(V, M), !.

mremove(M, V, M2) :- exclude(==(V), M, M2).

% subst_p(+U, +RA, +P, -P2): replace variable U by the polynomial RA in P
subst_p(U, RA, P, P2) :- foldl(subst_pt(U, RA), P, [], P2).
subst_pt(U, RA, C-M, Acc, Out) :-
    (   memberchk(U, M)
    ->  mremove(M, U, M2), pmul([1-M2], RA, Pr), pscale(C, Pr, S), padd(Acc, S, Out)
    ;   padd(Acc, [C-M], Out)
    ).

% subst_a(+U, +R, +A, -A2): replace variable U by the ANF R in A
subst_a(U, R, A, A2) :- foldl(subst_at(U, R), A, [], A2).
subst_at(U, R, M, Acc, Out) :-
    (   memberchk(U, M)
    ->  mremove(M, U, M2), amul([M2], R, Pr), axor(Acc, Pr, Out)
    ;   axor(Acc, [M], Out)
    ).

% ---------- evaluation ----------
mval(M, Env) :- forall(member(X, M), memberchk(X-1, Env)).

peval(P, Env, V) :-
    aggregate_all(sum(C), ( member(C-M, P), mval(M, Env) ), S), V is S mod 8.

aeval(A, Env, B) :-
    aggregate_all(count, ( member(M, A), mval(M, Env) ), Cn), B is Cn mod 2.

% ---------- text ----------
var_text(N, V, T) :- ( V < N -> format(atom(T), 'x~w', [V]) ; format(atom(T), 'v~w', [V]) ).

mono_text(_, [], '1') :- !.
mono_text(N, M, T) :- maplist(var_text(N), M, Ts), atomic_list_concat(Ts, '*', T).

term_text(N, C-M, T) :- mono_text(N, M, MT), format(atom(T), '~w*~w', [C, MT]).

poly_text(_, [], '0') :- !.
poly_text(N, P, T) :- maplist(term_text(N), P, Ts), atomic_list_concat(Ts, ' + ', T).

anf_text(_, [], '0') :- !.
anf_text(N, A, T) :- maplist(mono_text(N), A, Ts), atomic_list_concat(Ts, '^', T).
