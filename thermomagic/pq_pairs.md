# pqsign: 50 input/output pairs

Run with `swipl -q -g run_pq_tests -t halt thermomagic/tests/pq_pairs.pl`. Expected values come from `reference/pqsign_ref.py`.

## 1. SHA-256 of '' (hex)

Category: `pq/hash`

```prolog
?- atom_codes('',Cs), h(Cs,H), hex(H,Out).
Out = e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

## 2. SHA-256 of a (hex)

Category: `pq/hash`

```prolog
?- atom_codes(a,Cs), h(Cs,H), hex(H,Out).
Out = ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb
```

## 3. SHA-256 of thermomagic (hex)

Category: `pq/hash`

```prolog
?- atom_codes(thermomagic,Cs), h(Cs,H), hex(H,Out).
Out = '2672a70cca2ebc3f2b40ce7f81a29938be48b1d6ed701abac8e4fb574cffbf1a'
```

## 4. SHA-256 of 'post-quantum' (hex)

Category: `pq/hash`

```prolog
?- atom_codes('post-quantum',Cs), h(Cs,H), hex(H,Out).
Out = c33472600b32ace662ab6b5e0b9496d61eb5f76e13a5f46dc60c144def587a0c
```

## 5. Hex round trip of the bytes [0,15,16,255]

Category: `pq/hash`

```prolog
?- hex([0,15,16,255],X), hex_to_bytes(X,Out).
Out = [0,15,16,255]
```

## 6. First 8 base-16 digits of the digest of hello

Category: `pq/digits`

```prolog
?- digits(hello,Ds), length(L,8), append(L,_,Ds), Out = L.
Out = [9,3,10,9,1,7,8,14]
```

## 7. Checksum digits for hello

Category: `pq/digits`

```prolog
?- digits(hello,Ds), length(Ds,67), append(_,[A,B,C],Ds), Out = [A,B,C].
Out = [1,11,2]
```

## 8. First 8 base-16 digits of the digest of thermomagic

Category: `pq/digits`

```prolog
?- digits(thermomagic,Ds), length(L,8), append(L,_,Ds), Out = L.
Out = [7,9,5,5,3,2,14,6]
```

## 9. Checksum digits for thermomagic

Category: `pq/digits`

```prolog
?- digits(thermomagic,Ds), length(Ds,67), append(_,[A,B,C],Ds), Out = [A,B,C].
Out = [1,15,8]
```

## 10. A chain of length 0 returns its start

Category: `pq/chain`

```prolog
?- chain([1,2,3],0,0,5,5,Out).
Out = [1,2,3]
```

## 11. Secret value 0 of leaf 0 for seed lucian (hex)

Category: `pq/chain`

```prolog
?- sk(lucian,0,0,S), hex(S,Out).
Out = '5d60e2e3fe8ac839e89c29d83eed271ae4b1b2884f483352b9e5811661a34418'
```

## 12. End of chain 0 of leaf 0 for seed lucian (hex)

Category: `pq/chain`

```prolog
?- sk(lucian,0,0,S), chain(S,0,0,0,15,E), hex(E,Out).
Out = '497354fd06db66ad41318900d2eec778f88c15ebe139e3c04ef0c971b348b16e'
```

## 13. Walking 6 steps then 9 steps equals walking 15

Category: `pq/chain`

```prolog
?- ( sk(lucian,2,5,S), chain(S,2,5,0,6,M), chain(M,2,5,6,15,E1), chain(S,2,5,0,15,E2), E1 == E2 -> Out = true ; Out = false ).
Out = true
```

## 14. One-time public key of leaf 0 for seed lucian (hex)

Category: `pq/leaf`

```prolog
?- leaf_pk(lucian,0,H), hex(H,Out).
Out = '13f33008e3777ccb41092906d998a7f10c3b8be68ef79414da381c1b1eb586dd'
```

## 15. One-time public key of leaf 7 for seed lucian (hex)

Category: `pq/leaf`

```prolog
?- leaf_pk(lucian,7,H), hex(H,Out).
Out = b7b20eb7745a4639068873e6670ab83809b89eca972f96276fb05364f99376ec
```

## 16. Public key (Merkle root) for seed lucian

Category: `pq/root`

```prolog
?- public_root(lucian,Out).
Out = a74601531300cef31b65bf28d2a2a62287c72564ae3654bfcc6849c3b4efeaea
```

## 17. Public key (Merkle root) for seed claude

Category: `pq/root`

```prolog
?- public_root(claude,Out).
Out = '5a93706eda8ef81dfb0209a3035ab9ed822ab0a5bfa4c10d409bdbf26d7ecc9a'
```

## 18. Public key (Merkle root) for seed philosophy

Category: `pq/root`

```prolog
?- public_root(philosophy,Out).
Out = e0155804c205db019360a85c634d333b41ef4c5b915ab1cbc3631b9a7242d2ed
```

## 19. The authentication path has 4 nodes (tree height 4)

Category: `pq/root`

```prolog
?- levels(lucian,Ls), auth_path(Ls,5,P), length(P,Out).
Out = 4
```

## 20. Fingerprint of the signature of hello with leaf 0

Category: `pq/sign`

```prolog
?- sign(lucian,0,hello,S), sig_fingerprint(S,Out).
Out = '3d65ee1a672aec462a7a68409e63e95598f8028c223a135574e517448bbbea44'
```

## 21. Signature of hello with leaf 0 verifies

Category: `pq/verify`

```prolog
?- ( public_root(lucian,R), sign(lucian,0,hello,S), verify(R,hello,S) -> Out = true ; Out = false ).
Out = true
```

## 22. Fingerprint of the signature of thermomagic with leaf 3

Category: `pq/sign`

```prolog
?- sign(lucian,3,thermomagic,S), sig_fingerprint(S,Out).
Out = '92b572c3d23bd035f0e7edd5bc69935bcf5fbd52c09169c65fa1143f4e9d8695'
```

## 23. Signature of thermomagic with leaf 3 verifies

Category: `pq/verify`

```prolog
?- ( public_root(lucian,R), sign(lucian,3,thermomagic,S), verify(R,thermomagic,S) -> Out = true ; Out = false ).
Out = true
```

## 24. Fingerprint of the signature of 'last leaf' with leaf 15

Category: `pq/sign`

```prolog
?- sign(lucian,15,'last leaf',S), sig_fingerprint(S,Out).
Out = b54015140ea8cfb00870de7690ef89cd7c7bfc6e5bf584dae11a739d6f363904
```

## 25. Signature of 'last leaf' with leaf 15 verifies

Category: `pq/verify`

```prolog
?- ( public_root(lucian,R), sign(lucian,15,'last leaf',S), verify(R,'last leaf',S) -> Out = true ; Out = false ).
Out = true
```

## 26. Fingerprint of the signature of '' with leaf 9

Category: `pq/sign`

```prolog
?- sign(lucian,9,'',S), sig_fingerprint(S,Out).
Out = f61e9e4c2bc4392918f9bc224775a2ee5bc99049d8263dbcd9b8f5649d05db74
```

## 27. Signature of '' with leaf 9 verifies

Category: `pq/verify`

```prolog
?- ( public_root(lucian,R), sign(lucian,9,'',S), verify(R,'',S) -> Out = true ; Out = false ).
Out = true
```

## 28. A signature does not verify a different message

Category: `pq/tamper`

```prolog
?- ( public_root(lucian,R), sign(lucian,3,hello,S), verify(R,hellp,S) -> Out = true ; Out = false ).
Out = false
```

## 29. A signature does not verify under another public key

Category: `pq/tamper`

```prolog
?- ( public_root(claude,R), sign(lucian,3,hello,S), verify(R,hello,S) -> Out = true ; Out = false ).
Out = false
```

## 30. Flipping one bit of the signature makes it fail

Category: `pq/tamper`

```prolog
?- ( public_root(lucian,R), sign(lucian,3,hello,sig(L,V,P)), nth0(10,V,[B0|Bs]), B1 is B0 xor 1, nth0(10,V,_,Rest), nth0(10,V2,[B1|Bs],Rest), verify(R,hello,sig(L,V2,P)) -> Out = true ; Out = false ).
Out = false
```

## 31. Claiming a different leaf number makes it fail

Category: `pq/tamper`

```prolog
?- ( public_root(lucian,R), sign(lucian,3,hello,sig(_,V,P)), verify(R,hello,sig(4,V,P)) -> Out = true ; Out = false ).
Out = false
```

## 32. A signature with a missing chain value is rejected

Category: `pq/tamper`

```prolog
?- ( public_root(lucian,R), sign(lucian,3,hello,sig(L,[_|V],P)), verify(R,hello,sig(L,V,P)) -> Out = true ; Out = false ).
Out = false
```

## 33. Leaf numbers outside 0..15 cannot sign

Category: `pq/tamper`

```prolog
?- ( sign(lucian,16,hello,_) -> Out = true ; Out = false ).
Out = false
```

## 34. sign_next uses leaves 0, 1, 2 in turn

Category: `pq/state`

```prolog
?- reset_keys(k1), sign_next(k1,a,sig(A,_,_)), sign_next(k1,b,sig(B,_,_)), sign_next(k1,c,sig(C,_,_)), Out = [A,B,C].
Out = [0,1,2]
```

## 35. A 17th signature is refused: each one-time key is used once

Category: `pq/state`

```prolog
?- reset_keys(k2), forall(between(1,16,_), sign_next(k2,m,_)), catch((sign_next(k2,m,_), Out = signed), error(keys_exhausted(_),_), Out = exhausted).
Out = exhausted
```

## 36. After a reset the first leaf is 0 again

Category: `pq/state`

```prolog
?- reset_keys(k3), sign_next(k3,a,_), reset_keys(k3), sign_next(k3,b,sig(L,_,_)), Out = L.
Out = 0
```

## 37. Certificate text for c(2,[t(1),cnot(0,1),cnot(0,1),t(1)])

Category: `pq/certificate`

```prolog
?- norm(c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),C), simplify_proved(C,Rs,F), cert_text(C,Rs,F,Out).
Out = 'thermomagic-proof-v1|n=2|rz1_1 cx01 cx01 rz1_1|cancel_cx,fuse_phase|rz1_2'
```

## 38. Signed proof of c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]) verifies

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), sign_proof(lucian,0,c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),Cert), verify_certificate(R,Cert) -> Out = true ; Out = false ).
Out = true
```

## 39. Certificate text for c(1,[h(0),h(0),t(0),t(0)])

Category: `pq/certificate`

```prolog
?- norm(c(1,[h(0),h(0),t(0),t(0)]),C), simplify_proved(C,Rs,F), cert_text(C,Rs,F,Out).
Out = 'thermomagic-proof-v1|n=1|h0 h0 rz0_1 rz0_1|cancel_h,fuse_phase|rz0_2'
```

## 40. Signed proof of c(1,[h(0),h(0),t(0),t(0)]) verifies

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), sign_proof(lucian,1,c(1,[h(0),h(0),t(0),t(0)]),Cert), verify_certificate(R,Cert) -> Out = true ; Out = false ).
Out = true
```

## 41. Certificate text for c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)])

Category: `pq/certificate`

```prolog
?- norm(c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)]),C), simplify_proved(C,Rs,F), cert_text(C,Rs,F,Out).
Out = 'thermomagic-proof-v1|n=2|rz1_1 cx01 rz1_1 cx01 rz1_1|merge_parity|rz1_2 cx01 rz1_1 cx01'
```

## 42. Signed proof of c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)]) verifies

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), sign_proof(lucian,2,c(2,[t(1),cnot(0,1),t(1),cnot(0,1),t(1)]),Cert), verify_certificate(R,Cert) -> Out = true ; Out = false ).
Out = true
```

## 43. Certificate text for c(3,[cnot(0,2),t(2),cnot(1,2),cnot(1,2),cnot(0,2),tdg(0)])

Category: `pq/certificate`

```prolog
?- norm(c(3,[cnot(0,2),t(2),cnot(1,2),cnot(1,2),cnot(0,2),tdg(0)]),C), simplify_proved(C,Rs,F), cert_text(C,Rs,F,Out).
Out = 'thermomagic-proof-v1|n=3|cx02 rz2_1 cx12 cx12 cx02 rz0_7|cancel_cx|cx02 rz2_1 cx02 rz0_7'
```

## 44. Signed proof of c(3,[cnot(0,2),t(2),cnot(1,2),cnot(1,2),cnot(0,2),tdg(0)]) verifies

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), sign_proof(lucian,3,c(3,[cnot(0,2),t(2),cnot(1,2),cnot(1,2),cnot(0,2),tdg(0)]),Cert), verify_certificate(R,Cert) -> Out = true ; Out = false ).
Out = true
```

## 45. A certificate with a changed result is rejected

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), sign_proof(lucian,5,c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),cert(C,Rs,_,S)), verify_certificate(R,cert(C,Rs,c(2,[rz(1,1)]),S)) -> Out = true ; Out = false ).
Out = false
```

## 46. A certificate with a changed list of rules is rejected

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), sign_proof(lucian,5,c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),cert(C,_,F,S)), verify_certificate(R,cert(C,[fuse_phase],F,S)) -> Out = true ; Out = false ).
Out = false
```

## 47. A certificate for a different starting circuit is rejected

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), sign_proof(lucian,5,c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),cert(_,Rs,F,S)), verify_certificate(R,cert(c(2,[rz(1,1),cx(0,1),cx(0,1),rz(1,1),h(0),h(0)]),Rs,F,S)) -> Out = true ; Out = false ).
Out = false
```

## 48. A true certificate signed by someone else is rejected

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), sign_proof(claude,5,c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),Cert), verify_certificate(R,Cert) -> Out = true ; Out = false ).
Out = false
```

## 49. A signed but false claim (T removed) fails the matrix check even with a valid signature

Category: `pq/certificate`

```prolog
?- ( public_root(lucian,R), C = c(1,[rz(0,1)]), F = c(1,[]), cert_text(C,[],F,T), sign(lucian,6,T,S), verify(R,T,S), verify_certificate(R,cert(C,[],F,S)) -> Out = true ; Out = false ).
Out = false
```

## 50. Fingerprint of the signed proof of c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]) with leaf 5

Category: `pq/certificate`

```prolog
?- sign_proof(lucian,5,c(2,[t(1),cnot(0,1),cnot(0,1),t(1)]),cert(_,_,_,S)), sig_fingerprint(S,Out).
Out = '095f8250aeb3e7984f3ec40ec35a768cb3cdbd2179319a2f36c2c4a0782b3503'
```
