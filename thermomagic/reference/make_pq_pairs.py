"""Writes tests/pq_pairs.pl and pq_pairs.md: 50 pairs for pqsign.pl from the reference model."""
import os
import thermomagic_ref as t
import pqsign_ref as p
from make_pairs import Atom, Term, pl, q, C, atoms

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
pairs = []


def add(cat, title, goal, expected):
    pairs.append((cat, title, goal, pl(expected)))


def B(x):
    return Atom('true' if x else 'false')


def yn(goal):
    return '( %s -> Out = true ; Out = false )' % goal


# hashing
for x in ['', 'a', 'thermomagic', 'post-quantum']:
    add('pq/hash', 'SHA-256 of %s (hex)' % q(x), "atom_codes(%s,Cs), h(Cs,H), hex(H,Out)" % q(x),
        Atom(p.hexs(p.h(list(x.encode())))))
add('pq/hash', 'Hex round trip of the bytes [0,15,16,255]', 'hex([0,15,16,255],X), hex_to_bytes(X,Out)', [0, 15, 16, 255])

# digits
for x in ['hello', 'thermomagic']:
    ds = p.digits(x)
    add('pq/digits', 'First 8 base-16 digits of the digest of %s' % q(x),
        'digits(%s,Ds), length(L,8), append(L,_,Ds), Out = L' % q(x), ds[:8])
    add('pq/digits', 'Checksum digits for %s' % q(x),
        'digits(%s,Ds), length(Ds,67), append(_,[A,B,C],Ds), Out = [A,B,C]' % q(x), ds[-3:])

# chains and leaves
add('pq/chain', 'A chain of length 0 returns its start', 'chain([1,2,3],0,0,5,5,Out)', [1, 2, 3])
sk0 = p.sk('lucian', 0, 0)
add('pq/chain', 'Secret value 0 of leaf 0 for seed lucian (hex)', 'sk(lucian,0,0,S), hex(S,Out)', Atom(p.hexs(sk0)))
add('pq/chain', 'End of chain 0 of leaf 0 for seed lucian (hex)', 'sk(lucian,0,0,S), chain(S,0,0,0,15,E), hex(E,Out)',
    Atom(p.hexs(p.chain(sk0, 0, 0, 0, 15))))
add('pq/chain', 'Walking 6 steps then 9 steps equals walking 15',
    yn('sk(lucian,2,5,S), chain(S,2,5,0,6,M), chain(M,2,5,6,15,E1), chain(S,2,5,0,15,E2), E1 == E2'), B(True))
for leaf in [0, 7]:
    add('pq/leaf', 'One-time public key of leaf %d for seed lucian (hex)' % leaf,
        'leaf_pk(lucian,%d,H), hex(H,Out)' % leaf, Atom(p.hexs(p.leaf_pk('lucian', leaf))))

# roots
for seed in ['lucian', 'claude', 'philosophy']:
    add('pq/root', 'Public key (Merkle root) for seed %s' % seed, 'public_root(%s,Out)' % q(seed), Atom(p.hexs(p.root(seed))))
add('pq/root', 'The authentication path has 4 nodes (tree height 4)',
    'levels(lucian,Ls), auth_path(Ls,5,P), length(P,Out)', 4)

R = p.hexs(p.root('lucian'))
# sign and verify
for leaf, msg in [(0, 'hello'), (3, 'thermomagic'), (15, 'last leaf'), (9, '')]:
    sig = p.sign('lucian', leaf, msg)
    add('pq/sign', 'Fingerprint of the signature of %s with leaf %d' % (q(msg), leaf),
        'sign(lucian,%d,%s,S), sig_fingerprint(S,Out)' % (leaf, q(msg)), Atom(p.sig_fingerprint(sig)))
    add('pq/verify', 'Signature of %s with leaf %d verifies' % (q(msg), leaf),
        yn("public_root(lucian,R), sign(lucian,%d,%s,S), verify(R,%s,S)" % (leaf, q(msg), q(msg))), B(p.verify(R, msg, sig)))
# tampering
add('pq/tamper', 'A signature does not verify a different message',
    yn("public_root(lucian,R), sign(lucian,3,hello,S), verify(R,hellp,S)"), B(p.verify(R, 'hellp', p.sign('lucian', 3, 'hello'))))
add('pq/tamper', 'A signature does not verify under another public key',
    yn("public_root(claude,R), sign(lucian,3,hello,S), verify(R,hello,S)"),
    B(p.verify(p.hexs(p.root('claude')), 'hello', p.sign('lucian', 3, 'hello'))))
s = p.sign('lucian', 3, 'hello')
v = [list(x) for x in s[1]]
v[10][0] ^= 1
add('pq/tamper', 'Flipping one bit of the signature makes it fail',
    yn("public_root(lucian,R), sign(lucian,3,hello,sig(L,V,P)), nth0(10,V,[B0|Bs]), B1 is B0 xor 1, "
       "nth0(10,V,_,Rest), nth0(10,V2,[B1|Bs],Rest), verify(R,hello,sig(L,V2,P))"),
    B(p.verify(R, 'hello', (3, v, s[2]))))
add('pq/tamper', 'Claiming a different leaf number makes it fail',
    yn("public_root(lucian,R), sign(lucian,3,hello,sig(_,V,P)), verify(R,hello,sig(4,V,P))"),
    B(p.verify(R, 'hello', (4, s[1], s[2]))))
add('pq/tamper', 'A signature with a missing chain value is rejected',
    yn("public_root(lucian,R), sign(lucian,3,hello,sig(L,[_|V],P)), verify(R,hello,sig(L,V,P))"), B(False))
add('pq/tamper', 'Leaf numbers outside 0..15 cannot sign', yn('sign(lucian,16,hello,_)'), B(False))

# key state
add('pq/state', 'sign_next uses leaves 0, 1, 2 in turn',
    "reset_keys(k1), sign_next(k1,a,sig(A,_,_)), sign_next(k1,b,sig(B,_,_)), sign_next(k1,c,sig(C,_,_)), Out = [A,B,C]", [0, 1, 2])
add('pq/state', 'A 17th signature is refused: each one-time key is used once',
    "reset_keys(k2), forall(between(1,16,_), sign_next(k2,m,_)), "
    "catch((sign_next(k2,m,_), Out = signed), error(keys_exhausted(_),_), Out = exhausted)", Atom('exhausted'))
add('pq/state', 'After a reset the first leaf is 0 again',
    "reset_keys(k3), sign_next(k3,a,_), reset_keys(k3), sign_next(k3,b,sig(L,_,_)), Out = L", 0)

# certificates
circs = [(2, [('t', 1), ('cnot', 0, 1), ('cnot', 0, 1), ('t', 1)]),
         (1, [('h', 0), ('h', 0), ('t', 0), ('t', 0)]),
         (2, [('t', 1), ('cnot', 0, 1), ('t', 1), ('cnot', 0, 1), ('t', 1)]),
         (3, [('cnot', 0, 2), ('t', 2), ('cnot', 1, 2), ('cnot', 1, 2), ('cnot', 0, 2), ('tdg', 0)])]
for i, c in enumerate(circs):
    cn = t.norm(c)
    rules, fin = t.simplify_proved(cn)
    add('pq/certificate', 'Certificate text for %s' % pl(C(c)),
        'norm(%s,C), simplify_proved(C,Rs,F), cert_text(C,Rs,F,Out)' % pl(C(c)), Atom(p.cert_text(cn, rules, fin)))
    cert = p.sign_proof('lucian', i, c)
    add('pq/certificate', 'Signed proof of %s verifies' % pl(C(c)),
        yn('public_root(lucian,R), sign_proof(lucian,%d,%s,Cert), verify_certificate(R,Cert)' % (i, pl(C(c)))),
        B(p.verify_certificate(R, cert)))

c = circs[0]
cert = p.sign_proof('lucian', 5, c)
add('pq/certificate', 'A certificate with a changed result is rejected',
    yn('public_root(lucian,R), sign_proof(lucian,5,%s,cert(C,Rs,_,S)), verify_certificate(R,cert(C,Rs,c(2,[rz(1,1)]),S))' % pl(C(c))),
    B(p.verify_certificate(R, (cert[0], cert[1], (2, [('rz', 1, 1)]), cert[3]))))
add('pq/certificate', 'A certificate with a changed list of rules is rejected',
    yn('public_root(lucian,R), sign_proof(lucian,5,%s,cert(C,_,F,S)), verify_certificate(R,cert(C,[fuse_phase],F,S))' % pl(C(c))),
    B(p.verify_certificate(R, (cert[0], ['fuse_phase'], cert[2], cert[3]))))
add('pq/certificate', 'A certificate for a different starting circuit is rejected',
    yn('public_root(lucian,R), sign_proof(lucian,5,%s,cert(_,Rs,F,S)), verify_certificate(R,cert(c(2,[rz(1,1),cx(0,1),cx(0,1),rz(1,1),h(0),h(0)]),Rs,F,S))' % pl(C(c))),
    B(p.verify_certificate(R, ((2, [('rz', 1, 1), ('cx', 0, 1), ('cx', 0, 1), ('rz', 1, 1), ('h', 0), ('h', 0)]), cert[1], cert[2], cert[3]))))
add('pq/certificate', 'A true certificate signed by someone else is rejected',
    yn('public_root(lucian,R), sign_proof(claude,5,%s,Cert), verify_certificate(R,Cert)' % pl(C(c))),
    B(p.verify_certificate(R, p.sign_proof('claude', 5, c))))
add('pq/certificate', 'A signed but false claim (T removed) fails the matrix check even with a valid signature',
    yn("public_root(lucian,R), C = c(1,[rz(0,1)]), F = c(1,[]), cert_text(C,[],F,T), sign(lucian,6,T,S), verify(R,T,S), verify_certificate(R,cert(C,[],F,S))"),
    B(False))
add('pq/certificate', 'Fingerprint of the signed proof of %s with leaf 5' % pl(C(c)),
    'sign_proof(lucian,5,%s,cert(_,_,_,S)), sig_fingerprint(S,Out)' % pl(C(c)), Atom(p.sig_fingerprint(cert[3])))

assert len(pairs) == 50, len(pairs)
lines = ['/*  pq_pairs.pl -- 50 input/output pairs for pqsign.pl (post-quantum signed proofs).',
         '    Generated by reference/make_pq_pairs.py from the Python reference model.',
         '    Run: swipl -q -g run_pq_tests -t halt thermomagic/tests/pq_pairs.pl */', '',
         ":- ensure_loaded('../thermomagic').", '',
         'run_pq_tests :-',
         '    findall(Id, pq(Id,_,_,_,_,_), Ids), length(Ids, Total),',
         '    aggregate_all(count, ( pq(Id,_,_,G,O,E), pq_check(Id, G, O, E) ), Passed),',
         '    format("Passed ~w of ~w~n", [Passed, Total]),',
         '    ( Passed =:= Total -> true ; halt(1) ).', '',
         'pq_check(Id, G, O, E) :-',
         '    (   catch(once(G), Err, (print_message(error, Err), fail)), O == E',
         '    ->  true',
         '    ;   format("FAILED ~w~n", [Id]), fail',
         '    ).', '']
for i, (cat, title, goal, exp) in enumerate(pairs, 1):
    lines.append('pq(%d, %s, %s, (%s), Out, %s).' % (i, q(cat), q(title), goal, exp))
open(os.path.join(ROOT, 'tests', 'pq_pairs.pl'), 'w').write('\n'.join(lines) + '\n')
md = ['# pqsign: 50 input/output pairs', '',
      'Run with `swipl -q -g run_pq_tests -t halt thermomagic/tests/pq_pairs.pl`. Expected values come from `reference/pqsign_ref.py`.', '']
for i, (cat, title, goal, exp) in enumerate(pairs, 1):
    md += ['## %d. %s' % (i, title), '', 'Category: `%s`' % cat, '', '```prolog', '?- %s.' % goal, 'Out = %s' % exp, '```', '']
open(os.path.join(ROOT, 'pq_pairs.md'), 'w').write('\n'.join(md))
print('wrote', len(pairs))
