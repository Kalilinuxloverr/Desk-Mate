---
datum: 2026-12-22
typ: entscheidung
---
# Platinen final — passt jedes Teil wirklich?

**Kontext:** Leon: „mach wirklich mal alles fertig, alles PCB gut, ohne SMD oder komische Bauteile, Bauteile auf Reichelt oder Amazon, PCBs von JLCPCB, Preisaufstellung, 3D-Rendering“. Jedes Teil wurde gegen Herstellerzeichnung und Lagerstand geprüft. Der Stand vom [[2026-10-09-finalisierung]] war elektrisch und im DRC sauber, hätte sich so aber nicht aufbauen lassen.

## Fehler, die weder ERC noch DRC zeigen

| Teil | Problem | Lösung |
|---|---|---|
| J1 Schraubklemme | Drahtöffnungen zeigten zur Platinenmitte | um 180° gedreht, zur Rückwand |
| F1 RXEF300 | Rastermaß 10 statt 5 mm | RUEF300, passt in den Footprint |
| ENC1 STEC11B03 | Befestigungslaschen passen nicht zum Footprint | STEC12E08 mit Footprint EC12E |
| D1 SB540 | 1,2-mm-Draht in 1,3-mm-Bohrung | 1,6-mm-Bohrung |
| U8 MCP23017 | Taste an GPA7, der Pin kann nur Ausgang sein | Tasten und Drehgeber umgelegt; GPA7 = DISP_RST, GPB7 = Backlight |
| J9, J14–J18 | Kabelstecker saßen vorn, unter der Frontblende | auf die Rückseite |
| Antenne | Leiterbahnen und Vias darunter | Sperrzone gilt jetzt auch für Leiterbahnen |
| J2 | Pin-1-Markierung lag außerhalb der Platine | 1,6 mm nach innen |
| J12/J13 | Pinfolge RES DC CS, gängige Module haben DC CS RST | umbelegt, Kabel geht 1:1 |

## Motortreiber-Sockel

| Option | Für | Gegen |
|---|---|---|
| Pololu #2130 behalten | Maßzeichnung vom Hersteller | weder bei Reichelt noch bei Amazon, 9,90 € + Versand aus Polen je Stück |
| **HW-627 (2×6, 15,24 mm)** | Amazon, 6 Stück 7,04 €; passt vermutlich zu den Modulen im Bestand (Notiz „EEP prüfen“) | keine Herstellerzeichnung |
| TB6612FNG | gute Zeichnung (SparkFun) | vier zusätzliche Leitungen je Modul |

**Wahl: HW-627.** Die Belegung stimmt in vier unabhängigen KiCad-Footprints und auf den Produktfotos überein (ein fünfter ist spiegelverkehrt gezeichnet), der Reihenabstand liegt überall bei 15,0–15,3 mm. Restrisiko: ein Modul vor der Platinenbestellung messen. R9 (10 kΩ) in der EEP-Leitung schützt die 3,3-V-Schiene, falls ein Modul EEP auf die Motorspannung zieht; laut TI-Datenblatt genügen 2,5 V an nSLEEP, anliegen ≈ 3,2 V.

## Kleineres

- GND als eigene Netzklasse mit 0,5 mm, Freerouting 2.5 statt 2.3: alle drei Boards im ersten Lauf ohne offene Verbindung.
- 3-A-Pfad J1 → F1 → D1 → C1 fest mit 2,5 mm Breite.
- `JLCJLCJLCJLC` entfernt: JLCPCB druckt seit Mai 2026 keine Bestellnummern mehr und bittet, den Text wegzulassen.
- Buchsenleiste 1×40 ist ausverkauft → trennbare 1×36 von Fischer.
- DevKit von Reichelt hat Micro-USB → Einbaukabel DELOCK 35108 (4,95 €).

## Ergebnis

≈ 174 € für ein Gerät inkl. fünf Sätzen Platinen, ohne die schon bezahlten Fader (`hardware/bom.md`). 3D-Ansicht mit Preisen: `hardware/3d/Desk-Mate-Platinen.html` (eine Datei, Doppelklick genügt), gebaut mit `hardware/3d/build_html.py` aus `hardware/3d/ansicht/`.

**Verifikation:** ERC, DRC (0 Meldungen, auch keine Warnungen) und Netzlisten-Abgleich auf allen drei Boards; Gerber-Analyse ohne Befund; alle 89 Teile gegen die Einkaufsliste abgeglichen. **Nicht geprüft:** Aufbau in echt, Pinfolge des Bauch-Displays (Amazon-Fotos uneinheitlich, Aufdruck vergleichen), EMV und Simulation (Werkzeuge nicht installiert).
