# «Einer gegen die Klasse» Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Eine offline lauffähige Single-File-HTML-Quizshow für den Beamer (eine Person gegen die Klasse) mit 48 Fragen aus den Fachlichen Zusammenfassungen LS 1.01–2.06, veröffentlicht nur als Artifact.

**Architecture:** Eine Datei `index.html` mit drei Blöcken: `<style>` (Design), `const FRAGEN = [...]` (Daten, leicht erweiterbar), `<script>` mit Zustandsautomat (`state.phase`) und Rendering je Phase. Fragen entstehen pro LS durch Subagenten aus den lokalen HTML-Zusammenfassungen und werden vor dem Einbau einzeln gegen ihren Absatz geprüft.

**Tech Stack:** HTML5, CSS (Animationen, backdrop-filter), Vanilla JS, Web Audio API. Keine externen Dateien.

## Global Constraints

- Arbeitsort: dieses Repo `github.com/davidbasic1991/Eine-r-gegen-die-Klasse` (Ordner `quiz/`); **keine Datei im Tresor**. Fertige App zusätzlich als Artifact.
- Quellen nur lesen: `quellen/LS 1.01 … LS 2.06 — Fachliche Zusammenfassung.html` in diesem Repo (14 Dateien; Kopie aus dem Tresor `00 Zusammenfassungen/`, gleich wie Drive-Ordner «Zusammenfassungen»).
- Subagenten: nur Opus 5.5 (Fable nicht verfügbar). Zwei Claude-Instanzen arbeiten gleichzeitig, siehe «Arbeitsteilung».
- Name: «Einer gegen die Klasse». Kein Name, Logo, Look oder Ton der TV-Show «1 gegen 100» / SRF.
- Fachrichtung: Kind und MmB gemischt, fachrichtungsneutral; nur Inhalte ohne Fallbeispiel oder mit Fallbeispiel, das für beide passt.
- Sprache: Deutsch, Schweizer «ss», Anführungszeichen «», keine Gedanken-/Geviertstriche in Fragetexten (ausser SLP-Doppelbegriffe), Sie-Form wo Anrede nötig.
- Genau 3 Antworten A/B/C; Distraktoren fachlich plausibel (typische Verwechslungen).
- Keine Daten von Lernenden in der Datei; keine Speicherung (kein localStorage).
- Design: dunkles Braun (Basix), Gold-Neon, Glaskarten; Schrift `Inter, system-ui, sans-serif`; Mindestschrift Frage ≥ 2.6rem bei 1920×1080, Antworten ≥ 2rem.
- Punkte: 100 pro ausgeschiedenem Gegner, 200 mit 2-fach-Joker. Countdown Klasse 15 s, Spickzettel 15 s.

## Arbeitsteilung (Stand 5.12.2026, ersetzt die Variante «Maximum» mit Fable)

Zwei Claude-Instanzen (je Opus 5.5) arbeiten gleichzeitig, jede mit eigenen Opus-Subagenten (einer pro LS):

| | **Claude A** (Davids Mac) | **Claude B** (anderer Account) |
|---|---|---|
| Fragen | LS 1.01–1.08, 8 Subagenten, 26 Fragen | LS 2.01–2.06, 6 Subagenten, 22 Fragen |
| App | – | `quiz/index.html` (Task 2), zuerst mit 3 Testfragen im Schema |
| Kreuzprüfung | 1 Prüf-Subagent prüft LS 2.x → `quiz/pruefung-LS2.md` | 1 Prüf-Subagent prüft LS 1.x → `quiz/pruefung-LS1.md` |
| Abschluss | `quiz/pruefe_fragen.py`, Befunde zu LS 1.x einarbeiten, `quiz/fragen.js` (alle 48) | Befunde zu LS 2.x einarbeiten, `fragen.js` in `index.html` einsetzen, Task 3 (Test), Artifact |

**Dateihoheit (nur eigene Dateien schreiben):** A: `quiz/fragen/LS-1.*.json`, `quiz/pruefe_fragen.py`, `quiz/fragen.js`, `quiz/pruefung-LS2.md`. B: `quiz/fragen/LS-2.*.json`, `quiz/index.html`, `quiz/pruefung-LS1.md`. `plan.md` und `README.md` ändert nur A.

**Ablauf über `main`:** vor jedem Push `git pull --rebase`. Fertig-Signale als Commit-Titel: `Fragen LS 1.x fertig`, `Fragen LS 2.x fertig`, `Prüfung LS 1.x fertig`, `Prüfung LS 2.x fertig`, `App bereit für Fragen`. Kreuzprüfung startet, sobald das Fertig-Signal der anderen Seite im Log steht.

**Format der Prüfdatei:** Tabelle `id · Befund (ok | falsch | zweideutig | Distraktor auch richtig | nicht neutral | Quelle falsch) · Begründung mit Zitat aus der Quelle · Vorschlag`. Die Prüfseite ändert keine fremden JSON-Dateien.

---

## Datenschema (von Task 1 erzeugt, von Task 2 konsumiert)

```js
const FRAGEN = [
  {
    id: "1.02-1",
    ls: "LS 1.02",
    thema: "Stress",
    frage: "…?",
    antworten: { A: "…", B: "…", C: "…" },
    richtig: "B",
    erklaerung: "… (max. 2 Sätze)",
    quelle: "Buchkürzel, S. 123"
  },
  // …
];
```

Verteilung (48): je 3 aus LS 1.01, 1.02, 1.03, 1.05, 1.07, 1.08, 2.03, 2.06; je 4 aus LS 1.04, 1.06, 2.01, 2.02, 2.04, 2.05. Richtige Buchstaben über alle Fragen ungefähr gleich verteilt (je ~16).

---

### Task 1: Fragen erzeugen und prüfen

**Files:**
- Create: `quiz/fragen/LS-x.xx.json` (14 Dateien), `quiz/fragen.js` (zusammengeführt)
- Create: `quiz/pruefe_fragen.py`

**Interfaces:**
- Produces: `quiz/fragen.js` mit `const FRAGEN = [...]` laut Schema.

- [ ] **Step 1: Prüfskript schreiben** (`pruefe_fragen.py`): lädt alle JSON, prüft Pflichtfelder, `richtig ∈ {A,B,C}`, 3 verschiedene Antworten, Anzahl pro LS laut Verteilung, Summe 48, kein «ß» (ausser Zitat), keine `–`/`—` im Fragetext, Buchstabenverteilung je 12–20. Gibt Fehler aus, Exit 1 bei Fehler.
- [ ] **Step 2: Skript ohne Daten laufen lassen** → Erwartet: FAIL «0 von 48».
- [ ] **Step 3: Frage-Subagenten, einer pro LS** (A: F01–F08, B: F09–F14, je parallel gestartet, Modell **Opus 5.5** `claude-opus-5-5`): Jeder liest nur seine Zusammenfassung als Text (HTML→Text mit Python `-I`), schreibt `LS-x.xx.json` laut Schema und Verteilung (3 oder 4 Fragen), Quelle = Buch und Seite aus dem Absatz, fachrichtungsneutral (kein Fallbeispiel oder eines, das für Kind und MmB passt), Lehrpersonen-Ebene darf nicht als Wissen für die Frage dienen, nur Lernenden-Text. Rückgabe: Pfad der JSON-Datei und je Frage der zitierte Satz aus der Quelle, auf dem die Lösung beruht.

  | Agent | LS | Fragen |
  |---|---|---|
  | F01 | LS 1.01 | 3 |
  | F02 | LS 1.02 | 3 |
  | F03 | LS 1.03 | 3 |
  | F04 | LS 1.04 | 4 |
  | F05 | LS 1.05 | 3 |
  | F06 | LS 1.06 | 4 |
  | F07 | LS 1.07 | 3 |
  | F08 | LS 1.08 | 3 |
  | F09 | LS 2.01 | 4 |
  | F10 | LS 2.02 | 4 |
  | F11 | LS 2.03 | 3 |
  | F12 | LS 2.04 | 4 |
  | F13 | LS 2.05 | 4 |
  | F14 | LS 2.06 | 3 |

- [ ] **Step 4: Kreuzprüfung, je 1 Prüf-Subagent** (Modell **Opus 5.5**, frisch gestartet, prüft die Fragen der **anderen** Instanz, sieht nur deren JSON-Dateien und die Quellen): prüft jede Frage auf (a) Lösung stimmt laut Quelle, (b) kein Distraktor ist ebenfalls richtig, (c) fachrichtungsneutral, (d) eindeutig formuliert, (e) Quelle/Seite stimmt. Rückgabe: Tabelle `id · Befund · Vorschlag`.
- [ ] **Step 4b: Inhaltsprüfung durch mich**: Befunde des Prüfers einarbeiten; zusätzlich jede Frage gegen ihren Absatz (grep der Kernaussage in der Quelle); falsche/zweideutige Fragen korrigieren.
- [ ] **Step 5: Prüfskript laufen lassen** → Erwartet: «OK 48 Fragen», Exit 0. Danach `fragen.js` zusammenführen.

### Task 2: App bauen

**Files:**
- Create: `quiz/index.html` (Struktur, CSS, JS; FRAGEN aus Task 1 inline eingefügt)

**Interfaces:**
- Consumes: `FRAGEN` (Schema oben).
- Zustand: `state = { phase, kandidat, gegnerTotal, gegner:[{nr, aktiv}], punkte, rundenpunkte, frageIdx, reihenfolge, joker:{doppel:1, abc:1, skip:2, spick:1}, doppelAktiv, abcAktiv, gewaehlt, mute }`
- Phasen: `start → frage (gestaffelt) → countdown (15 s) → wahl → bestaetigen → aufloesung → eingabe (Slider falsche Gegner) → ausscheiden (Animation) → entscheid (sichern | weiter)`; Nebenpfade `gameover → auslosung → frage`, `sieg (Konfetti)`, `gesichert`.

- [ ] **Step 1: Gerüst + Design**: Header (Titel, Kandidat, Punkte mit Zähleranimation, Mute oben rechts), Gegner-Wand (Raster, nummerierte leuchtende Kacheln), Bühne (Frage/Antworten), Joker-Leiste, unauffällige Toolbar unten (Nächste Frage, Joker zurücksetzen, Neues Spiel, Fragen-Übersicht).
- [ ] **Step 2: Startbildschirm**: Name, Anzahl Gegner (1–100, Standard 20), Start.
- [ ] **Step 3: Rundenablauf**: gestaffeltes Einblenden, Countdown-Ring mit Spannungston, Wahl → Modal «Wirklich einloggen?» → Puls-Animation → Auflösung (richtig grün / falsch rot) + Erklärung + Quelle.
- [ ] **Step 4: Auswertung**: Slider + Zahlenfeld (0 … aktive Gegner) → zufällige aktive Kacheln erlöschen gestaffelt (Flackern, Zusammenfallen, Ausgrauen) → Punkte = n × (doppelAktiv ? 200 : 100), nicht bei abcAktiv → Entscheid «Punkte sichern & aussteigen» / «Weiterspielen». Alle Gegner weg → Sieg mit Konfetti.
- [ ] **Step 5: Falsche Antwort**: Slider trotzdem (falsche Gegner scheiden aus), dann Game-Over-Screen, Punkte verfallen, Losrad lost aus aktiven Nummern die nächste Person (Name eingebbar, Standard «Gegner Nr. X»), Kachel verlässt Wand, Start mit 0 Punkten.
- [ ] **Step 6: Joker**: 2-fach (vor dem Einloggen), ABC (Eingabe A/B/C-Zahlen der Klasse, Anzeige als Balken, Runde ohne Punkte), Überspringen ×2 (Lösung zeigen, Slider, Gegner scheiden aus, Punktestand halbiert, keine Rundenpunkte), Spickzettel (15-s-Overlay-Timer). Verbrauchte Joker ausgegraut.
- [ ] **Step 7: Sounds** (Web Audio, Oszillatoren): Spannung (Puls während Countdown), Einloggen, Richtig (Dur-Arpeggio), Falsch (fallender Ton), Ausscheiden (kurzer Knack). Mute schaltet alles.
- [ ] **Step 8: Fragen-Übersicht**: Overlay-Tabelle aller Fragen (LS, Frage, Lösung), Klick springt zu Frage.
- [ ] **Step 9: Tastatur für Lehrperson**: N nächste Frage, M mute, Esc schliesst Overlays.

### Task 3: Prüfen und veröffentlichen

- [ ] **Step 1:** `index.html` im Browser-Pane öffnen (file:// über preview_start url), Konsole fehlerfrei.
- [ ] **Step 2:** Durchspielen bei 1920×1080: richtige Runde mit 2-fach-Joker (Punkte 200 × n), ABC-Joker (0 Punkte), Überspringen (Halbierung), Spickzettel-Timer, falsche Antwort → Auslosung, Sieg mit 3 Gegnern → Konfetti, Sichern.
- [ ] **Step 3:** Screenshot als Beleg; Lesbarkeit bei 1280×720 prüfen.
- [ ] **Step 4:** `guide` (topic pages, design) lesen, dann `publish_files` mit `index.html`, Titel «Einer gegen die Klasse · LS 1.01–2.06», Icon `quiz`. Link an David.

## Selbstprüfung gegen den Auftrag
Abschnitt 1 → Task 1 · Abschnitt 2 (Start, Wand, Ablauf 1–6) → Task 2 Steps 2–5 · Abschnitt 3 → Step 6 · Abschnitt 4 (Design, Animationen, Sounds, Toolbar) → Steps 1, 3, 4, 7, 8 · Abschnitt 5 → Task 3 Step 4.

## Hinweise Claude A (5.12.2026)
- Zählung korrigiert: LS 1.x hat 26 Fragen (3+3+3+4+3+4+3+3), LS 2.x 22 Fragen (4+4+3+4+4+3); die Anzahl pro LS gilt unverändert.
- Prüfskript: `python3 -I quiz/pruefe_fragen.py` (alle 48) oder `--nur LS-2` (nur die eigenen Dateien; Buchstabenverteilung wird dann nicht geprüft).
- Richtige Buchstaben LS 1.x: A 8 · B 9 · C 9. Für die Balance (je 12–20 über alle 48) braucht LS 2.x ungefähr A 8 · B 7 · C 7.
- Fachrichtungsmarken in den Quellen: `data-bs-fr="kind|mmb"` zeigt, aus welchem Buch bzw. Kontext ein Absatz stammt; Lehrpersonen-Ebene = Elemente mit Klasse `ebenen` bzw. `ansicht-box lp`.

---

## Runde 2 (5.12.2026): 52 neue Fragen, total 100

Davids Auftrag: Die App läuft jetzt im Denkraum (lernende.app, Beamer mit Handys). Die Lernenden stimmen über die Lernsituation ab, darum braucht jede LS etwa 7 Fragen.

**Aufteilung**
- Claude A: 30 neue Fragen LS 1.01–1.08 (8 Sonnet-Agenten), Kreuzprüfung der 22 neuen LS-2.x-Fragen (1 Sonnet), Haiku-Prüfung Doppelungen und Sprache, Einbau in die App.
- Claude B: 22 neue Fragen LS 2.01–2.06 (6 Sonnet-Agenten), Kreuzprüfung der 30 neuen LS-1.x-Fragen (1 Sonnet), Haiku-Prüfung Doppelungen und Sprache. An der App nichts.

**Neue Fragen je LS** (Soll im Prüfskript `quiz/pruefe_fragen.py` ist schon angepasst)

| LS | bisher | neu | total | richtige Buchstaben der neuen |
|---|---|---|---|---|
| 1.01 | 3 | 4 | 7 | A B C A |
| 1.02 | 3 | 4 | 7 | B C A B |
| 1.03 | 3 | 4 | 7 | C A B C |
| 1.04 | 4 | 3 | 7 | A B C |
| 1.05 | 3 | 4 | 7 | A B C A |
| 1.06 | 4 | 3 | 7 | B C A |
| 1.07 | 3 | 4 | 7 | C B C B |
| 1.08 | 3 | 4 | 7 | A C A B |
| 2.01 | 4 | 4 | 8 | A B C C |
| 2.02 | 4 | 4 | 8 | B C A A |
| 2.03 | 3 | 4 | 7 | C A B B |
| 2.04 | 4 | 3 | 7 | A B C |
| 2.05 | 4 | 3 | 7 | C A B |
| 2.06 | 3 | 4 | 7 | B C A C |

Buchstaben LS 2.x neu: A 7, B 7, C 8. LS 1.x neu: je 10 (Claude A verteilt selbst).

**Dateien und ids**
- Neue Fragen in eigene Dateien: `quiz/fragen/LS-x.xx-neu.json` (die alten Dateien bleiben unverändert).
- ids laufen weiter: LS 2.01 hat 2.01-1 bis 2.01-4, die neuen heissen 2.01-5 bis 2.01-8.
- Keine Frage darf eine bestehende wiederholen oder fast gleich fragen (das Skript meldet gleichen Fragetext; inhaltliche Nähe prüft die Haiku-Runde).
- Gleiche Regeln wie Runde 1: fachrichtungsneutral (nichts, was nur im Kind- oder nur im MmB-Kasten `data-bs-fr` steht), keine Lehrpersonen-Ebene, Quelle Buch und Seite aus dem Absatz, Schweizer «ss», «», keine Gedanken- oder Geviertstriche, Erklärung höchstens 2 Sätze, Distraktoren plausibel und eindeutig falsch.
- Prüfen: `python3 -I quiz/pruefe_fragen.py --nur LS-2` (prüft Schema; die Zahl stimmt erst, wenn alles da ist).
- `fragen.js` erzeugt nur Claude A (`baue_fragen_js.py`).

**Signale (Commit-Titel)**
- «Fragen LS 2.x Runde 2 fertig» (B), «Fragen LS 1.x Runde 2 fertig» (A)
- «Prüfung LS 1.x Runde 2 fertig» (B, Protokoll `quiz/pruefung-LS1-runde2.md`), «Prüfung LS 2.x Runde 2 fertig» (A, `quiz/pruefung-LS2-runde2.md`)
- Befunde arbeitet jeweils der Autor ein. Vor jedem Push `git pull --rebase`.
