/*  translate.pl -- quantum <-> classical, in both directions, while optimising.

    Classical -> quantum
        expand_rev/2     a reversible classical program (x, cx, ccx) becomes a Clifford+T
                         circuit; each Toffoli (ccx) is the standard 15-gate, 7-T circuit.
    Quantum -> classical
        pathsum/2        always: the circuit as a sum over 2^paths classical terms.
        to_classical/2   when the reduced path sum has no path variables left, the circuit
                         IS a classical function (with phases): fn(Outs, Phase).
        classical_text/2 that function written as a classical program, y_q = ANF.
    Quantum vs classical, side by side
        prob_rows/3      for one input, each output's quantum probability |amp|^2 and its
                         classical-shadow probability (every H a fair coin, phases ignored).
                         Same paths, different weights.
        interferes/2     true when the two disagree for that input.
    Simultaneous translation during optimisation
        lockstep/2       for every proven step of thermomagic's simplification, the circuit's
                         gates and T-count, its path count, its path count after path-sum
                         optimisation, and whether all the translations still agree exactly.
*/

% ---------- classical -> quantum ----------
toffoli(A, B, T, [h(T), cx(B,T), tdg(T), cx(A,T), t(T), cx(B,T), tdg(T), cx(A,T),
                  t(B), t(T), h(T), cx(A,B), t(A), tdg(B), cx(A,B)]).

expand_g(ccx(A,B,T), Gs) :- !, toffoli(A, B, T, Gs).
expand_g(G, [G]).

expand_rev(c(N, Gs), c(N, Gs2)) :- maplist(expand_g, Gs, Gss), append(Gss, Gs2).

% rev_run(+C, +X, -Y): run a reversible classical program on the bits of X
rev_run(c(_, Gs), X, Y) :- foldl(rev_g, Gs, X, Y).
rev_g(x(Q), X, Y) :- Y is X xor (1 << Q).
rev_g(cx(C,T), X, Y) :- ( bit(X, C) -> Y is X xor (1 << T) ; Y = X ).
rev_g(cnot(C,T), X, Y) :- rev_g(cx(C,T), X, Y).
rev_g(ccx(A,B,T), X, Y) :- ( bit(X, A), bit(X, B) -> Y is X xor (1 << T) ; Y = X ).

rev_table(C, Table) :-
    C = c(N, _), Max is (1 << N) - 1,
    findall(Y, ( between(0, Max, X), rev_run(C, X, Y) ), Table).

% ---------- quantum -> classical ----------
to_classical(C, fn(Outs, Phase)) :-
    pathsum(C, PS), reduce_ps(PS, _, ps(_, 0, [], Phase, Outs)).

anf_table(Outs, N, Table) :-
    Max is (1 << N) - 1,
    findall(Y, ( between(0, Max, X), input_env(N, X, Env), out_index(Outs, Env, Y) ), Table).

classical_text(C, Text) :-
    to_classical(C, fn(Outs, Phase)), C = c(N, _),
    length(Outs, L), L1 is L - 1,
    findall(S, ( between(0, L1, Q), nth0(Q, Outs, A), anf_text(N, A, AT),
                 format(atom(S), 'y~w = ~w', [Q, AT]) ), Lines),
    (   Phase == [] -> All = Lines
    ;   poly_text(N, Phase, PT), format(atom(PS), 'phase = ~w', [PT]), append(Lines, [PS], All)
    ),
    atomic_list_concat(All, '; ', Text).

% round_trip(+Rev): the classical program, translated to quantum and back, computes
% the same function with no phase
round_trip(Rev) :-
    expand_rev(Rev, QC), to_classical(QC, fn(Outs, [])),
    Rev = c(N, _), anf_table(Outs, N, T1), rev_table(Rev, T2), T1 == T2.

% ---------- quantum and classical probabilities ----------
nmul([A0,A1,A2,A3], [B0,B1,B2,B3], [R0,R1,R2,R3]) :-
    R0 is A0*B0 - A1*B3 - A2*B2 - A3*B1,
    R1 is A0*B1 + A1*B0 - A2*B3 - A3*B2,
    R2 is A0*B2 + A1*B1 + A2*B0 - A3*B3,
    R3 is A0*B3 + A1*B2 + A2*B1 + A3*B0.

nconj([A,B,C,D], [A,NB,NC,ND]) :- NB is -D, NC is -C, ND is -B.

% qprob(+Amp, -q(A,B,D)): |Amp|^2 = (A + B*sqrt2)/D, in lowest terms
qprob(e(K, Num), q(A1, B1, D1)) :-
    nconj(Num, Cj), nmul(Num, Cj, [A, B, _, _]),
    D is 1 << K, G is gcd(gcd(A, B), D),
    A1 is A // G, B1 is B // G, D1 is D // G.

% shadow_prob(+C, +X, +Y, -H/D): probability of Y from X when every H is a fair coin
shadow_prob(C, X, Y, H1/D1) :-
    pathsum(C, ps(N, _, Vs, _, O)), input_env(N, X, In),
    aggregate_all(count, ( assignment(Vs, Asg), append(In, Asg, Env), out_index(O, Env, Y) ), H),
    length(Vs, L), D is 1 << L, G is gcd(H, D), H1 is H // G, D1 is D // G.

prob_rows(C, X, Rows) :-
    C = c(N, _), pathsum(C, PS), ps_column(PS, X, Col), Max is (1 << N) - 1,
    findall(row(Y, Q, S), ( between(0, Max, Y), nth0(Y, Col, E), qprob(E, Q),
                            shadow_prob(C, X, Y, S) ), Rows).

interferes(C, X) :-
    prob_rows(C, X, Rows),
    member(row(_, q(A, B, D), H/DD), Rows),
    \+ ( B =:= 0, A*DD =:= H*D ), !.

% ---------- simultaneous translation during optimisation ----------
lock_frames(C, [start-C|Fs]) :- lf(C, Fs).
lf(C, [R-C2|Fs]) :- step(C, R, C2), !, lf(C2, Fs).
lf(_, []).

lock_row(R-FC, row(R, G, T, H, V, Agree)) :-
    FC = c(_, Gs), length(Gs, G), tcount(FC, T),
    pathsum(FC, PS), PS = ps(_, _, Vs, _, _), length(Vs, H),
    reduce_ps(PS, _, Red), Red = ps(_, _, Vs2, _, _), length(Vs2, V),
    unitary(FC, U), ps_matrix(Red, M),
    ( U == M -> Agree = true ; Agree = false ).

lockstep(C, Rows) :- norm(C, C1), lock_frames(C1, Fs), maplist(lock_row, Fs, Rows).

% classical_cost(+C, -cost(Before, After)): paths a classical simulation adds up
classical_cost(C, cost(B, A)) :-
    pathsum(C, PS), PS = ps(_, _, Vs, _, _), reduce_ps(PS, _, ps(_, _, Vs2, _, _)),
    length(Vs, L1), length(Vs2, L2), B is 1 << L1, A is 1 << L2.
