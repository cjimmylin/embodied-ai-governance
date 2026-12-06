#!/usr/bin/env python3
"""Find near-duplicate sources (the same text published at more than one address, or pages that differ in a few words).

Usage: python3 -I 15_near_duplicates.py <tables_dir> <corpus.csv> [<corpus.csv> ...] [--threshold 0.8]

Each source's text (lower-cased, whitespace collapsed, first 40,000 characters) is cut into five-word shingles; a
64-value MinHash signature estimates the Jaccard similarity of any two sources; candidate pairs come from banding
(16 bands of 4). Sources whose estimated similarity is at least the threshold are linked, and linked sources form a
group. One source per group is kept as its representative (the longest text; the main corpus before the supplement).
Writes <tables_dir>/duplicates.csv: key, dup_group, dup_of (the representative's key), is_duplicate.
Only sources listed in <tables_dir>/docs.csv are considered. Link-level output: keep it out of the public repository.
"""
import csv, gzip, os, re, sys, zlib
from collections import defaultdict
import numpy as np
import pandas as pd

args = [x for x in sys.argv[1:] if not x.startswith("--")]
thr = float(next((x.split("=")[1] for x in sys.argv if x.startswith("--threshold=")), 0.8))
tdir, corpora = args[0], args[1:]
D = pd.read_csv(os.path.join(tdir, "docs.csv"), usecols=["key", "set", "text_words"], low_memory=False)
want = set(D.key); paths = {}
for c in corpora:
    base = os.path.dirname(os.path.dirname(os.path.abspath(c))) if "supplement" in os.path.basename(c) else None
    for r in csv.DictReader(open(c, encoding="utf8")):
        if r["key"] in want and r.get("text_path") and r["key"] not in paths:
            p = r["text_path"]
            paths[r["key"]] = p if os.path.isabs(p) or os.path.exists(p) else os.path.join(base or os.path.dirname(os.path.abspath(c)), p)
K, B, R = 64, 16, 4
rng = np.random.default_rng(11); PRIME = (1 << 61) - 1
a = rng.integers(1, PRIME, K, dtype=np.int64).astype(object); b = rng.integers(0, PRIME, K, dtype=np.int64).astype(object)
A32 = rng.integers(1, 2**31 - 1, K, dtype=np.int64); B32 = rng.integers(0, 2**31 - 1, K, dtype=np.int64); P32 = np.int64(2**31 - 1)
keys, sigs, n_sh = [], [], []
for k, p in sorted(paths.items()):
    try:
        with gzip.open(p, "rt", encoding="utf8", errors="replace") as f: t = f.read(60000)
    except Exception: continue
    w = re.sub(r"\s+", " ", t.lower())[:40000].split()
    if len(w) < 60: continue
    h = np.fromiter({zlib.crc32(" ".join(w[i:i + 5]).encode()) for i in range(len(w) - 4)}, dtype=np.int64) % P32
    sig = ((h[None, :] * A32[:, None] + B32[:, None]) % P32).min(axis=1)     # products stay below 2**62
    keys.append(k); sigs.append(sig); n_sh.append(len(h))
S = np.array(sigs); n = len(keys)
cand = set()
for band in range(B):
    buckets = defaultdict(list)
    for i in range(n): buckets[S[i, band * R:(band + 1) * R].tobytes()].append(i)
    for v in buckets.values():
        if 1 < len(v) <= 400:
            for x in range(len(v)):
                for y in range(x + 1, len(v)): cand.add((v[x], v[y]))
parent = list(range(n))
def find(x):
    while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
    return x
pairs = 0
for i, j in cand:
    if (S[i] == S[j]).mean() >= thr:
        pairs += 1; ri, rj = find(i), find(j)
        if ri != rj: parent[ri] = rj
groups = defaultdict(list)
for i in range(n): groups[find(i)].append(i)
info = D.set_index("key")
rows = []; g = 0
for members in groups.values():
    if len(members) < 2: continue
    g += 1
    rep = max(members, key=lambda i: (info.set.get(keys[i]) != "supplement", n_sh[i], keys[i]))
    for i in members: rows.append({"key": keys[i], "dup_group": g, "dup_of": keys[rep], "is_duplicate": i != rep})
O = pd.DataFrame(rows, columns=["key", "dup_group", "dup_of", "is_duplicate"]); O.to_csv(os.path.join(tdir, "duplicates.csv"), index=False)
print(f"sources compared: {n:,}; linked pairs: {pairs:,}; groups: {g:,}; sources marked as duplicates: {int(O.is_duplicate.sum()) if len(O) else 0:,}; "
      f"largest group: {O.dup_group.value_counts().max() if len(O) else 0}")
