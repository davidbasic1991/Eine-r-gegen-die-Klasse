#!/usr/bin/env python3
"""Prüft quiz/fragen/LS-*.json gegen Schema und Verteilung. Exit 1 bei Fehler.
Aufruf: python3 -I quiz/pruefe_fragen.py [--nur LS-1]  (--nur prüft nur Dateien mit diesem Präfix)"""
import json, sys, glob, os, re
from collections import Counter

SOLL = {"LS 1.01":3,"LS 1.02":3,"LS 1.03":3,"LS 1.04":4,"LS 1.05":3,"LS 1.06":4,"LS 1.07":3,"LS 1.08":3,
        "LS 2.01":4,"LS 2.02":4,"LS 2.03":3,"LS 2.04":4,"LS 2.05":4,"LS 2.06":3}
FELDER = ["id","ls","thema","frage","antworten","richtig","erklaerung","quelle"]
hier = os.path.dirname(os.path.abspath(__file__))
nur = sys.argv[sys.argv.index("--nur")+1] if "--nur" in sys.argv else None
soll = {k:v for k,v in SOLL.items() if not nur or k.replace("LS ","LS-").startswith(nur)}
dateien = sorted(glob.glob(os.path.join(hier,"fragen","LS-*.json")))
if nur: dateien = [d for d in dateien if os.path.basename(d).startswith(nur)]
fehler, alle, ids = [], [], set()

def ohne_zitate(s):  # «…»-Zitate dürfen ß enthalten
    return re.sub(r"«[^»]*»","",s)

for d in dateien:
    try: daten = json.load(open(d,encoding="utf-8"))
    except Exception as e: fehler.append(f"{os.path.basename(d)}: kein gültiges JSON ({e})"); continue
    if not isinstance(daten,list): fehler.append(f"{os.path.basename(d)}: Liste erwartet"); continue
    for f in daten:
        fid = f.get("id","?")
        for k in FELDER:
            if k not in f or f[k] in ("",None): fehler.append(f"{fid}: Feld «{k}» fehlt")
        if fid in ids: fehler.append(f"{fid}: id doppelt")
        ids.add(fid)
        a = f.get("antworten",{})
        if sorted(a.keys()) != ["A","B","C"]: fehler.append(f"{fid}: Antworten müssen genau A, B, C sein")
        elif len({v.strip().lower() for v in a.values()}) != 3: fehler.append(f"{fid}: Antworten nicht verschieden")
        if f.get("richtig") not in ("A","B","C"): fehler.append(f"{fid}: richtig ∉ {{A,B,C}}")
        if f.get("ls") not in SOLL: fehler.append(f"{fid}: unbekannte LS {f.get('ls')}")
        texte = [f.get("frage",""), f.get("erklaerung",""), f.get("thema","")] + list(a.values())
        if any("ß" in ohne_zitate(t) for t in texte): fehler.append(f"{fid}: «ß» ausserhalb eines Zitats")
        if any(c in t for t in texte for c in "–—"): fehler.append(f"{fid}: Gedanken- oder Geviertstrich")
        if re.search(r"[\"„“”]", " ".join(texte)): fehler.append(f"{fid}: Anführungszeichen nicht «»")
        alle.append(f)

zahl = Counter(f.get("ls") for f in alle)
for ls,n in soll.items():
    if zahl.get(ls,0) != n: fehler.append(f"{ls}: {zahl.get(ls,0)} statt {n} Fragen")
total = sum(soll.values())
if len(alle) != total: fehler.append(f"{len(alle)} von {total} Fragen")
if not nur and len(alle) == total:
    b = Counter(f.get("richtig") for f in alle)
    for x in "ABC":
        if not 12 <= b.get(x,0) <= 20: fehler.append(f"Buchstabe {x}: {b.get(x,0)}× (erlaubt 12–20)")
if fehler:
    print("FAIL"); [print(" -", e) for e in fehler]; sys.exit(1)
b = Counter(f.get("richtig") for f in alle)
print(f"OK {len(alle)} Fragen · A {b['A']} · B {b['B']} · C {b['C']}")
