/*  circuit.pl -- circuits, their exact matrices, magic (T-count), energy and drawings.

    A circuit is c(N, Gates) on qubits 0..N-1.  Gates:
        h(Q)  x(Q)  cx(C,T)  rz(Q,K)      rz(Q,K) multiplies |1> on Q by w^K, K in 0..7
    Aliases accepted on input: t (K=1), s (2), z (4), sdg (6), tdg (7), cnot(C,T).
    Qubit Q is bit Q of a basis-state index.
*/

norm_gate(t(Q),    rz(Q,1)) :- !.
norm_gate(s(Q),    rz(Q,2)) :- !.
norm_gate(z(Q),    rz(Q,4)) :- !.
norm_gate(sdg(Q),  rz(Q,6)) :- !.
norm_gate(tdg(Q),  rz(Q,7)) :- !.
norm_gate(cnot(C,T), cx(C,T)) :- !.
norm_gate(rz(Q,K), rz(Q,K1)) :- !, K1 is K mod 8.
norm_gate(G, G).

norm(c(N,Gs), c(N,Gs2)) :- maplist(norm_gate, Gs, Gs2).

wires(cx(C,T), [C,T]) :- !.
wires(G, [Q]) :- arg(1, G, Q).

bit(I, Q) :- 1 =:= (I >> Q) /\ 1.

apply_gate(St, rz(Q,K), New) :- !,
    length(St, L), Max is L - 1,
    findall(A2, ( between(0, Max, I), nth0(I, St, A),
                  ( bit(I, Q) -> rmulw(A, K, A2) ; A2 = A ) ), New).
apply_gate(St, x(Q), New) :- !,
    length(St, L), Max is L - 1,
    findall(A, ( between(0, Max, I), J is I xor (1 << Q), nth0(J, St, A) ), New).
apply_gate(St, cx(C,T), New) :- !,
    length(St, L), Max is L - 1,
    findall(A, ( between(0, Max, I),
                 ( bit(I, C) -> J is I xor (1 << T) ; J = I ),
                 nth0(J, St, A) ), New).
apply_gate(St, h(Q), New) :-
    length(St, L), Max is L - 1,
    findall(A, ( between(0, Max, I),
                 J0 is I /\ \(1 << Q), J1 is I \/ (1 << Q),
                 nth0(J0, St, X0), nth0(J1, St, X1),
                 h_pair(X0, X1, B0, B1),
                 ( bit(I, Q) -> A = B1 ; A = B0 ) ), New).

apply_g(G, S0, S) :- apply_gate(S0, G, S).

basis(Dim, B, St) :-
    Max is Dim - 1,
    findall(E, ( between(0, Max, I),
                 ( I =:= B -> E = e(0,[1,0,0,0]) ; E = e(0,[0,0,0,0]) ) ), St).

% unitary(+C, -U): U is the list of columns (the image of each basis state)
unitary(C, U) :-
    norm(C, c(N,Gs)), Dim is 1 << N, Max is Dim - 1,
    findall(Col, ( between(0, Max, B), basis(Dim, B, St), foldl(apply_g, Gs, St, Col) ), U).

% equiv(+C1, +C2): same number of qubits and exactly the same matrix
equiv(C1, C2) :-
    C1 = c(N,_), C2 = c(N,_),
    unitary(C1, U1), unitary(C2, U2), U1 == U2.

% magic: the T-count, the number of rz gates with an odd phase
odd_rz(rz(_,K)) :- 1 =:= K mod 2.
tcount(C, T) :- norm(C, c(_,Gs)), include(odd_rz, Gs, Os), length(Os, T).

% energy: description length (gate count) plus 3 for each unit of magic
energy(C, E) :- norm(C, c(_,Gs)), length(Gs, L), tcount(C, T), E is L + 3*T.

% ---------- drawing ----------
rz_label(K, L) :- nth0(K, ['I','T','S','R3','Z','R5','Sd','Td'], L).

label(h(_), _, 'H').
label(x(_), _, 'X').
label(rz(_,K), _, L) :- rz_label(K, L).
label(cx(C,_), Q, L) :- ( Q =:= C -> L = '*' ; L = '+' ).

dashes(0, []) :- !.
dashes(N, ['-'|Ds]) :- N1 is N - 1, dashes(N1, Ds).

cell(G, Q, Cell) :-
    wires(G, W),
    (   memberchk(Q, W)
    ->  label(G, Q, Lab), atom_length(Lab, Len), Pad is 3 - Len, dashes(Pad, Ds),
        atomic_list_concat(['-',Lab|Ds], Cell)
    ;   Cell = '----'
    ).

cells([], _, []).
cells([G|Gs], Q, [C|Cs]) :- cell(G, Q, C), cells(Gs, Q, Cs).

% render(+C, -Lines): one atom per qubit, e.g. 'q0: -H---*--'
render(C, Lines) :-
    norm(C, c(N,Gs)), N1 is N - 1,
    findall(Line, ( between(0, N1, Q), cells(Gs, Q, Cells),
                    format(atom(P), 'q~w: ', [Q]),
                    atomic_list_concat([P|Cells], Line) ), Lines).

print_circuit(C) :- render(C, Lines), forall(member(L, Lines), writeln(L)).

% surface(+C, -Atom): the circuit as plain text, for compression-based matching
gate_token(cx(C,T), A) :- !, format(atom(A), 'cx~w~w', [C,T]).
gate_token(rz(Q,K), A) :- !, format(atom(A), 'rz~w_~w', [Q,K]).
gate_token(G, A) :- G =.. [F,Q], format(atom(A), '~w~w', [F,Q]).

surface(C, Atom) :-
    norm(C, c(_,Gs)), maplist(gate_token, Gs, Toks),
    atomic_list_concat(Toks, ' ', Atom).
