/*  rewrite.pl -- compressing a circuit by proven rewrites ("cooling" it).

    Local rules, tried at the leftmost gate where one applies:
      drop_identity  rz(Q,0) is removed.
      fuse_phase     rz(Q,A) ... rz(Q,B), with no gate on Q between, becomes rz(Q,(A+B) mod 8).
      cancel_h       h(Q) ... h(Q), with no gate on Q between, is removed.
      cancel_x       x(Q) ... x(Q), likewise.
      cancel_cx      cx(C,T) ... cx(C,T), with no gate on C or T between, is removed.
    When no local rule applies anywhere:
      merge_parity   In a run of cx and rz gates (a phase-polynomial block), each wire
                     carries the parity (XOR) of some block inputs.  Two rz gates on wires
                     with the same parity apply phases to the same basis states, so the
                     second phase is added to the first and the second gate is removed.
                     This is what lowers the T-count across CNOTs.

    Soundness.  Each rule is an exact equality of matrices:
      rz phases add; H.H = X.X = CX.CX = I; gates on other wires commute;
      in a cx/rz block |x> goes to w^(sum K_g f_g(x)) |L x>, and w^(A f) w^(B f) = w^((A+B) f).
    simplify_proved/3 also checks every single step by comparing exact matrices, and
    proofs.pl checks every rule exhaustively on small circuits.
*/

:- use_module(library(lists)).
:- use_module(library(ordsets)).

delete_at(Gs, I, Gs2) :- nth0(I, Gs, _, Gs2).
replace_at(Gs, I, X, Gs2) :- nth0(I, Gs, _, R), nth0(I, Gs2, X, R).

% next_on(+Gs, +I, +Wires, -J): the first gate after I that touches one of Wires
next_on(Gs, I, Ws, J) :-
    length(Gs, L), I1 is I + 1, Max is L - 1,
    between(I1, Max, J), nth0(J, Gs, G), wires(G, W2),
    member(W, W2), memberchk(W, Ws), !.

local_rule(rz(_,0), I, Gs, drop_identity, Gs2) :-
    delete_at(Gs, I, Gs2).
local_rule(rz(Q,A), I, Gs, fuse_phase, Gs2) :-
    A =\= 0,
    next_on(Gs, I, [Q], J), nth0(J, Gs, rz(Q,B)),
    K is (A + B) mod 8,
    replace_at(Gs, I, rz(Q,K), G1), delete_at(G1, J, Gs2).
local_rule(h(Q), I, Gs, cancel_h, Gs2) :-
    next_on(Gs, I, [Q], J), nth0(J, Gs, h(Q)),
    delete_at(Gs, J, G1), delete_at(G1, I, Gs2).
local_rule(x(Q), I, Gs, cancel_x, Gs2) :-
    next_on(Gs, I, [Q], J), nth0(J, Gs, x(Q)),
    delete_at(Gs, J, G1), delete_at(G1, I, Gs2).
local_rule(cx(C,T), I, Gs, cancel_cx, Gs2) :-
    next_on(Gs, I, [C,T], J), nth0(J, Gs, cx(C,T)),
    delete_at(Gs, J, G1), delete_at(G1, I, Gs2).

local_step(Gs, Rule, Gs2) :-
    nth0(I, Gs, G), local_rule(G, I, Gs, Rule, Gs2), !.

% ---------- phase-polynomial merging ----------
cx_or_rz(cx(_,_)).
cx_or_rz(rz(_,_)).

block_start(Gs, I, S) :-
    I > 0, I1 is I - 1, nth0(I1, Gs, G), cx_or_rz(G), !,
    block_start(Gs, I1, S).
block_start(_, I, I).

wrap(X, [X]).
initial_parities(N, Par) :- N1 is N - 1, numlist(0, N1, Ws), maplist(wrap, Ws, Par).

update_par(Par, C, T, Par2) :-
    nth0(C, Par, PC), nth0(T, Par, PT), ord_symdiff(PT, PC, PT2),
    replace_at(Par, T, PT2, Par2).

par_through(_, K, I, Par, Par) :- K >= I, !.
par_through(Gs, K, I, Par0, Par) :-
    nth0(K, Gs, G),
    ( G = cx(C,T) -> update_par(Par0, C, T, Par1) ; Par1 = Par0 ),
    K1 is K + 1, par_through(Gs, K1, I, Par1, Par).

% scan(+Gs, +J, +L, +Par, +Pi, -JFound, -B): the first later rz in the block on a wire with parity Pi
scan(Gs, J, L, Par, Pi, JF, B) :-
    J < L, nth0(J, Gs, G), scan_g(G, Gs, J, L, Par, Pi, JF, B).

scan_g(h(_), _, _, _, _, _, _, _) :- !, fail.
scan_g(x(_), _, _, _, _, _, _, _) :- !, fail.
scan_g(rz(Q2,B0), _, J, _, Par, Pi, J, B0) :- nth0(Q2, Par, P2), P2 == Pi, !.
scan_g(cx(C,T), Gs, J, L, Par, Pi, JF, B) :- !,
    update_par(Par, C, T, Par2), J1 is J + 1, scan(Gs, J1, L, Par2, Pi, JF, B).
scan_g(_, Gs, J, L, Par, Pi, JF, B) :-
    J1 is J + 1, scan(Gs, J1, L, Par, Pi, JF, B).

merge_step(N, Gs, merge_parity, Gs2) :-
    length(Gs, L),
    nth0(I, Gs, rz(Q,A)),
    block_start(Gs, I, S),
    initial_parities(N, P0), par_through(Gs, S, I, P0, Par),
    nth0(Q, Par, Pi),
    I1 is I + 1,
    scan(Gs, I1, L, Par, Pi, J, B), !,
    K is (A + B) mod 8,
    replace_at(Gs, I, rz(Q,K), G1), delete_at(G1, J, Gs2).

% ---------- driving the rewrites ----------
step(c(N,Gs), Rule, c(N,Gs2)) :-
    (   local_step(Gs, Rule, Gs2) -> true
    ;   merge_step(N, Gs, Rule, Gs2)
    ).

% simplify(+C, -Rules, -Final): apply steps until none applies
simplify(C, Rules, Final) :- norm(C, C1), simp(C1, Rules, Final).
simp(C, [R|Rs], F) :- step(C, R, C2), !, simp(C2, Rs, F).
simp(C, [], C).

% simplify_proved(+C, -Rules, -Final): as simplify, and each step is checked exactly
simplify_proved(C, Rules, Final) :- norm(C, C1), simp_p(C1, Rules, Final).
simp_p(C, [R|Rs], F) :-
    step(C, R, C2), !,
    (   equiv(C, C2) -> true
    ;   throw(error(unsound_step(R, C, C2), _))
    ),
    simp_p(C2, Rs, F).
simp_p(C, [], C).

% trace_frames(+C, -Frames): a drawing before the first step and after each step
trace_frames(C, [frame(start, L0)|Fs]) :-
    norm(C, C1), render(C1, L0), frames(C1, Fs).
frames(C, [frame(R, L)|Fs]) :- step(C, R, C2), !, render(C2, L), frames(C2, Fs).
frames(_, []).

print_trace(C) :-
    trace_frames(C, Fs),
    forall(member(frame(R, Ls), Fs),
           ( format("~w~n", [R]), forall(member(L, Ls), format("  ~w~n", [L])) )).
