"""Schritt 2: Layout aus netlist.json bauen, mit Freerouting routen, Zonen füllen.

    KIPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
    $KIPY build_pcb.py mainboard [--force] [--no-route]

Überschreibt <board>.kicad_pcb nur mit --force (GUI-Änderungen von Leon sind sonst die Wahrheit).
"""
import json
import math
import os
import shutil
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KI_FP = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
JAR = os.path.expanduser(os.environ.get('FREEROUTING_JAR', '~/Applications/freerouting-2.5.0.jar'))

SKELETON = '''(kicad_pcb (version 20260206) (generator "pcbnew") (generator_version "10.0")
\t(general (thickness 1.6) (legacy_teardrops no))
\t(paper "A4")
\t(layers (0 "F.Cu" signal) (2 "B.Cu" signal) (9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive") (13 "F.Paste" user) (15 "B.Paste" user) (5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen") (1 "F.Mask" user) (3 "B.Mask" user) (17 "Dwgs.User" user "User.Drawings") (19 "Cmts.User" user "User.Comments") (21 "Eco1.User" user "User.Eco1") (23 "Eco2.User" user "User.Eco2") (25 "Edge.Cuts" user) (27 "Margin" user) (31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard") (35 "F.Fab" user) (33 "B.Fab" user))
\t(embedded_fonts no)
)
'''


def mm(v):
    return pcbnew.FromMM(v)


def V(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def load_fp(fpid):
    lib, name = fpid.split(':')
    path = f'{ROOT}/lib/deskmate.pretty' if lib == 'deskmate' else f'{KI_FP}/{lib}.pretty'
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f'Footprint nicht gefunden: {fpid}')
    return fp


def add_line(board, x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1))
    s.SetEnd(V(x2, y2))
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    board.Add(s)


def add_outline(board, w, h, r=3.0):
    """Platinenumriss mit runden Ecken."""
    for a in ((r, 0, w - r, 0), (w, r, w, h - r), (w - r, h, r, h), (0, h - r, 0, r)):
        add_line(board, *a)
    k = r * (1 - math.sqrt(0.5))
    for (x1, y1), (xm, ym), (x2, y2) in (((0, r), (k, k), (r, 0)), ((w - r, 0), (w - k, k), (w, r)),
                                         ((w, h - r), (w - k, h - k), (w - r, h)), ((r, h), (k, h - k), (0, h - r))):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(V(x1, y1), V(xm, ym), V(x2, y2))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)


def courtyard(fp):
    return fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd).BBox()


JUST = {'L': pcbnew.GR_TEXT_H_ALIGN_LEFT, 'C': pcbnew.GR_TEXT_H_ALIGN_CENTER, 'R': pcbnew.GR_TEXT_H_ALIGN_RIGHT}


def add_text(board, text, x, y, layer=pcbnew.F_SilkS, size=1.5, rot=0, just='C', bold=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(max(size * (0.2 if bold else 0.15), 0.15)))   # JLCPCB: Strich >= 0,15 mm
    t.SetTextAngleDegrees(rot)
    t.SetHorizJustify(JUST[just])
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)


def rrect(cx, cy, w, h, r, n=10):
    pts = []
    for ox, oy, a0 in ((cx + w / 2 - r, cy - h / 2 + r, -90), (cx + w / 2 - r, cy + h / 2 - r, 0),
                       (cx - w / 2 + r, cy + h / 2 - r, 90), (cx - w / 2 + r, cy - h / 2 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts


def arc_band(cx, cy, r, t, a0, a1, n=16):
    """Bogen als Flaeche (y zeigt nach unten: 0..180 Grad ist der untere Halbkreis)."""
    ang = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return ([(cx + (r + t / 2) * math.cos(a), cy + (r + t / 2) * math.sin(a)) for a in ang] +
            [(cx + (r - t / 2) * math.cos(a), cy + (r - t / 2) * math.sin(a)) for a in reversed(ang)])


def add_poly(board, outline, holes=(), layer=pcbnew.F_SilkS):
    ps = pcbnew.SHAPE_POLY_SET()
    o = ps.NewOutline()
    for x, y in outline:
        ps.Append(mm(x), mm(y), o)
    for h in holes:
        hi = ps.NewHole(o)
        for x, y in h:
            ps.Append(mm(x), mm(y), o, hi)
    ps.Fracture()   # gr_poly kennt keine Loecher -> Schlitz-Kontur
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
    s.SetPolyShape(ps)
    s.SetFilled(True)
    s.SetWidth(0)
    s.SetLayer(layer)
    board.Add(s)


def add_logo(board, cx, cy, s, layer):
    """Desk-Mate-Kopf im Visier-Look, s = Kopfbreite in mm. Augen und Laecheln sind Aussparungen (Lötstopp scheint durch)."""
    def f(pts):
        return [(cx + x * s, cy + y * s) for x, y in pts]
    t = max(0.05 * s, 0.25) / s
    add_poly(board, f(rrect(0, 0, 1.0, 0.8, 0.34)), [f(rrect(0, 0, 1.0 - 2 * t, 0.8 - 2 * t, 0.34 - t))], layer)
    for sx in (-1, 1):
        add_poly(board, f(rrect(sx * 0.57, 0.02, 0.09, 0.32, 0.045)), (), layer)
    holes = [f(rrect(sx * 0.17, -0.06, 0.15, 0.19, 0.075)) for sx in (-1, 1)]
    if s >= 9:   # darunter wird der Spalt fuer JLCPCB zu fein
        holes.append(f(arc_band(0, -0.02, 0.15, 0.04, 35, 145)))
    add_poly(board, f(rrect(0, -0.02, 0.74, 0.40, 0.2)), holes, layer)
    add_poly(board, f(rrect(0, -0.46, 0.05, 0.10, 0.02)), (), layer)
    add_poly(board, f(rrect(0, -0.55, 0.10, 0.10, 0.05)), (), layer)


def add_silk(board, items):
    """Silkscreen aus boards.py: Logo, Texte, Pin-Namen (Position relativ zum Pad, also unabhaengig von Drehung)."""
    side = {'F': pcbnew.F_SilkS, 'B': pcbnew.B_SilkS}
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    for ref, fp in fps.items():
        if ref[0] == 'H' and ref[1:].isdigit():   # Bohrungen brauchen keine Referenz auf dem Druck
            fp.Reference().SetVisible(False)
    for it in items:
        if it[0] == 'hideref':
            for ref in it[1]:
                fps[ref].Reference().SetVisible(False)
        elif it[0] == 'moveref':
            fps[it[1]].Reference().SetPosition(V(it[2], it[3]))
        elif it[0] == 'logo':
            _, x, y, s, sd = it
            add_logo(board, x, y, s, side[sd])
        elif it[0] == 'text':
            _, txt, x, y, size, rot, sd, just, bold = it
            add_text(board, txt, x, y, side[sd], size, rot, just, bold)
        elif it[0] == 'pins':
            _, ref, labels, dx, dy, rot, just, size = it
            pads = sorted(fps[ref].Pads(), key=lambda p: int(p.GetNumber()))
            for pad, lab in zip(pads, labels):
                if lab is None:
                    continue
                ldx, ldy, lj = (dx, dy, just) if isinstance(lab, str) else lab[1:]
                lab = lab if isinstance(lab, str) else lab[0]
                p = pad.GetPosition()
                back = fps[ref].IsFlipped()   # gespiegelter Text laeuft andersherum -> L/R tauschen
                add_text(board, lab, pcbnew.ToMM(p.x) + ldx, pcbnew.ToMM(p.y) + ldy,
                         side['B' if back else 'F'], size, rot, {'L': 'R', 'R': 'L', 'C': 'C'}[lj] if back else lj)


def add_zone(board, net, layer, x1, y1, x2, y2, rule_area=False, no_tracks=False):
    z = pcbnew.ZONE(board)
    if rule_area:
        z.SetIsRuleArea(True)
        (getattr(z, 'SetDoNotAllowZoneFills', None) or z.SetDoNotAllowCopperPour)(True)
        z.SetDoNotAllowTracks(no_tracks)
        z.SetDoNotAllowVias(no_tracks)
        ls = pcbnew.LSET()
        ls.addLayer(pcbnew.F_Cu)
        ls.addLayer(pcbnew.B_Cu)
        z.SetLayerSet(ls)
    else:
        z.SetLayer(layer)
        z.SetNet(net)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.5))
        z.SetThermalReliefSpokeWidth(mm(0.6))
        z.SetMinThickness(mm(0.25))
        z.SetLocalClearance(mm(0.3))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline()
    o.NewOutline()
    for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
        o.Append(mm(x), mm(y))
    board.Add(z)
    return z


def build(name, force=False, route=True, attempts=6):
    d = f'{ROOT}/{name}'
    nl = json.load(open(f'{d}/netlist.json'))
    pcb_path = f'{d}/{name}.kicad_pcb'
    if os.path.exists(pcb_path) and not force:
        raise SystemExit(f'{pcb_path} existiert - mit --force ueberschreiben')
    with open(pcb_path, 'w') as f:
        f.write(SKELETON)
    board = pcbnew.LoadBoard(pcb_path)
    W, H = nl['w'], nl['h']

    nets = {}
    for netname in sorted(nl['nets']):
        ni = pcbnew.NETINFO_ITEM(board, netname)
        board.Add(ni)
        nets[netname] = ni

    for p in nl['parts']:
        fp = load_fp(p['footprint'])
        fp.SetReference(p['ref'])
        fp.SetValue(p['value'])
        fp.SetPath(pcbnew.KIID_PATH('/' + nl['sheet_uuid'] + '/' + p['uuid']))
        if p['dnp']:
            fp.SetDNP(True)
        board.Add(fp)
        pc = p['pcb']
        fp.SetOrientationDegrees(pc.get('rot', 0))
        fp.SetPosition(V(0, 0))
        if pc.get('side') == 'B':
            fp.Flip(V(0, 0), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        bb = courtyard(fp)
        if bb.GetWidth() == 0:
            bb = fp.GetBoundingBox(False)
        c = bb.GetCenter()
        fp.SetPosition(pcbnew.VECTOR2I(mm(pc['x']) - c.x, mm(pc['y']) - c.y))
        for pad in fp.Pads():
            net = p['pads'].get(pad.GetNumber())
            if net:
                pad.SetNet(nets[net])
        # Wert-Text auf Fab lassen, Referenz lesbar
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
        fp.Reference().SetTextThickness(mm(0.15))

    # Überlappungs-/Randcheck vor dem Routen (der eigentliche Fehlerfinder)
    boxes = []
    for fp in board.GetFootprints():
        bb = courtyard(fp)
        if bb.GetWidth() == 0:
            continue
        b = (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))
        if b[0] < -0.01 or b[1] < -0.01 or b[2] > W + 0.01 or b[3] > H + 0.01:
            print(f'  !! {fp.GetReference()} ragt ueber den Rand: {tuple(round(v, 1) for v in b)}')
        boxes.append((fp.GetReference(), b))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                print(f'  !! Ueberlappung {boxes[i][0]} {tuple(round(v, 1) for v in a)} <-> {boxes[j][0]} {tuple(round(v, 1) for v in b)}')

    add_outline(board, W, H)
    add_silk(board, nl.get('silk', []))

    def pad_xy(ref, num):
        for fp in board.GetFootprints():
            if fp.GetReference() == ref:
                for pad in fp.Pads():
                    if pad.GetNumber() == num:
                        return (pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y))
        raise SystemExit(f'Pad {ref}.{num} nicht gefunden')

    for netname, width, layer, pts in nl.get('pre_tracks', []):
        pts = [pad_xy(*q) if isinstance(q[0], str) else tuple(q) for q in pts]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(V(x1, y1))
            t.SetEnd(V(x2, y2))
            t.SetWidth(mm(width))
            t.SetLayer(pcbnew.F_Cu if layer == 'F.Cu' else pcbnew.B_Cu)
            t.SetNet(nets[netname])
            board.Add(t)
    for x1, y1, x2, y2 in nl.get('keepout_tracks', []):   # vor dem Routen: geht als Keepout in die DSN
        add_zone(board, None, None, x1, y1, x2, y2, rule_area=True, no_tracks=True)

    board.Save(pcb_path)
    print(f'{name}: {len(nl["parts"])} Footprints platziert, {len(nets)} Netze')
    pristine = open(pcb_path).read()
    pro_path = f'{d}/{name}.kicad_pro'
    pro_text = open(pro_path).read()      # pcbnew.Save schreibt das Projekt mit Defaults zurueck -> nachher restaurieren

    best = None
    for attempt in range(attempts if route else 1):
        with open(pcb_path, 'w') as f:
            f.write(pristine)
        board = pcbnew.LoadBoard(pcb_path)   # gleicher Dateiname -> Projektregeln/Netzklassen werden geladen
        nets = {n.GetNetname(): n for n in board.GetNetInfo().NetsByName().values()}
        if route:
            dsn = f'{d}/{name}.dsn'
            ses = f'{d}/{name}.ses'
            pcbnew.ExportSpecctraDSN(board, dsn)
            mt = str(1 + attempt % 4)
            us = ['Greedy', 'Global', 'Hybrid'][attempt % 3]
            cmd = ['java', '-Djava.awt.headless=true', '-jar', JAR, '-de', dsn, '-do', ses, '-mp', '150', '-l', 'en',
                   '-mt', mt, '-us', us]
            log = f'{d}/freerouting.log'
            with open(log, 'w') as lf:
                subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, text=True, timeout=3600)
            if not os.path.exists(ses):
                raise SystemExit('Freerouting hat keine .ses erzeugt - siehe ' + log)
            pcbnew.ImportSpecctraSES(board, ses)
            for t in board.GetTracks():      # Engstellen des Routers auf unsere Mindestbreite; der DRC prueft danach den Abstand
                if t.GetClass() == 'PCB_TRACK' and t.GetWidth() < mm(0.2):
                    t.SetWidth(mm(0.2))
            os.remove(dsn)
            os.remove(ses)
            os.remove(log)
        # Sperrzone (nur Kupferflaeche) und Masseflaechen erst jetzt: der Router soll dort Leiterbahnen legen duerfen
        for x1, y1, x2, y2 in nl.get('keepout', []):
            add_zone(board, None, None, x1, y1, x2, y2, rule_area=True)
        gnd = nets.get('GND')
        if gnd:
            add_zone(board, gnd, pcbnew.F_Cu, 0.5, 0.5, W - 0.5, H - 0.5)
            add_zone(board, gnd, pcbnew.B_Cu, 0.5, 0.5, W - 0.5, H - 0.5)
            for fp in board.GetFootprints():
                for pad in fp.Pads():
                    if pad.GetNetname() == 'GND':
                        pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        board.BuildConnectivity()
        open_count = board.GetConnectivity().GetUnconnectedCount(True)
        print(f'{name}: Versuch {attempt + 1} (mt={mt if route else "-"}, {us if route else "-"}): {open_count} offen')
        if best is None or open_count < best[0]:
            board.Save(pcb_path)
            best = (open_count, attempt, open(pcb_path).read())   # naechster Versuch ueberschreibt die Datei mit pristine
        if open_count == 0:
            break
    with open(pcb_path, 'w') as f:
        f.write(best[2])
    with open(pro_path, 'w') as f:
        f.write(pro_text)
    print(f'{name}: gespeichert -> {pcb_path} ({best[0]} offene Verbindungen, Versuch {best[1] + 1})')


if __name__ == '__main__':
    args = sys.argv[1:]
    build(args[0], force='--force' in args, route='--no-route' not in args,
          attempts=int(os.environ.get('VERSUCHE', 6)))
