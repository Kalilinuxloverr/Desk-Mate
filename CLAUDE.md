# Desk-Mate — Arbeitsanweisungen für Claude

Desk-Mate ist ein Wall-E-artiger Schreibtisch-Begleiter: Ampel für Claude Code und Downloads, Motorfader-Deck, Augen-Displays, Mac-Agent, iOS-App, MQTT-Anbindung ans Haus. Drei Through-Hole-Platinen um einen gesteckten ESP32-S3-DevKitC-1.

- **Spec (einzige Wahrheit):** `docs/superpowers/specs/2026-08-22-desk-mate-design.md`
- **Aktueller Plan:** `docs/superpowers/plans/2026-08-22-phase-0-2-infra-bauteile-kicad.md`
- **Relikt:** `docs/relic/2026-08-22-original-prompt.md` — nie ändern
- **Vault:** `vault/Index.md`

## Architektur (Kurzform)

- **Gerät:** ESP32-S3 (Hirn) · Mainboard (Base: 5 V über USB-C-Breakout an Schraubklemme, DevKit-USB per Einbaukabel, Versorgung, DRV8833-Sockel, I²C-Leiste für BME680) · Frontpanel (2(4)× X32-Motorfader per Draht, 10× MX, ALPS-Drehgeber EC12E, MCP23017, MPR121 per Kabel, 2,8" ILI9341) · Augen-Adapter (2× GC9A01). IDC 2×15 dazwischen. Pin-Map: Spec §2.3.
- **Verbindungen:** USB (Composite-HID + CDC-JSON zum Agent), BLE-HID + BLE-Config, WiFi (MQTT HiveMQ `deskmate/#`, NTP, OTA).
- **Agent:** Swift-Menüleisten-App (macOS), lokaler HTTP-Endpunkt `127.0.0.1:4821` für Claude-Hooks und Skripte, Watcher für `~/Downloads` und Steam-ACF, Screenshot → MQTT. iOS-App im selben Xcode-Projekt (`DeskMateCore` geteilt). Windows-Tray in Python (Phase 2).
- **Claude-Integration:** Hooks in `~/.claude/settings.json`: `UserPromptSubmit`→gelb, `PermissionRequest`→rot + Taste→`allow`/`deny`/`escalate`, `Notification`→rot blinkend, `Stop`→grün. Fakten: `vault/Apps/Claude-Hooks.md`.

## Build & Test — immer vor „fertig“ ausführen

```bash
sh tools/test-check-secrets.sh     # Secret-Check
sh tools/test-session-hooks.sh     # Zeiterfassung
sh tools/test-pins.sh              # Pin-Map-Regeln (pins.h)
sh tools/test-kicad.sh             # ERC + DRC + Netzlisten-Abgleich der drei KiCad-Projekte
```

Kommt mit den Phasen dazu: `arduino-cli compile` (Phase 3), `xcodebuild` (Phase 4). Neue Befehle hier eintragen, sobald sie existieren.

## Bekannte Fallen (teuer erkauft — nicht wieder reintappen!)

Startbestand aus ESP32-Kühler und VVVF; Desk-Mate-eigene Fallen werden hier nummeriert angehängt.

1. **ADC2 ist tot, sobald WiFi läuft.** Fader-Schleifer nur auf ADC1 (S3: GPIO 1–10).
2. **`WiFi.setSleep(false)`** sofort nach `WiFi.begin()`, sonst Paketverluste bei BLE-Koexistenz.
3. **NimBLE statt Bluedroid** — Bluedroid + WiFi + TLS sprengt den RAM.
4. **`.ino`-Prototyp-Fallen:** keine eigenen Structs oder Default-Argumente in Funktionssignaturen im `.ino`; die Wörter `extern "C"` brechen ctags. Alle Logik in `.cpp/.h`.
5. **Protokoll geändert = Versionsnummer hoch** und beide Seiten (Firmware + Agent + App) im selben Commit; Parser-Test mitziehen.
6. **Secrets im Initial-Commit** (Kühler `8958b76`): `secrets.h`/`.env` sind gitignored, `tools/check-secrets.sh` blockt. Trotzdem vor dem ersten Push nochmal `git log -p | grep -i passw`.
7. **UART zwischen zwei ESPs** (VVVF): Baud-Mismatch + Pufferüberlauf = „verbinden sich nie“. Desk-Mate hat deshalb nur einen ESP; der C3-Footprint ist seit 2026-10-04 gestrichen.
8. **Strapping-Pins S3:** 0, 3, 45, 46 nie als Funktion. 45 ist seit 2026-10-04 komplett unbelegt (Backlight on/off über MCP23017 + BC327); `tools/test-pins.sh` blockt ihn.
9. **Onboard-RGB-LED des DevKitC-1** liegt je nach Revision auf GPIO 38 (v1.1) oder 48 (v1.0). WS2812-Daten auf 38 ist gewollt (spiegelt Pixel 0); 48 ist PSU_SENSE-Eingang — bei v1.0 leuchtet die LED dann mit, unkritisch.
10. **Motoren/Servos am Rechner-USB** = Brownout und „Gerät nicht erkannt“. Deshalb zwei USB-C-Buchsen; ohne Netzteil (`PSU_SENSE` low) nur gedrosselt fahren.
11. **ILI9341-Backlight** zieht bis 150 mA — nie direkt aus einem MCP23017-Pin, immer Transistor.
12. **Kapazitives Touch über Flachband** ist unzuverlässig — deshalb MPR121 auf dem Frontpanel, nicht die S3-Touch-Pins.
13. **GPIO45 darf keinen externen Pull-up sehen** (VDD_SPI-Strapping → 1,8 V → Flash tot). Hat 2026-08-27 einen zweistufigen Backlight-Schalter erzwungen; seit 2026-10-04 hängt nichts mehr an GPIO45 und der Schalter ist einstufig. Die Regel gilt weiter für jede künftige Belegung.
14. **DevKitC-1: Pin 1 beider Header liegt am Antennen-Ende**, nicht am USB-Ende (Espressif zeichnet mit Antenne oben). Footprint `ESP32-S3-DevKitC-1_Socket` ist so gebaut; beim Nachmessen nicht erschrecken.
15. **Modul-Lochraster vor dem Footprint prüfen** — MT3608-Module (6,45–6,8 mm Paarabstand) und viele Breakouts sind nicht 2,54-kompatibel. Regel: nur Module mit belegter Maßzeichnung bekommen einen Sockel, der Rest bekommt eine Stiftleiste + Drähte.
16. **Freerouting headless nur mit `-Djava.awt.headless=true`** — sonst hängt der Java-Prozess nach „Optimization was completed“ ewig in einem unsichtbaren Dialog (0 % CPU, keine .ses). `build_pcb.py` setzt das Flag.
17. **`pcbnew` (KiCad-Python) `board.Save()` schreibt die `.kicad_pro` mit Default-Netzklassen zurück** (0,2/0,2) — Projektregeln danach restaurieren (macht `build_pcb.py`) und eine Platine nur unter ihrem Projektnamen laden, sonst fehlen die Netzklassen beim DSN-Export. Außerdem: Anführungszeichen in Bauteilwerten (`2.8"`) zerstören die DSN-Datei.
18. **`kicad-cli sch erc` schreibt die `.kicad_pro` zurück und setzt `netclass_assignments` auf `null`** — alle Netze fallen still in die Default-Klasse, und der SessionEnd-Hook (`git add -A`) committet das. Deshalb prüft `tools/test-kicad.sh` auf Kopien in `$TMPDIR`. Nie `kicad-cli` direkt auf `hardware/kicad/<board>/` loslassen; zeigt `git status` eine geänderte `.kicad_pro`, erst `git diff` lesen.
19. **MCP23017: GPA7 und GPB7 können nur Ausgang sein** (Microchip DS20001952). Dort hing bis 2026-12-22 eine Taste, ERC und DRC sehen das nicht. Eingänge nur auf GPA0–6 und GPB0–6.
20. **Reichelt-Teil und KiCad-Footprint immer gegen die Herstellerzeichnung halten** — „RM 5“ oder „EC11“ im Shop reicht nicht. RXEF300 (RM 10 statt 5), STEC11B03 (Laschen) und SB540 (1,2-mm-Draht) hätten nicht in die Platine gepasst. Auch die Lage prüfen: Drahtöffnungen der Klemme zur Wand, Kabelstecker nicht zwischen Platine und Frontblende.
21. **DRV8833 ist nicht gleich DRV8833:** Pololu #2130 (2×8, 10,16 mm) und das Amazon-Modul HW-627 (2×6, 15,24 mm) sind nicht austauschbar. Sockel passt nur für HW-627; EEP nie direkt an 3V3, manche Module ziehen es auf VM (deshalb R9).
22. **Zwei `build_pcb.py`/`kicad-cli`-Läufe auf demselben Board gleichzeitig überschreiben sich**; auch `kicad-cli pcb export glb` parallel im selben Ordner kollidiert (`$tempfile$.bin.tmp`). Verschiedene Boards parallel sind in Ordnung.
23. **Breite GND-Klasse blockiert den Autorouter:** Mit GND in der 1-mm-Klasse blieben Leitungen offen, mit eigener Klasse „Masse“ (0,5 mm) findet Freerouting 2.5 alles im ersten Lauf. Den Strom trägt die Massefläche.

## Konventionen

- Deutsch für Menschen (Doku, Commits, Kommentare, UI), Englisch für Bezeichner, Netznamen, JSON-Keys, MQTT-Topics.
- Commits: Satzform, ergebnisorientiert, kein Präfix, Umlaute dürfen ASCII-gefaltet sein (`Ueberlauf`).
- Dateien: Specs/Pläne `YYYY-MM-DD-<thema>.md`; CAD-Teile deutsch (`Kopf_Schale_vorne.stl`), je Teil STEP + STL; Sketch-Ordner snake_case.
- KiCad: Erstversion aus `hardware/kicad/gen/` generiert (Bauteil→Pin→Netz→Position in `boards.py`). Sobald in der GUI editiert wurde, sind `.kicad_sch`/`.kicad_pcb` die Wahrheit — Generator nicht mehr blind laufen lassen (`build_pcb.py` braucht `--force`). Sockel-Maße mit Quellen: `vault/Hardware/Module-Masse.md`.
- Pin-Map: `firmware/arduino/deskmate/pins.h` ist die Wahrheit (verifiziert, Test `tools/test-pins.sh`); Spec §2.3 und `vault/Hardware/Pin-Map.md` werden bei Änderungen nachgezogen.
- Through-Hole oder gesteckte Breakouts. Kein SMD auf unseren Platinen. Alles, was gelötet wird, gibt es bei Reichelt (Art.-Nr. in `hardware/bom.md`); Module dürfen von Amazon kommen.
- `// ponytail:`-Kommentare markieren bewusste Vereinfachungen und nennen den Ausbaupfad.
- Jede nicht-triviale Logik hinterlässt genau einen lauffähigen Check (`tools/test-*.sh`, `assert`-Test), kein Test-Framework.

## Session-Pflichten (gelten in jeder Session, ohne Aufforderung)

1. **Tagesblatt** `vault/Log/YYYY-MM-DD.md`: Start/Ende schreiben die Hooks (`tools/session-start.sh`, `tools/session-end.sh`). Claude ergänzt unter „Was ist passiert“ stichpunktartig, was gemacht, entschieden und gelernt wurde. Erster Punkt = Commit-Betreff des Auto-Push.
2. **Entscheidungen** mit Optionen, Wahl und Begründung nach `vault/Entscheidungen/YYYY-MM-DD-<thema>.md`; Spec anpassen, wenn sich etwas ändert.
3. **Bestellungen** (Teile, JLCPCB) nach `vault/Bestellungen/YYYY-MM-DD-<lieferant>.md` mit Positionen, Kosten, Lieferzeit, Fotos (≤ 1 MB). JLCPCB ist Sponsor: Leon daran erinnern, den Kontakt zu informieren.
4. **Neue Falle gefunden?** Oben nummeriert eintragen, im selben Commit wie der Fix.
5. **Push** passiert beim SessionEnd-Hook automatisch; wenn `vault/Log/push-fehler.log` wächst, zuerst das lösen.
6. **Relikt nie anfassen.** Memory-Dateien ersetzen den Vault nicht — was fürs Projekt zählt, steht im Repo.
7. Vor „fertig“: Tests aus „Build & Test“ laufen lassen und Ergebnis nennen.
