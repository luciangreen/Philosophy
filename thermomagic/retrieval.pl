/*  retrieval.pl -- finding the right context by compression and by invariants.

    lz78/2         number of LZ78 phrases in a text: a whole-number compressed size.
    ncd/3          normalised compression distance, as an exact fraction N/D:
                   (C(xy) - min(C(x),C(y))) / max(C(x),C(y)).
    rank/3         contexts ordered by distance to a query (ties keep their order).
    retrieve_surface/3     best match by distance between the circuits' text.
    retrieve_compressed/3  the same, after both circuits are simplified (cooled).
    retrieve_normal_form/3 the circuit whose simplified text is identical (else compressed).
    retrieve_exact/3       every library circuit with exactly the same matrix:
                           matching by an invariant instead of by surface form.
*/

:- use_module(library(assoc)).

lz78(Text, N) :-
    atom_codes(Text, Codes), empty_assoc(A), lz(Codes, [], A, 0, N).

lz([], Cur, _, C, N) :- ( Cur == [] -> N = C ; N is C + 1 ).
lz([X|Xs], Cur, A, C, N) :-
    append(Cur, [X], Cur2),
    (   get_assoc(Cur2, A, _)
    ->  lz(Xs, Cur2, A, C, N)
    ;   put_assoc(Cur2, A, t, A2), C1 is C + 1, lz(Xs, [], A2, C1, N)
    ).

ncd(X, Y, R) :-
    atom_codes(X, CX), atom_codes(Y, CY), append(CX, CY, CXY),
    atom_codes(XY, CXY),
    lz78(X, A), lz78(Y, B), lz78(XY, AB),
    Num is AB - min(A, B), Den is max(A, B),
    (   ( Den =:= 0 ; Num =:= 0 )
    ->  R = 0/1
    ;   G is gcd(Num, Den), N1 is Num // G, D1 is Den // G, R = N1/D1
    ).

cmp_k(O, k(N1,D1,I1,_), k(N2,D2,I2,_)) :-
    A is N1*D2, B is N2*D1, compare(O1, A, B),
    ( O1 == (=) -> compare(O, I1, I2) ; O = O1 ).

% rank(+Query, +Contexts, -Names): Contexts is a list of Name-Text
rank(Q, Cs, Names) :-
    findall(k(N,D,I,Name), ( nth0(I, Cs, Name-Text), ncd(Q, Text, N/D) ), Ks),
    predsort(cmp_k, Ks, Sorted),
    findall(Nm, member(k(_,_,_,Nm), Sorted), Names).

retrieve_exact(Q, Lib, Names) :-
    Q = c(N,_),
    findall(Name, ( member(Name-C, Lib), C = c(N,_), equiv(Q, C) ), Names).

retrieve_surface(Q, Lib, Best) :-
    surface(Q, SQ),
    findall(Name-S, ( member(Name-C, Lib), surface(C, S) ), Cs),
    rank(SQ, Cs, [Best|_]).

simplified_surface(C, S) :- simplify(C, _, F), surface(F, S).

% retrieve_normal_form(+Q, +Lib, -Best): the first circuit whose simplified text is
% exactly the query's, or else the best compressed match
retrieve_normal_form(Q, Lib, Best) :-
    simplified_surface(Q, SQ),
    (   member(Name-C, Lib), simplified_surface(C, SQ)
    ->  Best = Name
    ;   retrieve_compressed(Q, Lib, Best)
    ).

retrieve_compressed(Q, Lib, Best) :-
    simplified_surface(Q, SQ),
    findall(Name-S, ( member(Name-C, Lib), simplified_surface(C, S) ), Cs),
    rank(SQ, Cs, [Best|_]).
