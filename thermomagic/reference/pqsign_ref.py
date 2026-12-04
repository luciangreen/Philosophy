"""Python reference model of pqsign.pl: hash-based (post-quantum) signatures for proofs.

WOTS one-time signatures (w = 16, SHA-256) under a Merkle tree of 16 leaves.
Mirrors the Prolog step for step; used to compute the expected outputs.
"""
import hashlib
import thermomagic_ref as t

LEAVES = 16
HEIGHT = 4
CHAINS = 67


def h(bs):
    return list(hashlib.sha256(bytes(bs)).digest())


def hexs(bs):
    return bytes(bs).hex()


def sk(seed, leaf, i):
    return h(list(seed.encode('ascii')) + [0x53, leaf, i])


def chain(x, leaf, i, j, end):
    while j < end:
        x = h([leaf, i, j] + x)
        j += 1
    return x


def msg_digest(text):
    return h([0x4D] + list(text.encode('ascii')))


def digits(text):
    d = msg_digest(text)
    ds = []
    for b in d:
        ds += [b >> 4, b & 15]
    c = sum(15 - x for x in ds)
    return ds + [(c >> 8) & 15, (c >> 4) & 15, c & 15]


def leaf_pk(seed, leaf):
    flat = []
    for i in range(CHAINS):
        flat += chain(sk(seed, leaf, i), leaf, i, 0, 15)
    return h([0x4C] + flat)


def levels(seed):
    lv = [[leaf_pk(seed, l) for l in range(LEAVES)]]
    while len(lv[-1]) > 1:
        cur = lv[-1]
        lv.append([h([0x4E] + cur[k] + cur[k + 1]) for k in range(0, len(cur), 2)])
    return lv


def root(seed):
    return levels(seed)[-1][0]


def auth_path(seed, leaf):
    lv = levels(seed)
    path, idx = [], leaf
    for level in lv[:-1]:
        path.append(level[idx ^ 1])
        idx >>= 1
    return path


def sign(seed, leaf, text):
    ds = digits(text)
    vals = [chain(sk(seed, leaf, i), leaf, i, 0, ds[i]) for i in range(CHAINS)]
    return (leaf, vals, auth_path(seed, leaf))


def root_from_sig(text, sig):
    leaf, vals, path = sig
    ds = digits(text)
    flat = []
    for i in range(CHAINS):
        flat += chain(vals[i], leaf, i, ds[i], 15)
    node = h([0x4C] + flat)
    idx = leaf
    for sib in path:
        node = h([0x4E] + (node + sib if idx % 2 == 0 else sib + node))
        idx >>= 1
    return node


def verify(root_hex, text, sig):
    return hexs(root_from_sig(text, sig)) == root_hex


def cert_text(c, rules, final):
    return 'thermomagic-proof-v1|n=%d|%s|%s|%s' % (c[0], t.surface(c), ','.join(rules), t.surface(final))


def sign_proof(seed, leaf, c):
    c = t.norm(c)
    rules, final = t.simplify_proved(c)
    return (c, rules, final, sign(seed, leaf, cert_text(c, rules, final)))


def replay(c, rules, final):
    for r in rules:
        s = t.step(c)
        if s is None or s[0] != r:
            return False
        c = s[1]
    return c == final


def verify_certificate(root_hex, cert):
    c, rules, final, sig = cert
    return replay(c, rules, final) and t.equiv(c, final) and verify(root_hex, cert_text(c, rules, final), sig)


def sig_fingerprint(sig):
    leaf, vals, path = sig
    flat = []
    for v in vals + path:
        flat += v
    return hexs(h(flat))
