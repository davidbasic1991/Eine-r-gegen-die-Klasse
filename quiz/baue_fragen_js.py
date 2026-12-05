#!/usr/bin/env python3
"""Führt quiz/fragen/LS-*.json zu quiz/fragen.js zusammen (const FRAGEN = [...]).
Aufruf: python3 -I quiz/baue_fragen_js.py  (prüft vorher mit pruefe_fragen.py)"""
import json, glob, os, subprocess, sys
hier = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([sys.executable, "-I", os.path.join(hier, "pruefe_fragen.py")], capture_output=True, text=True)
print(r.stdout.strip())
if r.returncode: sys.exit(1)
alle = []
for d in sorted(glob.glob(os.path.join(hier, "fragen", "LS-*.json"))):
    alle += json.load(open(d, encoding="utf-8"))
zeilen = ",\n".join("  " + json.dumps(f, ensure_ascii=False) for f in alle)
open(os.path.join(hier, "fragen.js"), "w", encoding="utf-8").write(
    "// Erzeugt aus quiz/fragen/LS-*.json mit quiz/baue_fragen_js.py. Nicht von Hand ändern.\n"
    f"const FRAGEN = [\n{zeilen}\n];\n")
print(f"fragen.js: {len(alle)} Fragen")
