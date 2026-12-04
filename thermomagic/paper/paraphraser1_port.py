"""Python port of Philosophy/paraphraser1.pl in automatic mode with cs on.

Splits text on the same separators, keeps separators and the same short words,
and replaces each other word by its first thesaurus entry [Word, Synonym], or
else [Synonym, Word], skipping entries that contain spaces. Unknown words stay.
Usage: python3 paraphraser1_port.py thesaurus.txt in.txt out.txt changes.tsv
"""
import json
import sys

SEPS = set("—⁃&#@~%`$?-+*^,()|.:;=_/[]<>{}\n\r \t\\\"!0123456789")
STOP = {"the", "a", "i", "on", "with", "of", "an", "for", "to", "was", "were", "and",
        "in", "my", "from", "out", "by"}


def split(text):
    toks, cur = [], ''
    for ch in text:
        if ch in SEPS:
            if cur:
                toks.append(cur)
                cur = ''
            toks.append(ch)
        else:
            cur += ch
    if cur:
        toks.append(cur)
    return toks


def main(thes, inp, out, changes):
    pairs = json.load(open(thes))
    fwd, back = {}, {}
    for w, s in pairs:
        if ' ' in w or ' ' in s:
            continue
        fwd.setdefault(w, s)
        back.setdefault(s, w)
    res, log = [], []
    for tok in split(open(inp).read()):
        if not tok[0].isalpha() or tok in STOP:
            res.append(tok)
            continue
        syn = fwd.get(tok, back.get(tok, tok))
        if syn != tok:
            log.append('%s\t%s' % (tok, syn))
        res.append(syn)
    open(out, 'w').write(''.join(res))
    open(changes, 'w').write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:5])
