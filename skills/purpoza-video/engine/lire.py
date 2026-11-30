"""Transcription lisible d'une pub : une ligne par phrase courte, avec le temps de départ (aide à écrire pubs/NN.py).
Usage : lire.py <projet> NN"""
import json, sys
from pathlib import Path
w = []
for a, b, tx in json.load(open(Path(sys.argv[1]).expanduser() / f"plan/{sys.argv[2]}.json")):
    s = tx.strip()
    if not s or s.startswith("["):
        continue
    if tx.startswith(" ") or not w:
        w.append([a, s])
    else:
        w[-1][1] += s
line = []
for a, s in w:
    line.append(f"{s}" if line and len(line) % 4 else f"[{a:.1f}]{s}")
    if s[-1] in ".?!" or len(line) >= 14:
        print(" ".join(line))
        line = []
if line:
    print(" ".join(line))
