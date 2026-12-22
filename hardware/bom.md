# Stückliste — final (Stand 2026-12-22, Preise inkl. MwSt.)

**Regel:** Alles, was gelötet wird, kommt von **Reichelt**, Module kommen von **Reichelt oder Amazon**, Platinen von **JLCPCB**. Kein SMD. Referenzen = KiCad. Preise und Verfügbarkeit am 2026-12-22 auf den Produktseiten geprüft; alle Teile in A waren „ab Lager, 1–2 Werktage“.

## Summe für ein Gerät

| Posten | € |
|---|---|
| Reichelt: Teile für die Platinen (A) | 42,62 |
| Reichelt: DevKit und USB (B) | 24,19 |
| Reichelt: Versand (Stand Oktober, im Warenkorb prüfen) | 6,95 |
| Amazon: Module (C) | 55,96 |
| JLCPCB: 3 Designs × 5 Stück inkl. Versand, Zoll, MwSt. (geschätzt) | ≈ 44,00 |
| **Gesamt** | **≈ 174 €** |

Schon bezahlt oder vorhanden und deshalb nicht enthalten: X32-Motorfader (39,32 €, bestellt 2026-08-23), Netzteil 5 V/3 A, WS2812-Streifen, BME680. Übernimmt JLCPCB die Platinen als Sponsor, bleiben ≈ 130 €.

## A · Reichelt — alles für die Platinen (42,62 €)

| Ref | Bauteil | Art.-Nr. | Stück | Preis € | Hinweis |
|---|---|---|---|---|---|
| U1, U3, U4 | Buchsenleiste 1×36, 2,54 mm, trennbar | [FIS BL1 36 Z](https://www.reichelt.de/de/de/shop/suche/FIS%20BL1%2036%20Z) | 2 | 5,10 | je Leiste: 1× 22 (DevKit) + 2× 6 (DRV8833) abbrechen |
| DSP1 | Buchsenleiste 1×14 (Bauch-Display) | [BKL 10120952](https://www.reichelt.de/de/de/shop/suche/BKL%2010120952) | 1 | 0,95 |  |
| J3–J6, U5, J12–J18 | Stiftleiste 1×40, 2,54 mm, trennbar | [ECON SL40G1E](https://www.reichelt.de/de/de/shop/suche/ECON%20SL40G1E) | 2 | 1,34 | 72 Pins gebraucht |
| J8 | Stiftleiste 2×2 (RST/BOOT) | [ECON SL4G2](https://www.reichelt.de/de/de/shop/suche/ECON%20SL4G2) | 1 | 0,13 |  |
| J1 | Schraubklemme 4-polig, RM 5,08 | [MKDS 1,5 4 5,08](https://www.reichelt.de/de/de/shop/suche/MKDS%201%2C5%204%205%2C08) | 1 | 1,65 | VBUS, GND, CC1, CC2 |
| J2, J9 | Wannenstecker 2×15 | [HAN 530 6324](https://www.reichelt.de/de/de/shop/suche/HAN%20530%206324) | 2 | 4,24 | J9 sitzt auf der Rückseite des Frontpanels |
| Kabel | Pfostenbuchse 30-polig | [HAN 530 6803](https://www.reichelt.de/de/de/shop/suche/HAN%20530%206803) | 2 | 3,70 | Kabel Mainboard ↔ Frontpanel |
| J7, J11 | Wannenstecker 2×5 | [BKL 10120554](https://www.reichelt.de/de/de/shop/suche/BKL%2010120554) | 2 | 0,80 | Augen-Kabel |
| Kabel | Pfostenbuchse 10-polig | [PFL 10](https://www.reichelt.de/de/de/shop/suche/PFL%2010) | 2 | 0,20 | Augen-Kabel |
| Kabel | Flachbandkabel 40-polig, 3 m | [AWG 28-40G 3M](https://www.reichelt.de/de/de/shop/suche/AWG%2028-40G%203M) | 1 | 6,90 | auf 30 und 10 Adern abreißen |
| U2 | Spannungsregler 3,3 V, TO-220 | [LD1117V33](https://www.reichelt.de/de/de/shop/suche/LD1117V33) | 1 | 0,34 |  |
| D1 | Schottky-Diode 40 V/5 A | [SB 540 DIO](https://www.reichelt.de/de/de/shop/suche/SB%20540%20DIO) | 1 | 0,30 |  |
| F1 | Rückstellende Sicherung 3 A | [LITT RUEF300](https://www.reichelt.de/de/de/shop/suche/LITT%20RUEF300) | 1 | 0,48 | Shop nennt den Auslösestrom 6 A |
| U8 | I/O-Chip MCP23017, DIP-28 | [MCP 23017-E/SP](https://www.reichelt.de/de/de/shop/suche/MCP%2023017-E%2FSP) | 1 | 2,15 |  |
| U8 | IC-Sockel DIP-28 schmal | [GS 28P-S](https://www.reichelt.de/de/de/shop/suche/GS%2028P-S) | 1 | 0,45 |  |
| Q1 | Transistor BC327-25 | [BC 327-25](https://www.reichelt.de/de/de/shop/suche/BC%20327-25) | 1 | 0,08 | Display-Beleuchtung |
| C1, C5 | Elko 1000 µF/16 V | [RAD 105 1.000/16](https://www.reichelt.de/de/de/shop/suche/RAD%20105%201.000%2F16) | 2 | 0,42 |  |
| C4 | Elko 470 µF/16 V | [NHG-A 470U 16](https://www.reichelt.de/de/de/shop/suche/NHG-A%20470U%2016) | 1 | 0,23 | Servos |
| C2, C3 | Elko 100 µF/16 V | [HD-A 100U 16](https://www.reichelt.de/de/de/shop/suche/HD-A%20100U%2016) | 2 | 0,80 | Motortreiber |
| C11 | Elko 10 µF/63 V | [JAM TKP100M1JD11](https://www.reichelt.de/de/de/shop/suche/JAM%20TKP100M1JD11) | 1 | 0,05 |  |
| C6, C7, C12, C15–C18, C20, C21 | Kerko 100 nF, RM 5 | [KERKO 100N](https://www.reichelt.de/de/de/shop/suche/KERKO%20100N) | 9 | 0,36 |  |
| C13, C14 | Kerko 10 nF, RM 5 | [KERKO 10N](https://www.reichelt.de/de/de/shop/suche/KERKO%2010N) | 2 | 0,16 | Drehgeber entprellen |
| R1, R2 | Widerstand 5,1 kΩ | [METALL 5,10K](https://www.reichelt.de/de/de/shop/suche/METALL%205%2C10K) | 2 | 0,14 | USB-C-Kennung |
| R3, R8–R10, R17 | Widerstand 10 kΩ | [METALL 10,0K](https://www.reichelt.de/de/de/shop/suche/METALL%2010%2C0K) | 5 | 0,35 |  |
| R4 | Widerstand 15 kΩ | [METALL 15,0K](https://www.reichelt.de/de/de/shop/suche/METALL%2015%2C0K) | 1 | 0,07 | Netzteil-Erkennung |
| R5 | Widerstand 330 Ω | [METALL 330](https://www.reichelt.de/de/de/shop/suche/METALL%20330) | 1 | 0,07 | LED-Daten |
| R6, R7 | Widerstand 4,7 kΩ | [METALL 4,70K](https://www.reichelt.de/de/de/shop/suche/METALL%204%2C70K) | 2 | 0,20 | I²C-Pull-ups |
| R11, R13–R16 | Widerstand 1 kΩ | [METALL 1,00K](https://www.reichelt.de/de/de/shop/suche/METALL%201%2C00K) | 5 | 0,40 |  |
| SW1–SW10 | Taster Cherry MX Black, PCB-Montage | [CHERRY MX2A-11NW](https://www.reichelt.de/de/de/shop/suche/CHERRY%20MX2A-11NW) | 10 | 4,50 |  |
| ENC1 | Drehgeber ALPS STEC12E08 mit Taster | [STEC12E08](https://www.reichelt.de/de/de/shop/suche/STEC12E08) | 1 | 2,35 | 24 Rastungen, Achse 6 mm |
| ENC1 | Drehknopf für 6-mm-Achse | [KNOPF 20-6 SW](https://www.reichelt.de/de/de/shop/suche/KNOPF%2020-6%20SW) | 1 | 2,99 |  |
| H9–H12 | Abstandsbolzen M3 × 11 | [ECON D3X11A5MT](https://www.reichelt.de/de/de/shop/suche/ECON%20D3X11A5MT) | 4 | 0,72 | Display; Schrauben und Muttern M3 aus dem Sortiment |

Lötjumper JP1 (VM: 1-2 = 5 V ab Werk, 2-3 = Boost) und die Testpunkte TP1–TP3 sind Kupfer, keine Bauteile.

## B · Reichelt — DevKit und USB (24,19 €)

| Ref | Bauteil | Art.-Nr. | Stück | Preis € | Hinweis |
|---|---|---|---|---|---|
| U1 | ESP32-S3-DevKitC-1 N16R8 (Espressif) | [ESP32S3DK-C1N16R](https://www.reichelt.de/de/de/shop/suche/ESP32S3DK-C1N16R) | 1 | 17,49 | 3–5 Werktage; zwei Micro-USB-Buchsen |
| Kabel | Micro-USB-Einbaubuchse → Stecker, 0,5 m | [DELOCK 35108](https://www.reichelt.de/de/de/shop/suche/DELOCK%2035108) | 1 | 4,95 | Daten-Port in der Rückwand → DevKit |
| J1 | USB-C-Buchse als Breakout (Strom) | [DEBO USB-C F](https://www.reichelt.de/de/de/shop/suche/DEBO%20USB-C%20F) | 1 | 1,75 | erst ab 5.1.2027 lieferbar; 4 Drähte an J1 |

Alternative zum USB-C-Breakout: Amazon [B0F2T3SSFW](https://www.amazon.de/dp/B0F2T3SSFW), 10 Stück, 8,05 €. Dort sitzen schon 5,1-kΩ-Widerstände: dann nur VBUS und GND an J1 anschließen, CC1/CC2 frei lassen.

## C · Amazon — Module (55,96 €)

| Ref | Bauteil | Art.-Nr. | Stück | Preis € | Hinweis |
|---|---|---|---|---|---|
| U3, U4 | DRV8833-Modul, schwarz, 2×6 Pins mit „EEP“ und „ULT“ | [B0DHRFRG6X](https://www.amazon.de/dp/B0DHRFRG6X) | 1 | 7,04 | 6er-Pack. Erst in der Bastelkiste nachsehen: DRV8833 sind im Bestand notiert |
| DSP1 | 2,8″ ILI9341 SPI mit Touch, rote Platine, 50 × 86 mm | [B0CZDP41DT](https://www.amazon.de/dp/B0CZDP41DT) | 1 | 13,10 | Aufdruck der 14 Pins vor dem Einstecken mit dem Frontpanel vergleichen |
| J12, J13 | 2× Rund-Display GC9A01 1,28″, 7 Pins | [B0HW1Z3HBL](https://www.amazon.de/dp/B0HW1Z3HBL) | 1 | 10,07 | Pinfolge VCC GND SCL SDA DC CS RST, passt 1:1 |
| J18 | MPR121 Touch-Modul (2er-Pack) | [B07Y7WYBW5](https://www.amazon.de/dp/B07Y7WYBW5) | 1 | 6,04 | per Kabel, ADDR auf GND (0x5A) |
| J3, J4 | 2× Servo der MG90S-Klasse (Miuzei) | [B0C1NCVS6J](https://www.amazon.de/dp/B0C1NCVS6J) | 1 | 8,05 | Stecker passt direkt |
| SW1–SW10 | Keycaps blanko, 20 Stück, transparent (XDA) | [B0F29C1CPC](https://www.amazon.de/dp/B0F29C1CPC) | 1 | 7,04 | oder selbst drucken |
| Kabel | Dupont-Kabel Buchse–Buchse 20 cm, 40 Stück | [B0GW8HBGG8](https://www.amazon.de/dp/B0GW8HBGG8) | 1 | 4,62 | Augen, Touch, BME680 |
| *U5* | *MT3608-Boost-Modul mit Trimmer (10er-Pack)* | [B0GWRGQHG7](https://www.amazon.de/dp/B0GWRGQHG7) | 1 | (8,05) | nur, falls die Fader an 5 V zu schwach sind; nicht in der Summe |

## D · JLCPCB — Platinen (≈ 44 €)

| Platine | Maß | 5 Stück, HASL bleifrei |
|---|---|---|
| Mainboard | 100 × 100 mm | 3,30 $ |
| Frontpanel | 120 × 136 mm | 13,40 $ |
| Augen-Adapter | 42 × 30 mm | 3,10 $ |
| **Summe** | | **19,80 $ ≈ 18,49 €** |

Dazu Versand „Global Standard Direct Line“ 14,63 $ ≈ 13,66 € (9–11 Werktage), 3 € Zoll pauschal, 2 € Bearbeitung und 19 % MwSt. → **≈ 44 €**. Quelle: Angebotsrechner am 2026-12-22 ohne Gerber-Upload; das Paketgewicht ist geschätzt. Bestellparameter: `docs/anleitung/01-platinen.md`.

## E · Bestand

| Bauteil | Verwendung |
|---|---|
| Behringer X32 Motorfader-Set (5× 100 mm) | J14–J17, Drähte an die 8-Pin-Leisten |
| DRV8833-Module (Bastelkiste) | U3/U4, wenn es die Bauform 2×6 mit „EEP“/„ULT“ und 15,24 mm Reihenabstand ist |
| BME680-Breakout | per 4-poligem Kabel an J6 (3V3 GND SCL SDA), hinter den Lüftungsschlitzen |
| ARGB/WS2812-Streifen (Drohne) | Mund/Ampel hinter dem Visier, an J5 (5V GND DIN) |
| Netzteil 5 V/3 A USB-C, USB-Kabel | Strom über J1 |
| CYD ESP32-2432S028R | nicht verbaut, Testgerät für LovyanGFX |
