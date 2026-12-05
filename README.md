# Einer gegen die Klasse

Quizshow für den Beamer zur Repetition von BKU1 FaBe EFZ (verkürzte Grundbildung), LS 1.01 bis LS 2.06, Fachrichtungen Kind und MmB.

Eine Person spielt vorne gegen die Klasse als Gegner-Wand: 48 Multiple-Choice-Fragen (A, B, C) mit Erklärung, vier Joker, Web-Audio-Töne, alles in einer einzigen HTML-Datei, die offline läuft.

## Inhalt

- `plan.md`: Umsetzungsplan (zwei Claude-Instanzen mit Opus 5.5 und Kreuzprüfung)
- `quellen/`: die 14 Fachlichen Zusammenfassungen LS 1.01 bis LS 2.06, aus denen die Fragen entstehen

## Stand

5.12.2026:
- 48 Fragen fertig und kreuzgeprüft (`quiz/fragen/LS-*.json`, zusammengeführt in `quiz/fragen.js`; Prüfprotokolle `quiz/pruefung-LS1.md`, `quiz/pruefung-LS2.md`).
- Die drei nach der Kreuzprüfung neu geschriebenen Fragen 1.02-1 bis 1.02-3 sind von Claude B quergeprüft, ok.
- App `quiz/index.html` fertig: alle 48 Fragen eingesetzt, im Browser durchgespielt, als Artifact veröffentlicht (Claude B).
- Ändert sich eine Frage: JSON anpassen, `fragen.js` neu erzeugen, Claude B setzt sie in `index.html` ein.

Werkzeuge: `python3 -I quiz/pruefe_fragen.py` prüft alle Fragen; `python3 -I quiz/baue_fragen_js.py` erzeugt `quiz/fragen.js` neu.
