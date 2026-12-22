"""Gehaeuse-Entwurf um die echten Platinen: Ansicht, keine Druckdatei.

    B=/Applications/Blender.app/Contents/MacOS/Blender
    $B -b --factory-startup -P gehaeuse.py -- [samples] [prozent] [aussen,schnitt,hinten,glb]

Schreibt ansicht/gehaeuse-*.png und ansicht/gehaeuse.glb und prueft, dass keine Platine die Schale beruehrt.
Welt in mm: x rechts, y nach hinten, z hoch; der Tisch ist z = 0. Braucht die GLBs aus export_fab.py.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '..', 'kicad', 'gen'))
import render3d as r  # noqa: E402

WAND, NEIGUNG = 3.0, math.radians(20)            # Spec 2.6: Frontpanel 20 Grad nach hinten geneigt
MITTE = (0, 80, 88)                              # Koerpermitte
KOERPER = dict(a=(104, 104), b=(110, 78), c=(100, 84), n=5.0)      # Halbachsen je (minus, plus)
KOPF_M, KOPF = (0, 104, 239), dict(a=(84, 84), b=(48, 48), c=(52, 52), n=3.0)
PCB_TIEF, PCB_UNTEN = 13.0, 20.0                 # Frontpanel: Unterseite hinter der Blende, Unterkante ueber dem Knick
T = Matrix(((1, 0, 0, 0), (0, math.sin(NEIGUNG), -math.cos(NEIGUNG), 0),
            (0, math.cos(NEIGUNG), math.sin(NEIGUNG), 4), (0, 0, 0, 1)))   # Blende: x, y die Schraege hinauf, z nach aussen
FRONT = (Vector((0, -math.cos(NEIGUNG), math.sin(NEIGUNG))), None)
fx, fy = lambda x: x - 60, lambda y: PCB_UNTEN + 136 - y                  # Frontpanel-Koordinaten -> Blende

WEISS = ('Gehaeuse weiss', (0.80, 0.81, 0.83), 0.35)
BLENDE = ('Gehaeuse Blende', (0.66, 0.68, 0.71), 0.45)
DUNKEL = ('Gehaeuse dunkel', (0.035, 0.04, 0.048), 0.45)
VISIER = ('Visier', (0.004, 0.012, 0.02), 0.06)
LICHT = ('Augenlicht', (0.03, 0.72, 0.85), 0.4, 0.0, 2.6)
MUND = ('Mundlicht', (0.03, 0.72, 0.85), 0.4, 0.0, 2.6)


def netz(name, v, f, m, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(c / 1000 for c in p) for p in v], [], f)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(r.mat(*m))
    if smooth:
        me.shade_smooth()
    return o


def huelle(name, mitte, form, m, ebenen=(), d=0.0, seg=(220, 140), innen=False):
    """Superellipsoid, von weich verrundeten Ebenen (Normale, Abstand, Kantenschaerfe) begrenzt; d = Versatz nach innen in mm."""
    nu, nv = seg
    th, ph = np.meshgrid(np.arange(nu) * 2 * np.pi / nu, np.linspace(0, np.pi, nv + 1)[1:-1])
    ri = np.stack([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)], -1).reshape(-1, 3)
    ri = np.vstack([ri, [[0, 0, 1], [0, 0, -1]]])
    h = np.stack([np.where(ri[:, i] < 0, form[k][0], form[k][1]) - d for i, k in enumerate('abc')], -1)
    lo, hi = np.zeros(len(ri)), np.full(len(ri), 400.0)
    for _ in range(40):
        t = (lo + hi) / 2
        p = ri * t[:, None]
        F = (np.abs(p / h) ** form['n']).sum(1)
        for nrm, dist, e in ebenen:
            F += np.minimum(np.maximum(0, p @ np.array(nrm)) / (dist - d), 3) ** e
        lo, hi = np.where(F < 1, t, lo), np.where(F < 1, hi, t)
    v = ri * lo[:, None] + np.array(mitte)
    f = [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu) for j in range(nv - 2) for i in range(nu)]
    f += [(len(v) - 2, i, (i + 1) % nu) for i in range(nu)] + [(len(v) - 1, (nv - 2) * nu + (i + 1) % nu, (nv - 2) * nu + i) for i in range(nu)]
    return netz(name, v, [q[::-1] for q in f] if innen else f, m)


def rundeck(w, h, rad, x=0, y=0, n=10):
    return [(x + sx * (w / 2 - rad) + rad * math.cos(a), y + sy * (h / 2 - rad) + rad * math.sin(a))
            for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
            for a in (math.pi / 2 * (q + k / n) for k in range(n + 1))]


def kreis(rad, x=0, y=0, n=64):
    return [(x + rad * math.cos(2 * math.pi * i / n), y + rad * math.sin(2 * math.pi * i / n)) for i in range(n)]


def prisma(name, um, z0, z1, m, M=None):
    n = len(um)
    v = [(x, y, z) for z in (z0, z1) for x, y in um]
    o = netz(name, v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, False)
    return setzen(o, M)


def setzen(o, M):
    """Matrix in mm auf das Netz anwenden."""
    if M is not None:
        M = M.copy()
        M.translation /= 1000
        o.data.transform(M)
    return o


def schneide(o, werkzeuge, art='DIFFERENCE'):
    for w in werkzeuge:
        k = o.modifiers.new('k', 'BOOLEAN')
        k.operation, k.object, k.solver = art, w, 'MANIFOLD'
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='k')
        assert len(o.data.polygons) > 20, f'{o.name}: Schnitt mit {w.name} ging schief'
        bpy.data.objects.remove(w)
    return o


def fase(o, breite, winkel=35):
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments, b.limit_method, b.angle_limit = breite / 1000, 3, 'ANGLE', math.radians(winkel)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier='b')
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(winkel))
    return o


def hohl(name, mitte, form, m, ebenen=()):
    return r.join(name, [huelle(name, mitte, form, m, ebenen), huelle('i', mitte, form, m, ebenen, WAND, (120, 76), innen=True)])


def fuge(mitte, form, m, ebenen, y):
    """0,7 mm breite, 0,9 mm tiefe Trennfuge zwischen vorderer und hinterer Schale."""
    s = prisma('fuge', rundeck(400, 400, 1), -0.35, 0.35, m, Matrix.Translation((0, y, mitte[2])) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    return schneide(s, [huelle('k', mitte, form, m, ebenen, 0.9, (120, 76))]) if len(s.data.polygons) > 40 else s


def kopf_y(x, z, d=0.0):
    a, b, c, n = KOPF['a'][0] - d, KOPF['b'][0] - d, KOPF['c'][0] - d, KOPF['n']
    return KOPF_M[1] - b * max(0.0, 1 - abs(x / a) ** n - abs(z / c) ** n) ** (1 / n)


def aufkopf(name, um, m, d, ringe=14, mz=0.0):
    """Flaeche mit Umriss um (x, z relativ zur Kopfmitte), die der Kopfwoelbung folgt."""
    n = len(um)
    v = [(0, kopf_y(0, mz, d), KOPF_M[2] + mz)] if ringe else []
    cx, cz = sum(p[0] for p in um) / n, sum(p[1] for p in um) / n
    v = [(cx, kopf_y(cx, cz, d), KOPF_M[2] + cz)]
    for k in range(1, ringe + 1):
        for x, z in um:
            X, Z = cx + (x - cx) * k / ringe, cz + (z - cz) * k / ringe
            v.append((X, kopf_y(X, Z, d), KOPF_M[2] + Z))
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    f += [(1 + (k - 1) * n + i, 1 + k * n + i, 1 + k * n + (i + 1) % n, 1 + (k - 1) * n + (i + 1) % n) for k in range(1, ringe) for i in range(n)]
    return netz(name, v, f, m)


def oval(a, c, n, z=0, k=120):
    p = lambda w, e: math.copysign(abs(w) ** (2 / e), w)
    return [(a * p(math.cos(t), n), z + c * p(math.sin(t), n)) for t in (2 * math.pi * i / k for i in range(k))]


def text(s, x, y, z, h, m, align='LEFT'):
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.align_x, c.align_y = s, h * 1.4 / 1000, align, 'CENTER'
    o = bpy.data.objects.new('t', c)
    o.location = (x / 1000, y / 1000, z / 1000)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True)
    o.data.materials.clear()
    o.data.materials.append(r.mat(*m))
    return o


def bauen():
    front = (FRONT[0], FRONT[0].dot(Vector((0, 0, 4)) - Vector(MITTE)), 20)
    ebenen = [front, (Vector((0, 0, -1)), MITTE[2] - 4, 28)]
    teile = {}

    # ---- Koerper: hohle Schale mit Ausschnitten
    k = hohl('Schale Koerper', MITTE, KOERPER, WEISS, ebenen)
    stehend = Matrix.Rotation(math.pi / 2, 4, 'X')                                   # Umriss x/z, Tiefe entlang -y
    loch = [prisma('front', rundeck(176.8, 150.8, 20.4, 0, 88), -14, 12, WEISS, T),
            prisma('hals', kreis(17, 0, KOPF_M[1]), 150, 190, WEISS),
            prisma('usbc', rundeck(10.4, 4.6, 2.2, 14, 30), -175, -140, DUNKEL, stehend),
            prisma('daten', rundeck(12.4, 7.4, 1.5, -32, 30), -175, -140, DUNKEL, stehend)]
    loch += [prisma('luft', rundeck(3, 26, 1.49, 26 + 7 * i, 78), -175, -140, WEISS, stehend) for i in range(6)]
    loch.append(fuge(MITTE, KOERPER, WEISS, ebenen, 96))
    teile['koerper'] = schneide(k, loch)

    # ---- Blende: Tastenebene, Displayrahmen 5,5 mm hoeher (das Modul steht auf 11-mm-Bolzen)
    b = prisma('Blende', rundeck(176, 150, 20, 0, 88), -2.5, 0, BLENDE)
    dx, dy = fx(62), fy(31)
    schneide(b, [prisma('d', rundeck(88, 52, 3, dx - 2, dy), -9, 9, BLENDE), prisma('t', rundeck(116, 20, 3, 0, fy(70)), -9, 9, BLENDE),
                 prisma('m', rundeck(39.4, 39.4, 3, 0, fy(105.5)), -9, 9, BLENDE), prisma('e', kreis(11.2, fx(100), fy(108)), -9, 9, BLENDE)]
             + [prisma('s', rundeck(3.2, 108, 1.5, s * 75, 88), -9, 9, BLENDE) for s in (-1, 1)])
    b = fase(b, 0.5)
    auflage = prisma('a', rundeck(181, 155, 22, 0, 88), -5, -2.6, BLENDE)              # Falz, auf dem die Blende liegt
    schneide(auflage, [prisma('i', rundeck(169, 143, 17, 0, 88), -9, 9, BLENDE)])
    teile['blende'] = setzen(r.join('Blende', [b, auflage]), T)
    d = prisma('Displayrahmen', rundeck(95, 59, 8, dx - 2, dy), -0.4, 5.6, DUNKEL)
    schneide(d, [prisma('i', rundeck(88, 52, 3, dx - 2, dy), -5, 3.6, DUNKEL), prisma('w', rundeck(61, 46.6, 1.5, dx, dy), 0, 9, DUNKEL)])
    teile['rahmen'] = setzen(fase(d, 0.9), T)

    # ---- Bauchbild: Beispielinhalt
    z = 1.54 + 15.1 - PCB_TIEF
    hell, tuerkis = ('Bild hell', (0.75, 0.82, 0.85), 0.5, 0.0, 1.3), ('Bild tuerkis', (0.03, 0.72, 0.85), 0.5, 0.0, 1.8)
    ui = [prisma('g', rundeck(57.6, 43.2, 0.5, dx, dy), z, z + 0.05, ('Bild dunkel', (0.004, 0.012, 0.02), 0.15)),
          text('Claude arbeitet', dx - 25, dy + 14.5, z + 0.12, 4.2, hell), text('Desk-Mate, seit 2:14', dx - 25, dy + 8, z + 0.12, 2.2, tuerkis),
          text('Blender.dmg', dx - 25, dy - 1, z + 0.12, 2.6, hell), text('64 %', dx + 25, dy - 1, z + 0.12, 2.6, hell, 'RIGHT'),
          prisma('l', rundeck(50, 2.4, 1.19, dx, dy - 6), z + 0.08, z + 0.1, ('Bild Leiste', (0.05, 0.09, 0.11), 0.5)),
          prisma('l', rundeck(32, 2.4, 1.19, dx - 9, dy - 6), z + 0.12, z + 0.14, tuerkis)]
    ui += [text(s, dx - 24 + 9.6 * i, dy - 17.5, z + 0.12, 1.9, hell, 'CENTER') for i, s in enumerate(('Ja', 'Nein', 'Foto', 'Mute', 'Play', 'Mehr'))]
    teile['bild'] = setzen(r.join('Bauchbild', ui), T)

    # ---- Zwei Motorfader (Koerpermass angenommen, am echten Teil messen)
    for n, (s, hub) in enumerate(((-1, 26), (1, -14)), 1):
        f = [prisma('k', rundeck(13, 132, 1, s * 75, 88), -16, -2.6, r_m('metal')), prisma('k', kreis(7, s * 75, 38), -34, -16, r_m('metal')),
             prisma('k', rundeck(1.6, 5, 0.5, s * 75, 88 + hub), -4, 3, r_m('metal'))]
        kap = fase(prisma('k', rundeck(12, 24, 2, s * 75, 88 + hub), 2, 11, DUNKEL), 1.2)
        f += [kap, prisma('k', rundeck(12.1, 1.0, 0.4, s * 75, 88 + hub), 10, 11.1, LICHT)]
        f += [prisma('k', rundeck(4 if i % 5 else 6, 0.5, 0.2, s * 84, 38 + 10 * i), 0, 0.06, DUNKEL) for i in range(11)]
        teile[f'fader{n}'] = setzen(r.join(f'Fader {n}', f), T)

    # ---- Kopf: Schale mit Visier, Ohren, Kappe
    kopf = hohl('Schale Kopf', KOPF_M, KOPF, WEISS)
    auf = [(x, z + KOPF_M[2]) for x, z in oval(70.5, 37.5, 3.0)]
    schneide(kopf, [prisma('v', auf, -(KOPF_M[1] - 20), -20, WEISS, stehend), fuge(KOPF_M, KOPF, WEISS, (), KOPF_M[1] + 10),
                    prisma('hals', kreis(17, 0, KOPF_M[1]), 170, 200, WEISS)])
    teile['kopf'] = kopf
    vi = aufkopf('Visier', oval(70, 37, 3.0), VISIER, 1.2, 12)
    so = vi.modifiers.new('s', 'SOLIDIFY')
    so.thickness, so.offset = 0.0025, -1
    bpy.context.view_layer.objects.active = vi
    bpy.ops.object.modifier_apply(modifier='s')
    teile['visier'] = vi
    auge = [(13 * math.cos(t), 14 * math.sin(t) - 4) for t in (math.pi * i / 40 for i in range(41))]
    auge += [(-13 + 26 * i / 20, -4 + 2.2 * math.sin(math.pi * i / 20)) for i in range(1, 20)]
    for s, n in ((-1, 'links'), (1, 'rechts')):
        teile['licht' + n] = aufkopf(f'Augenlicht {n}', [(x + s * 33, z + 4) for x, z in auge], LICHT, 1.0)
        teile['disp' + n] = setzen(r.eye(f'Augendisplay {n}', 0, 14, 0), Matrix.Translation((s * 33, KOPF_M[1] - 36, KOPF_M[2] + 4)) @ stehend)
    band = [math.radians(210 + 120 * i / 40) for i in range(41)]
    v, q = [], 5
    for t in band:
        for j in range(q):
            rr = 15 + 3.6 * j / (q - 1)
            x, zz = rr * math.cos(t), rr * math.sin(t) - 4
            v.append((x, kopf_y(x, zz, 1.0), KOPF_M[2] + zz))
    teile['mund'] = netz('Mund', v, [(i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j) for i in range(40) for j in range(q - 1)], MUND)
    quer = Matrix.Rotation(math.pi / 2, 4, 'Y')
    for s in (-1, 1):
        o = fase(prisma('Ohr', kreis(19), -8, 8, WEISS), 4)
        teile[f'ohr{s}'] = setzen(o, Matrix.Translation((s * 85, KOPF_M[1], KOPF_M[2])) @ quer)
        arm = huelle('Arm', (0, 0, 0), dict(a=(13, 13), b=(23, 23), c=(50, 50), n=2.4), WEISS, seg=(96, 64))
        teile[f'arm{s}'] = setzen(arm, Matrix.Translation((s * 112, 88, 98)) @ Matrix.Rotation(s * math.radians(-9), 4, 'Y'))
    teile['kappe'] = huelle('Kappe', (0, KOPF_M[1], KOPF_M[2] + 50), dict(a=(30, 30), b=(24, 24), c=(9, 9), n=2.8), BLENDE, seg=(96, 48))
    teile['hals'] = fase(prisma('Hals', kreis(16, 0, KOPF_M[1]), 166, 196, DUNKEL), 1)
    servo = ('Servo blau', (0.02, 0.12, 0.45), 0.4)
    teile['servo1'] = prisma('Servo Schwenken', rundeck(22.8, 12.2, 0.5, 5.5, KOPF_M[1]), 137, 165.5, servo)
    teile['servo2'] = prisma('Servo Nicken', rundeck(12.2, 22.8, 0.5, 0, KOPF_M[1]), 196.5, 225, servo)
    teile['fuesse'] = r.join('Fuesse', [prisma('f', kreis(8, sx * 70, y), 0, 4.5, DUNKEL) for sx in (-1, 1) for y in (38, 126)])

    # ---- Platinen an ihren Platz
    lage = {'mainboard': Matrix.Translation((-50, 141, 12)),
            'frontpanel': T @ Matrix.Translation((-60, PCB_UNTEN + 136, -PCB_TIEF)),
            'eye-adapter': Matrix.Translation((21, KOPF_M[1] + 4, KOPF_M[2] + 19)) @ Matrix.Rotation(math.pi, 4, 'Z') @ stehend}
    platinen = {}
    for n, M in lage.items():
        w = r.load(n, r.WHITE, r.INK)
        M = M.copy()
        M.translation /= 1000
        w.matrix_world = M
        if n == 'eye-adapter':                                                       # Displays und Kabel sitzen im Kopf anders
            for o in [o for o in w.children_recursive if o.name.startswith(('Auge', 'Dupont', 'Kabel'))]:
                bpy.data.objects.remove(o)
        for o in [o for o in w.children_recursive if n == 'mainboard' and o.name == 'U2']:
            for v in o.data.vertices:                                                # Beinchen nach dem Loeten gekuerzt, KiCad zeigt volle Laenge
                v.co.z = max(v.co.z, -0.0025)
        platinen[n] = w
    teile['bolzen'] = r.join('Bolzen', [prisma('f', kreis(3, sx * 46, y), 6.5, 12, r_m('brass'), None) for sx in (-1, 1) for y in (45, 137)])
    bpy.context.view_layer.update()
    return teile, platinen


def r_m(k):
    m = r.M(k)
    b = m.node_tree.nodes['Principled BSDF'].inputs
    return m.name, tuple(b['Base Color'].default_value)[:3], b['Roughness'].default_value, b['Metallic'].default_value


def pruefen(teile, platinen):
    """Beruehrt etwas die Schale oder sich gegenseitig? Tasten, Knopf und Fader duerfen durch die Blende."""
    baum = lambda o: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
    schale = {n: baum(teile[n]) for n in ('koerper', 'blende', 'rahmen', 'kopf', 'visier', 'servo1', 'servo2', 'fader1', 'fader2', 'displinks', 'disprechts')}
    fehler, bb = [], {}
    for n, w in platinen.items():
        for o in [o for o in w.children_recursive if o.type == 'MESH']:
            bb[n, o.name] = baum(o)
    for (n, name), t in bb.items():
        fehler += [f'{n}/{name} beruehrt {s}' for s, u in schale.items() if t.overlap(u)]
    print('Mainboard tiefster Punkt:', *sorted((round(min((o.matrix_world @ v.co).z for v in o.data.vertices) * 1000, 1), o.name) for o in platinen['mainboard'].children_recursive if o.type == 'MESH')[:4])
    paare = [(a, b) for a in bb for b in bb if a[0] < b[0] and bb[a].overlap(bb[b])]
    fehler += [f'{a} beruehrt {b}' for a, b in paare]
    fehler += [f'{a} beruehrt {b}' for a in ('fader1', 'fader2', 'servo1', 'servo2', 'displinks', 'disprechts') for b in ('koerper', 'kopf', 'visier') if schale[a].overlap(schale[b])]
    print('PRUEFUNG', 'ok: nichts beruehrt sich' if not fehler else fehler)
    p = [o.matrix_world @ v.co * 1000 for o in teile.values() for v in o.data.vertices]
    print('MASS  B x T x H mm:', *(round(max(q[i] for q in p) - min(q[i] for q in p)) for i in range(3)))
    return fehler


def szene(ziel, dist, elev, azim, res, samples):
    r.studio(tuple(c / 1000 for c in ziel), dist, elev, azim, lens=62, res=res, samples=samples)
    for l in bpy.data.lights:
        l.energy *= 2.3
    bpy.data.objects['Plane'].scale = (30, 30, 1)                                   # Horizont aus dem Bild


def main(samples=96, prozent=100, was='aussen,schnitt,hinten,glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    print('Blender', bpy.app.version_string)
    teile, platinen = bauen()
    fehler = pruefen(teile, platinen)
    print('Punkte:', sorted(((len(o.data.vertices), n) for n, o in teile.items()), reverse=True)[:8])
    if 'glb' in was:
        bpy.ops.object.select_all(action='DESELECT')
        for n, w in platinen.items():                                               # nur der Platz; die Platinen laedt die Seite dazu
            e = bpy.data.objects.new('Platz ' + n, None)
            e.matrix_world = w.matrix_world
            bpy.context.collection.objects.link(e)
            e.select_set(True)
        for o in teile.values():
            o.select_set(True)
        ziel = os.path.join(r.OUT, 'gehaeuse.glb')
        bpy.ops.export_scene.gltf(filepath=ziel, export_format='GLB', use_selection=True, export_apply=True, export_texcoords=False, export_animations=False)
        print('gehaeuse.glb', os.path.getsize(ziel) // 1024, 'KB')
    bilder = {'aussen': ((0, 78, 136), 0.86, 18, -22), 'hinten': ((0, 78, 136), 0.86, 18, 152), 'schnitt': ((0, 80, 138), 0.80, 18, 64)}
    for n, (ziel, dist, el, az) in bilder.items():
        if n not in was:
            continue
        if n == 'schnitt':
            for t in ('koerper', 'blende', 'kopf', 'visier'):
                schneide(teile[t], [prisma('halb', rundeck(200, 600, 1, 163 if t != 'kopf' and t != 'visier' else 157, 80), -50, 400, WEISS)])
            for t in ('ohr1', 'arm1', 'fader2'):
                bpy.data.objects.remove(teile.pop(t))
        for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT') or o.name.startswith(('ziel', 'Plane'))]:
            bpy.data.objects.remove(o)
        for l in list(bpy.data.lights):
            bpy.data.lights.remove(l)
        szene(ziel, dist, el, az, (1500, 1600), samples)
        r.shoot(os.path.join(r.OUT, f'gehaeuse-{n}.png'), prozent)
    assert not fehler, fehler


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    main(*(int(x) if x.isdigit() else x for x in a))
