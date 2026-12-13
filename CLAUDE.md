# Zuschussrechner – Projektwissen für Claude

Web-App (eine HTML-Seite, ohne Server) für Familien in Deutschland: zeigt, welche Leistungen
wahrscheinlich zustehen, wo und wie man sie beantragt, und füllt amtliche Antragsformulare aus.
Der Projektinhaber spricht Deutsch. Antworten, Texte in der App und Kommentare auf Deutsch.
Regionen bisher: **Sachsen** (Landkreis Zwickau mit Werdau und Stadt Zwickau) und **Bayern** (Stadt Augsburg, Landkreis Landsberg am Lech;
alle übrigen bayerischen Landkreise und kreisfreien Städte sind wählbar, mit allgemeinen Angaben).

## Grundsätze (nicht verhandelbar)

- **Datenschutz:** Alle persönlichen Daten bleiben verschlüsselt auf dem Gerät. Kein Server, kein Konto,
  kein Upload, keine Analyse- oder Tracking-Dienste. Die App lädt nur herunter (Internet → Gerät), nie umgekehrt.
- Keine fremden Hosts zur Laufzeit: Bibliotheken, Schriften, Texterkennung liegen im Repository.
- **Formulare werden nicht mitgeliefert.** Die Nutzer laden sie über den offiziellen Link selbst herunter
  und wählen die Datei einmal in der App aus. Die App prüft die Fassung (`SIG`) und speichert sie
  verschlüsselt (IndexedDB-Schlüssel `form:<id>`, Metadaten in `S.fm`).
- Zahlen und Regeln vor Änderungen per Websuche prüfen (Stand nennen). Nichts aus dem Gedächtnis behaupten.
- Farben im Ergebnis: Ja = blau, Prüfen = gelb, „eher nicht“ = orange, klares Nein = rot (`hard: true`).

## Dateien

| Pfad | Inhalt |
|---|---|
| `index.html` | die komplette App (HTML, CSS, JS in einer Datei, Skript in `{ }`-Block) |
| `sw.js` | Service Worker für den Offline-Start. **Nicht von Hand ändern** – `python3 tools/make_sw.py` |
| `manifest.webmanifest`, `icons/` | Home-Bildschirm (Name, Symbol rot #e3120b mit Haus und €) |
| `lib/` | pdf-lib 1.17.1 (Formulare füllen), jsPDF 2.5.1 (Antragsmappe), pdf.js 3.11.174 (Seiten als Bild) |
| `ocr/` | tesseract.js 5.1.1 + deutsche Sprachdaten (`deu.js`). **`worker.min.js` ist gepatcht:** beim Zusammenfügen der Sprachen `t.data` → `t.code`, sonst hängt der Worker |
| `fonts/` | Inter 400/500/600, Source Serif 4 600 (woff2) |
| `tools/build_single.py` | baut `dist/Zuschussrechner.html`: alles in einer Datei (Android/PC, offline, ~4,7 MB) |
| `tools/make_sw.py` | erzeugt `sw.js` neu (Version = Inhalts-Hash) |
| `tools/sw.template.js` | Vorlage für `sw.js`: lädt mit `cache:'reload'`, **kein automatisches skipWaiting** – neue Version wartet, bis die Seite `SKIP_WAITING` schickt. Navigation liefert immer `index.html` der eigenen Version |

Nach jeder Änderung: `node --check` auf das Skript, `python3 tools/make_sw.py`, testen (Playwright), committen.
**Bei jeder für Nutzer sichtbaren Änderung:** `APP_VER` in `index.html` erhöhen (1.7 → 1.8 …) und oben in `CHANGES` einen kurzen Eintrag
in einfacher Sprache ergänzen. Nach dem Entsperren zeigt `showNews()` alle Einträge, die neuer sind als `S.seenVer` (verschlüsselt
im Tresor gespeichert); „Alles klar“ setzt `S.seenVer = APP_VER`. Neue Tresore starten mit der aktuellen Version. Unter „Info & Sicherung“:
Versionsnummer und Knopf „Was ist neu?“ (alle Einträge).
**Aktualisieren:** `swWatch()` erkennt eine wartende neue Version (`reg.waiting` bzw. `updatefound` → `installed`) und zeigt `#updDlg`
„Neue Version verfügbar – Aktualisieren?“ (auch auf dem Sperrbildschirm). Prüfung bei jedem Start, wenn die App aus dem Hintergrund kommt
(`visibilitychange`) und alle 30 Minuten (`swCheck`). „Aktualisieren“ speichert, schickt `SKIP_WAITING`, `controllerchange` lädt neu.

## Veröffentlichungswege

**Seit 12.12.2026 nur noch GitHub pflegen** (Wunsch des Projektinhabers). Artefakt und Offline-Datei werden nicht mehr aktualisiert.

1. **GitHub Pages** (dieses Repo, öffentlich): `https://crazzy-creator.github.io/Zuschussrechner/` – mit Offline-Start.
2. **claude.ai-Artefakt** `HXRkJHrRPFg7UcTxNDMKQT` (Titel „Zuschussrechner“): läuft in einem Sandbox-Frame,
   dort sind Service Worker und `<a download>` gesperrt; Speichern über `claude.use('downloads')`.
3. **Offline-Datei** aus `tools/build_single.py`. Auf dem iPhone ungeeignet (Dateien-App zeigt nur Vorschau).
Der Text im Datenschutz-Fenster (`#privHost`) passt sich dem Ort an.

## Technik

- **Verschlüsselung:** WebCrypto PBKDF2 (310 000 Runden, SHA-256) → AES-256-GCM. IndexedDB `zuschussrechner`,
  Store `kv` (`meta`, `data`, `doc:<id>`, `th:<id>`, `form:<id>`), Ersatz im Arbeitsspeicher, wenn IndexedDB fehlt.
  Verschlüsselte Sicherung als Datei (Export/Import) **ohne `form:`-Einträge** (leere Formulare holt die App neu;
  `syncForms()` entfernt nach dem Entsperren Vermerke in `S.fm` ohne Datei). Sperre nach 10 Minuten.
- **Eingereichte Anträge:** im Ausfüll-Dialog „Als eingereicht speichern“ → pdf.js (`lib/pdf.min.js` 3.11.174) rendert jede
  Seite (1600 px, JPEG) → Dokument Typ `antrag` mit `pages`; Seite 1 = `doc:<id>`, weitere = `doc:<id>.<n>`.
  Setzt den Status der Leistung auf „beantragt“. Scans werden mit 1600 px / Qualität 0,8 gespeichert.
- **Zustand `S`:** `h` (Haushalt, Region, Wohnung, Eigentum …), `persons[]` (Rolle eltern|kind|andere, Geburtsdatum,
  Familienstand, Einkommen, Kinder-Angaben wie Betreuung/Schule), `exp[]` (Ausgaben), `inc[]` (sonstige Einnahmen),
  `loans[]`, `docs[]` (gescannte Dokumente), `ben` (bereits bezogene Leistungen: wg, kiz, kg, uvg, gsg, sgb12, asyl),
  `fm` (gespeicherte Formulare), `wgSnap` (Stand beim letzten Wohngeldantrag für die Veränderungsmitteilung).
  Ankreuz-Bereiche sichern Eingaben beim Abwählen (`_bak`) und stellen sie beim erneuten Ankreuzen wieder her.
- **Scanner:** zwei Wege – „Foto aufnehmen“ (`#d_file`, `capture`) und „Aus Galerie oder Dateien“ (`#d_gal`, ohne `capture`).
  Danach automatisch zuschneiden (`findSheet`: größte helle Fläche → konvexe Hülle → größtes Viereck; `cropDialog` zum
  Anpassen der Ecken; `warpSheet` entzerrt perspektivisch, fast-A4 wird exakt A4; zweite Otsu-Schwelle für beschattetes
  Papier; reicht das Papier an zwei gegenüberliegende Ränder, wird nicht zugeschnitten). Scan-Modus gleicht Schatten aus
  (Teilen durch die örtliche Papierhelligkeit). Dann Texterkennung → Schlüsselwörter
  (`KW`) → Vorschlag (Art, Person, Betrag, Rhythmus) mit Bestätigung „Ja, stimmt“ / „Nein, anpassen“.
  Dokumentarten (`DOCT`) im Dialog alphabetisch (`DOCT_SORTED`, „Sonstiges“ am Ende) mit Suchfeld `#o_typeQ` (`renderTypeOpts`,
  sucht in Bezeichnung und `KW`). Bildungspaket-Arten: essen, elternbrief (Ausflug/Klassenfahrt), verein (Teilhabe), fahrkarte,
  schulbedarf, lernfoerderung; `TYPE_CAT` ordnet sie der Ausgabenart zu (befoerderung, schulbedarf, nachhilfe …).
  BuT-Anträge kreuzen nach den Ausgaben an: Mittagessen, Beförderung, Teilhabe (nur unter 18), Ausflug; Schulbedarf automatisch bei
  Schulkindern. `butDocs()` passt die Unterlagenliste an die eingetragenen Ausgaben an.
- **Wohnkosten (geprüft 13.12.2026, § 9 WoGG, § 2 und § 6 WoGV):** `kalt`, `nk` (kalte Nebenkosten an den Vermieter), `heiz` (Heizung inkl.
  Warmwasser), `ww` (davon Warmwasser, falls ausgewiesen), `wwArt` (heizung|strom), `garage`. Wohngeld (`Wwg`) = Kaltmiete + kalte NK +
  Wasser/Abwasser/Müll an Dritte (`UTIL_NK`); Heizung, Warmwasser, Garage zählen nicht. Grundsicherung/KiZ (`W`) = Kalt + NK + Heizung + `Wdir`.
  MZ-Antrag: Gesamtmiete an Vermieter inkl. Heizung und Garage; Frage 24 Heizung/Warmwasser („in Heizkosten“)/Garage; Frage 25 = Wasser+Müll an Dritte.
  **Herkunft:** `S.h.src[feld]` = {t:'Nebenkostenabrechnung 2025', y, at, doc} bzw. selbst eingetragen (`setSrc`, `renderSrc`, `small.src` unter
  den Feldern, auch `u_<versorger>`). Scans vom Typ `nk`/`miete` (`APPLY` = 'wk') → `analyzeWK()` (neue Vorauszahlung, sonst Jahreskosten ÷ 12;
  Mietvertrag: Kalt, Betriebskosten, Heizung, Stellplatz), `docYear()` → Jahr. Älteres Dokument überschreibt keinen neueren Stand (`olderKeys`).
- **Versorger (`S.h.util`, €/Monat):** Wasser, Müll, Gas, Fernwärme/Öl, Strom, Internet/Telefon, Rundfunk.
  Wasser, Müll und Heizung zählen bei Grundsicherungsgeld/KiZ zu den Wohnkosten (`Wdir`); beim Wohngeld nur Wasser und Müll;
  Strom/Telefon/Rundfunk erhöhen keine Leistung. Scanner-Typen strom, gas, wasser (inkl. Fäkalien-/Abwasserentsorgung),
  waerme, muell, telekom, rundfunk, stadtwerke. Einzelrechnungen ohne Abschlag/Rhythmus werden nur abgelegt.
  Betragssuche: Summenwörter in `PRI_ALL` (zuerst „noch zu zahlen“), Steuerzeilen (`PRI_NEG`) abgewertet, Betrag auch in der Folgezeile.
- **Regeln:** `compute()` mit Tabelle `PARAM[2026]` (Kindergeld 259, KiZ max. 297, UVG 227/299/394,
  Regelbedarfe, BuT Schulbedarf 195, Teilhabe 15, Elterngeld, Wohngeld-Vermögensgrenze 60 000 + 30 000 je weitere Person …).
  Bürgergeld heißt seit 1.7.2026 **Grundsicherungsgeld**. Vermögen zählt bei KiZ/Grundsicherung (orange) und Wohngeld (rot).
  Lastenzuschuss-Belastung = Kapitaldienst + 36 €/m²/Jahr Pauschale + Grundsteuer + Verwaltung + Erbbauzins − Zuschüsse.
- **Region:** `KREISE` (4. Feld = Bundesland; Bayern: alle 71 Landkreise + 25 kreisfreie Städte, Schlüssel `a` = Stadt Augsburg,
  `lla` = Landkreis Landsberg am Lech, sonst `bys_…`/`byl_…`). Platzhalter `sn` bzw. `by` („Bitte wählen“) sind der Standard –
  nie still einen echten Kreis vorbelegen (Fehler „automatisch Augsburg“ aus dem Test von Madeline, 13.12.2026). `kreisOffen()`, `kreisWo()`.
  `STELLEN` (zwickau, werdau, augsburg, landsberg; Feld `k` = Kreis). `autoStelle(detect)` erkennt nach PLZ/Ort
  (08412 → Werdau, 0805x/0806x → Zwickau, 86150–86199 → Augsburg, 86899/86916 und Gemeindenamen `LLA_ORTE` → Landsberg);
  bei manueller Auswahl von Land/Kreis wird `autoStelle(false)` aufgerufen, damit die Wahl nicht überschrieben wird.
  `isBY()`, `isAUG()`, `portal()` (Amt24 bzw. BayernPortal). Hinweis „Dein Ort … Ort ändern“ (`renderOrt`, `[data-ort]`) auf Wegweiser und Ergebnis.
  Werdau hat eine eigene Wohngeldstelle: Stadtverwaltung Werdau, Markt 10-18, 08412 Werdau.
  Landsberg (geprüft 13.12.2026): Wohngeld und Bildung und Teilhabe beim Landratsamt Landsberg am Lech, Von-Kühlmann-Straße 15,
  86899 Landsberg am Lech (Postfach 101453, 86884), Tel. 08191 129-0; BuT bei der Sozialhilfeverwaltung. Kein eigenes BuT-Formular in der App (nur Link BayernPortal).
- **Suche:** Knopf „Suchen“ in der Kopfzeile (`#searchDlg`). `searchIndex()` baut bei jedem Öffnen: Leistungen aus `CAT` (+`SYN`),
  Themen, Formulare der Region, App-Bereiche (`AREAS`), eigene Dokumente und Personen. Treffer zeigen, wo etwas steht, und springen
  dorthin (`goBen`, `goSec` mit Hervorhebung `.flash`). Suchtext wird mit `fold()` vereinfacht (Umlaute, ae/oe/ue).
- **Bayern-Besonderheiten:** kein Landeserziehungsgeld; Bayerisches Familiengeld nur für Kinder, die vor dem
  1.1.2025 geboren sind (250 €, ab 3. Kind 300 €, 13.–36. Monat); Krippengeld läuft Ende 2026 aus;
  100-€-Kindergartenzuschuss entfällt ab Januar 2027; Schulweg bis 10. Klasse kostenfrei; Augsburg Mietenstufe V.

## Formulare (`FORMS`, Links zuletzt geprüft am 12.12.2026)

| id | Formular | Quelle | Ausfüllen |
|---|---|---|---|
| `mz`, `lz` | Wohngeld Miet-/Lastenzuschuss (Sachsen) | Formularserver `fs.egov.sachsen.de` (`Wohngeld_MZ`/`_LZ`, Bereich `SMR`) | `fillMZ`, `fillLZ` (AcroForm) |
| `heim`, `verdienst`, `veraend` | Heimbewohner, Verdienstbescheinigung, Veränderungsmitteilung (Sachsen) | Formularserver, Bereich `14167000_Wohngeld` | ja |
| `but`, `butAusflug`, `butFahrt`, `butLern` | Bildung und Teilhabe, Landkreis Zwickau | `landkreis-zwickau.de/uploads/formulare/…_1271.pdf` | ja, je Kind |
| `mzA`, `lzA` | Wohngeld Bayern-Fassung | `formular-service.augsburg.de/…/500/…_beantragung.pdf` | dieselben Funktionen, über `altBox()` |
| `verdienstA` | Verdienstbescheinigung Bayern | `bauministerium.bayern.de/…/iic5_verdienstbescheinigung_wohngeld.pdf` | Text aufs Blatt (`stamper`) |
| `butA` | BuT-Antrag mit Anlagen Augsburg (Fassungen 15.02.2024 und 01.07.2026) | `augsburg.de/…/Antragsformular_BUT_-_Stand_01.07.2026.pdf` | Text aufs Blatt, Fassung 2026: Kästchen Sozialhilfe x=234, „nein“ x=220 |
| `lernA`, `hinweis` | nur Link | | – |

Fallen in den Formularen (geprüft, nicht „korrigieren“):
- LZ Sachsen: Feld `ErwerbStatus` enthält das Verhältnis, `VerhältnisAngP` den Erwerbsstatus (bei MZ umgekehrt).
  Eigentum-Kästchen vertauscht benannt (landwirtschaftlich → `IchBinErbbauberechtigter`, Erbbau → `IchBinLandwirtschaft`,
  Dauerwohnrecht → `Nießbrauchrecht`). Bei „Sonstige Einnahmen“ sind Höhe/Art und Datum/Art/Grund/Brutto vertauscht.
- Bayern-Fassung: Ankreuzkästchen statt Optionsfelder, teils falsch benannt (z. B. `IIchBinVerwandtVerJa`,
  Garage/Stellplatz „vermietet“ über Kreuz, MZ „Weiterleistungsantrag“ = Erhöhungsantrag) – Zuordnung in `altBox()` nach Lage auf der Seite.
- BuT Ausflug: das erste Kästchen ist die Einwilligung – nie automatisch ankreuzen.
- MZ Sachsen: Unterschriftsdatum `MZ1.3-DA_HinweisDatumUnterschrift`.
Neue Formularfassung: Felder vergleichen (pypdf/pdf-lib), `SIG` und Zuordnung anpassen, ausgefülltes PDF ansehen.

## Offene Ideen

- Weitere Landkreise/Bundesländer; Lernförderung Augsburg ausfüllen.
- Regelmäßige Prüfung der Formular-Links (z. B. wöchentlich), Datum `LINKS_CHECKED` pflegen.
