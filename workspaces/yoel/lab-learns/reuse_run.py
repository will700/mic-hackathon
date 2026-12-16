"""One answer counts for the rest of its series. Used by reuse.py and today.py"""
import numpy as np

def run(G, k, e, most, rng):
    """G: the 'bad' list of each series. Returns asked, accepted unseen, bad in it, sent back unseen, good in it."""
    out = np.zeros(5); G = sorted(G, key=len, reverse=True)[:most]
    for b in G:
        n = len(b); ix = rng.permutation(n); said = b[ix] ^ (rng.random(n) < e)
        if n <= k: out[0] += n; continue
        rest = b[ix[k:]]
        if said[:k].all(): out += (k, 0, 0, len(rest), (~rest).sum())
        elif not said[:k].any(): out += (k, len(rest), rest.sum(), 0, 0)
        else: out[0] += n
    return out
