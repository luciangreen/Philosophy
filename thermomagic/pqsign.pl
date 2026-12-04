/*  pqsign.pl -- post-quantum signatures for proof certificates.

    A hash-based signature scheme, in the style of the stateful schemes XMSS and LMS
    (NIST SP 800-208), built only from SHA-256:
      * WOTS one-time keys, Winternitz parameter w = 16: a 32-byte digest is 64 base-16
        digits plus 3 checksum digits, so 67 hash chains of length 15.
      * A Merkle tree of 16 one-time keys; the public key is the 32-byte root.
    Its security rests on SHA-256 being hard to invert and to find collisions for.
    Shor's algorithm does not help against this; Grover's search only halves the
    security in bits, leaving about 128-bit security against preimages.

    STATEFUL: each leaf (one-time key) must sign only one message.  Signing two
    different messages with the same leaf reveals enough to forge.  sign_next/3
    keeps track of used leaves and refuses to reuse one.

    This is a teaching implementation.  It follows the structure of XMSS/LMS but not
    their exact encodings, and has not been reviewed; do not use it to protect
    anything valuable.

    Main predicates
      public_root(+Seed, -RootHex)              the public key
      sign(+Seed, +Leaf, +Text, -Sig)           Sig = sig(Leaf, ChainValues, AuthPath)
      verify(+RootHex, +Text, +Sig)
      sign_next(+Seed, +Text, -Sig)             uses the next unused leaf
      sign_proof(+Seed, +Leaf, +C, -Cert)       Cert = cert(C, Rules, Final, Sig)
      verify_certificate(+RootHex, +Cert)       replays the rules, checks the matrices
                                                are equal, and checks the signature
*/

:- use_module(library(sha)).

h(Bytes, H) :- sha_hash(Bytes, H, [algorithm(sha256), encoding(octet)]).

hex(Bytes, Hex) :- hash_atom(Bytes, Hex).

hex_to_bytes(Hex, Bytes) :- atom_codes(Hex, Cs), hex_pairs(Cs, Bytes).
hex_pairs([], []).
hex_pairs([A,B|Cs], [V|Vs]) :-
    code_type(A, xdigit(VA)), code_type(B, xdigit(VB)),
    V is VA*16 + VB, hex_pairs(Cs, Vs).

sk(Seed, Leaf, I, SK) :- atom_codes(Seed, S), append(S, [0x53, Leaf, I], B), h(B, SK).

chain(X, _, _, J, End, X) :- J >= End, !.
chain(X, Leaf, I, J, End, Y) :-
    append([Leaf, I, J], X, B), h(B, X1), J1 is J + 1,
    chain(X1, Leaf, I, J1, End, Y).

msg_digest(Text, D) :- atom_codes(Text, Cs), h([0x4D|Cs], D).

nibbles([], []).
nibbles([B|Bs], [Hi,Lo|Ns]) :- Hi is B >> 4, Lo is B /\ 15, nibbles(Bs, Ns).

complement_sum([], S, S).
complement_sum([D|Ds], S0, S) :- S1 is S0 + 15 - D, complement_sum(Ds, S1, S).

% digits(+Text, -Ds): 64 message digits and 3 checksum digits
digits(Text, Ds) :-
    msg_digest(Text, D), nibbles(D, Ms), complement_sum(Ms, 0, C),
    C2 is (C >> 8) /\ 15, C1 is (C >> 4) /\ 15, C0 is C /\ 15,
    append(Ms, [C2, C1, C0], Ds).

chain_ends(Seed, Leaf, PKs) :-
    findall(PK, ( between(0, 66, I), sk(Seed, Leaf, I, SK), chain(SK, Leaf, I, 0, 15, PK) ), PKs).

leaf_pk(Seed, Leaf, H) :-
    chain_ends(Seed, Leaf, PKs), append(PKs, Flat), h([0x4C|Flat], H).

pair_up([], []).
pair_up([L,R|Ns], [P|Ps]) :- append([0x4E|L], R, B), h(B, P), pair_up(Ns, Ps).

% levels(+Seed, -Levels): the leaves first, the root's level last
levels(Seed, Levels) :-
    findall(H, ( between(0, 15, L), leaf_pk(Seed, L, H) ), Leaves),
    build_levels(Leaves, Levels).
build_levels([R], [[R]]) :- !.
build_levels(Ns, [Ns|Ls]) :- pair_up(Ns, Up), build_levels(Up, Ls).

public_root(Seed, Hex) :- levels(Seed, Ls), last(Ls, [R]), hex(R, Hex).

auth_path(Levels, Leaf, Path) :- auth(Levels, Leaf, Path).
auth([_], _, []) :- !.
auth([Level|Ls], Idx, [Sib|Ps]) :-
    SibIdx is Idx xor 1, nth0(SibIdx, Level, Sib),
    Idx1 is Idx >> 1, auth(Ls, Idx1, Ps).

sign(Seed, Leaf, Text, sig(Leaf, Vals, Path)) :-
    integer(Leaf), Leaf >= 0, Leaf =< 15,
    digits(Text, Ds),
    findall(V, ( nth0(I, Ds, A), sk(Seed, Leaf, I, SK), chain(SK, Leaf, I, 0, A, V) ), Vals),
    levels(Seed, Ls), auth_path(Ls, Leaf, Path).

root_from_sig(Text, sig(Leaf, Vals, Path), Root) :-
    digits(Text, Ds),
    findall(PK, ( nth0(I, Ds, A), nth0(I, Vals, V), chain(V, Leaf, I, A, 15, PK) ), PKs),
    append(PKs, Flat), h([0x4C|Flat], Node),
    climb(Path, Leaf, Node, Root).

climb([], _, N, N).
climb([Sib|Ps], Idx, N, R) :-
    (   0 =:= Idx mod 2 -> append([0x4E|N], Sib, B) ; append([0x4E|Sib], N, B) ),
    h(B, N1), Idx1 is Idx >> 1, climb(Ps, Idx1, N1, R).

verify(RootHex, Text, Sig) :-
    Sig = sig(_, Vals, _), length(Vals, 67),
    root_from_sig(Text, Sig, R), hex(R, H), H == RootHex.

% ---------- keeping track of used one-time keys ----------
:- dynamic used_leaf/2.

reset_keys(Seed) :- retractall(used_leaf(Seed, _)).

sign_next(Seed, Text, Sig) :-
    (   between(0, 15, Leaf), \+ used_leaf(Seed, Leaf)
    ->  assertz(used_leaf(Seed, Leaf)), sign(Seed, Leaf, Text, Sig)
    ;   throw(error(keys_exhausted(Seed), _))
    ).

% ---------- signed proof certificates ----------
cert_text(C, Rules, Final, Text) :-
    C = c(N,_), surface(C, S0), atomic_list_concat(Rules, ',', R), surface(Final, S1),
    format(atom(Text), 'thermomagic-proof-v1|n=~w|~w|~w|~w', [N, S0, R, S1]).

sign_proof(Seed, Leaf, C, cert(C1, Rules, Final, Sig)) :-
    norm(C, C1), simplify_proved(C1, Rules, Final),
    cert_text(C1, Rules, Final, Text), sign(Seed, Leaf, Text, Sig).

replay(C, [], F) :- C == F.
replay(C, [R|Rs], F) :- step(C, R2, C2), R2 == R, replay(C2, Rs, F).

verify_certificate(RootHex, cert(C, Rules, Final, Sig)) :-
    replay(C, Rules, Final), equiv(C, Final),
    cert_text(C, Rules, Final, Text), verify(RootHex, Text, Sig).

% a short fingerprint of a signature, for display and tests
sig_fingerprint(sig(_, Vals, Path), Hex) :-
    append(Vals, Path, All), append(All, Flat), h(Flat, H), hex(H, Hex).
