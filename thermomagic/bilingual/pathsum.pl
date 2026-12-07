/*  pathsum.pl -- a quantum circuit as a classical sum over paths, and its optimisation.

    ps(N, K, Vars, Phase, Outs) means, for every input x in {0,1}^N,

        U|x>  =  (1/sqrt2^K)  *  sum over Vars in {0,1}  of  w^Phase(x,v) |Outs(x,v)>

    Phase is a Z8 polynomial and Outs is one ANF per qubit (poly.pl).  This is the
    "same mathematical language" for quantum and classical computing: a classical
    random computation is the same sum over the same paths with positive weights
    (translate.pl, shadow_prob/4); a quantum one gives each path a root of unity, and
    paths with opposite signs cancel (interference).

    Translation, gate by gate:
        x(Q)     Out_Q := Out_Q xor 1
        cx(C,T)  Out_T := Out_T xor Out_C
        rz(Q,K)  Phase += K * Out_Q
        h(Q)     new path variable v;  Phase += 4 * Out_Q * v;  Out_Q := v;  K += 1
    (H|e> = (1/sqrt2) sum_v (-1)^(e v) |v>  and  -1 = w^4.)

    Optimisation in this language (rules applied to the first path variable v where
    one applies):
        elim(V)    v is in no phase term and no output: the sum over v is 2.
                   v is removed and K drops by 2.
        hh(V,U)    v is in no output, and every phase term with v has coefficient 4,
                   so the phase is P' + 4 v Q with Q Boolean.  sum_v (-1)^(v Q) is 2 when
                   Q = 0 and 0 otherwise.  If Q = u xor R for a path variable u that
                   occurs nowhere else in Q, the constraint fixes u = R: substitute R for u
                   in the phase and the outputs, remove v and u, and K drops by 2.
    Both are exact identities.  reduce_proved/3 also checks every step by comparing
    the whole matrix (computed by adding up the paths) with the one before.
*/

% ---------- circuit -> path sum ----------
pathsum(C, ps(N, K, Vs, P, O)) :-
    norm(C, c(N, Gs)), N1 is N - 1,
    findall([[Q]], between(0, N1, Q), O0),
    foldl(ps_gate, Gs, s(0, [], [], O0, N), s(K, Vs, P, O, _)).

ps_gate(x(Q), s(K,Vs,P,O,Nx), s(K,Vs,P,O2,Nx)) :-
    nth0(Q, O, E), axor(E, [[]], E2), replace_at(O, Q, E2, O2).
ps_gate(cx(C,T), s(K,Vs,P,O,Nx), s(K,Vs,P,O2,Nx)) :-
    nth0(C, O, EC), nth0(T, O, ET), axor(ET, EC, E2), replace_at(O, T, E2, O2).
ps_gate(rz(Q,R), s(K,Vs,P,O,Nx), s(K,Vs,P2,O,Nx)) :-
    nth0(Q, O, E), arith(E, A), pscale(R, A, S), padd(P, S, P2).
ps_gate(h(Q), s(K,Vs,P,O,V), s(K2,Vs2,P2,O2,Nx2)) :-
    Nx2 is V + 1, K2 is K + 1,
    nth0(Q, O, E), arith(E, A), pmul(A, [1-[V]], Pr), pscale(4, Pr, S), padd(P, S, P2),
    replace_at(O, Q, [[V]], O2), append(Vs, [V], Vs2).

% ---------- adding up the paths (a classical computation) ----------
assignment([], []).
assignment([V|Vs], [V-B|R]) :- member(B, [0,1]), assignment(Vs, R).

input_env(N, X, Env) :-
    N1 is N - 1, findall(Q-B, ( between(0, N1, Q), B is (X >> Q) /\ 1 ), Env).

out_index(O, Env, Y) :-
    length(O, L), L1 is L - 1,
    aggregate_all(sum(Z), ( between(0, L1, Q), nth0(Q, O, A), aeval(A, Env, B), Z is B << Q ), Y).

unitvec(I, S, L) :- findall(X, ( between(0, 3, J), ( J =:= I -> X = S ; X = 0 ) ), L).

wpow(P, Num) :- I is P mod 4, ( P < 4 -> S = 1 ; S = -1 ), unitvec(I, S, Num).

finish(K, Num, E) :-
    (   K < 0 -> NK is -K, scale(Num, NK, N2), canon(e(0, N2), E)
    ;   canon(e(K, Num), E)
    ).

% ps_column(+PS, +X, -Col): the amplitudes of every output for input X
ps_column(ps(N, K, Vs, P, O), X, Col) :-
    input_env(N, X, In),
    findall(Y-W, ( assignment(Vs, Asg), append(In, Asg, Env),
                   out_index(O, Env, Y), peval(P, Env, Ph), wpow(Ph, W) ), YWs),
    Max is (1 << N) - 1,
    findall(E, ( between(0, Max, Y),
                 findall(W, member(Y-W, YWs), Ws),
                 foldl(vadd, Ws, [0,0,0,0], Num),
                 finish(K, Num, E) ), Col).

ps_matrix(PS, M) :-
    PS = ps(N, _, _, _, _), Max is (1 << N) - 1,
    findall(Col, ( between(0, Max, X), ps_column(PS, X, Col) ), M).

ps_amplitude(PS, X, Y, E) :- ps_column(PS, X, Col), nth0(Y, Col, E).

% agrees(+C, +PS): the path sum gives exactly the circuit's matrix
agrees(C, PS) :- unitary(C, U), ps_matrix(PS, M), U == M.

% ---------- optimising the path sum ----------
in_outs(V, O) :- member(A, O), occurs_a(V, A), !.

try_var(ps(N, K, Vs, P, O), V, Rule, PS2) :-
    \+ in_outs(V, O),
    include(has_var(V), P, VT),
    K2 is K - 2,
    (   VT == []
    ->  Rule = elim(V), exclude(==(V), Vs, Vs2), PS2 = ps(N, K2, Vs2, P, O)
    ;   forall(member(C-_, VT), C =:= 4),
        findall(M2, ( member(_-M, VT), mremove(M, V, M2) ), Ms), anorm(Ms, Q),
        member(U, Vs), U \== V, memberchk([U], Q),
        aggregate_all(count, ( member(M3, Q), memberchk(U, M3) ), 1), !,
        exclude(==([U]), Q, R),
        exclude(has_var(V), P, Rest),
        arith(R, RA), subst_p(U, RA, Rest, P2),
        maplist(subst_a(U, R), O, O2),
        exclude(uv(U, V), Vs, Vs2),
        Rule = hh(V, U), PS2 = ps(N, K2, Vs2, P2, O2)
    ).

uv(U, V, X) :- ( X == U ; X == V ), !.

ps_step(PS, Rule, PS2) :-
    PS = ps(_, _, Vs, _, _), member(V, Vs), try_var(PS, V, Rule, PS2), !.

reduce_ps(PS, [R|Rs], F) :- ps_step(PS, R, PS2), !, reduce_ps(PS2, Rs, F).
reduce_ps(PS, [], PS).

% reduce_proved(+PS, -Rules, -F): as reduce_ps, and each step keeps the matrix exactly
reduce_proved(PS, Rules, F) :- ps_matrix(PS, M0), red_p(PS, M0, Rules, F).
red_p(PS, M0, [R|Rs], F) :-
    ps_step(PS, R, PS2), !,
    ps_matrix(PS2, M2),
    (   M2 == M0 -> true
    ;   throw(error(unsound_path_step(R, PS, PS2), _))
    ),
    red_p(PS2, M0, Rs, F).
red_p(PS, _, [], PS).

% ps_text(+PS, -Atom): the path sum written out
ps_text(ps(N, K, Vs, P, O), Text) :-
    (   Vs == [] -> P1 = []
    ;   maplist(var_text(N), Vs, VT), atomic_list_concat(VT, ',', VJ),
        format(atom(S), 'sum(~w)', [VJ]), P1 = [S]
    ),
    (   K =:= 0 -> P2 = []
    ;   MK is -K, format(atom(Nm), 'sqrt2^(~w)', [MK]), P2 = [Nm]
    ),
    (   P == [] -> P3 = []
    ;   poly_text(N, P, PT), format(atom(Ph), 'w^(~w)', [PT]), P3 = [Ph]
    ),
    maplist(anf_text(N), O, OT), atomic_list_concat(OT, ', ', OJ),
    format(atom(Kt), '|~w>', [OJ]),
    append([P1, P2, P3, [Kt]], Parts), atomic_list_concat(Parts, ' ', Text).
