---
datum: 2026-12-22
typ: hardware
status: Entwurf, noch nicht mit Leon abgestimmt
---
# Gehäuse-Entwurf (nur Ansicht, keine Druckdatei)

Ansehen: `hardware/3d/Desk-Mate-Platinen.html`, Reiter „Im Gehäuse“. Quelle: `hardware/3d/gehaeuse.py` (Blender). Stil nach `docs/design/2026-08-23-referenz-roboter.png` und Spec §2.6.

| | Maß |
|---|---|
| Körper | 208 mm breit, 155 mm tief, 168 mm hoch, Wand 3 mm |
| Mit Armen und Kopf | 256 mm breit, 298 mm hoch |
| Frontpanel | 20° nach hinten geneigt |
| Mainboard | flach am Boden, USB-Seite zur Rückwand |

## Was die echten Platinen vorgeben
- **Display sitzt höher als die Tasten:** Das Modul steht auf 11-mm-Bolzen. Eine ebene Blende geht nicht, der Displayrahmen steht 5,5 mm vor.
- **Blende mindestens 11 mm über der Platine:** Der MCP23017 im Sockel ist rund 8 mm hoch, dazu kommen 2,5 mm Blende.
- **Beinchen des LD1117V33 nach dem Löten kürzen,** sonst stoßen sie bei 5-mm-Abstandshaltern an den Boden.
- **Augen-Adapter über den Nick-Servo setzen,** direkt dahinter ist kein Platz.

## Angenommen, noch zu messen
- X32-Fader: Körper 13 × 132 mm mit Motor am unteren Ende. Am bestellten Fader messen (Lieferung war für den 25.08. angekündigt).
- Lage der USB-Buchsen in der Rückwand, Servo-Halter und Kabelwege sind nur angedeutet.
- Gezeigt sind 2 Fader. Für 4 müsste der Körper breiter werden.
