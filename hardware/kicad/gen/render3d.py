"""Schritt 4: 3D-Ansicht mit allen gesteckten Modulen (KiCad kennt nur die geloeteten Teile).

    B=/Applications/Blender.app/Contents/MacOS/Blender
    $B -b --factory-startup -P render3d.py -- mainboard          # <board>/fab/<board>-3d.png + hardware/3d/ansicht/<board>.glb
    $B -b --factory-startup -P render3d.py -- alle               # hardware/3d/ansicht/alle.png

Braucht <board>/fab/<board>.glb aus export_fab.py. Positionen kommen aus netlist.json, Modulmasse aus
vault/Hardware/Module-Masse.md. Die Module sind vereinfachte Koerper mit echten Aussenmassen, keine CAD-Modelle.
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(os.path.dirname(ROOT), '3d', 'ansicht')
TOP = 1.54           # Platinenoberseite in mm (KiCad-GLB: Koerper 1,51 + Lagen)
SOCK = 8.5           # Hoehe Buchsenleiste
PINROW = 2.5         # Kunststoff der Stiftleiste am Modul
KEYCAP, ACCENT = (0.80, 0.80, 0.78), (0.02, 0.55, 0.62)

_mats = {}


def mat(name, rgb, rough=0.5, metal=0.0, emit=0.0):
    if name not in _mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*rgb, 1)
        b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metal
        if emit:
            b.inputs['Emission Color'].default_value = (*rgb, 1)
            b.inputs['Emission Strength'].default_value = emit
        _mats[name] = m
    return _mats[name]


def M(k):
    return mat(*{
        'black': ('Kunststoff schwarz', (0.02, 0.02, 0.022), 0.45), 'pcbblack': ('PCB schwarz', (0.012, 0.014, 0.016), 0.3),
        'pcbred': ('PCB rot', (0.45, 0.015, 0.02), 0.3), 'pcbblue': ('PCB blau', (0.01, 0.05, 0.22), 0.3),
        'metal': ('Metall', (0.72, 0.73, 0.75), 0.28, 1.0), 'gold': ('Gold', (0.83, 0.58, 0.2), 0.3, 1.0),
        'brass': ('Messing', (0.72, 0.5, 0.2), 0.3, 1.0), 'chip': ('Chip', (0.03, 0.03, 0.035), 0.55),
        'cap': ('Tastenkappe', KEYCAP, 0.55), 'accent': ('Tastenkappe Makro', ACCENT, 0.5),
        'glass': ('Displayglas', (0.004, 0.012, 0.02), 0.08), 'glow': ('Displaybild', (0.03, 0.75, 0.85), 0.4, 0.0, 2.2),
        'white': ('Kunststoff weiss', (0.8, 0.8, 0.8), 0.5), 'ptc': ('PTC gelb', (0.75, 0.42, 0.03), 0.5),
        'knob': ('Drehknopf', (0.03, 0.03, 0.032), 0.35)}[k])


def _finish(o, name, m, bevel):
    o.name = name
    o.data.materials.clear()
    o.data.materials.append(M(m))
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bevel / 1000, 3
        b.limit_method = 'ANGLE'
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='b')
    return o


def box(x, y, z, w, d, h, m, bevel=0.0, taper=1.0):
    """Quader: Mitte x/y in Platinenkoordinaten (y nach unten), z = Unterkante, mm. taper verjuengt oben."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    for v in o.data.vertices:
        k = taper if v.co.z > 0 else 1.0
        v.co = (v.co.x * w * k / 1000, v.co.y * d * k / 1000, (v.co.z + 0.5) * h / 1000)
    o.location = (x / 1000, -y / 1000, z / 1000)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    return _finish(o, 'b', m, bevel)


def cyl(x, y, z, r, h, m, n=40, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r / 1000, depth=h / 1000,
                                        location=(x / 1000, -y / 1000, (z + h / 2) / 1000))
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    o = bpy.context.object
    if n > 8:
        bpy.ops.object.shade_smooth_by_angle(angle=0.6)
    return _finish(o, 'c', m, bevel)


def join(name, parts):
    parts = [p for p in parts if p]
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    parts[0].name = parts[0].data.name = name
    return parts[0]


def face(x, y, z, s, eyes_only=False):
    """Desk-Mate-Gesicht als Leuchtflaechen (Augen, Laecheln)."""
    out = [box(x + sx * 0.27 * s, y - 0.07 * s, z, 0.16 * s, 0.10 * s, 0.05, 'glow') for sx in (-1, 1)]
    out += [cyl(x + sx * 0.27 * s, y + (-0.07 + k * 0.05) * s, z, 0.08 * s, 0.05, 'glow', 40) for sx in (-1, 1) for k in (-1, 1)]
    if not eyes_only:
        for i in range(37):
            a = math.radians(30 + 120 * i / 36)
            out.append(cyl(x + 0.2 * s * math.cos(a), y + 0.02 * s + 0.2 * s * math.sin(a), z, 0.022 * s, 0.05, 'glow', 14))
    return out


# ---------------------------------------------------------------- Module
def devkit(ref, x, y, rot):
    zp = TOP + SOCK + PINROW
    yc = y + 3.3                                    # Pinfeld sitzt zum Antennenende versetzt
    o = [box(x + s * 11.43, yc, TOP, 2.5, 22 * 2.54, SOCK, 'black') for s in (-1, 1)]
    o += [box(x + s * 11.43, yc, TOP + SOCK, 2.5, 22 * 2.54, PINROW, 'black') for s in (-1, 1)]
    o.append(box(x, y, zp, 25.4, 62.7, 1.6, 'pcbblack'))
    zt = zp + 1.6
    o += [cyl(x + s * 11.43, yc + (i - 10.5) * 2.54, zt, 0.75, 0.6, 'gold', 8) for s in (-1, 1) for i in range(22)]
    o.append(box(x, y + 24.6, zt, 18.0, 25.5, 0.8, 'pcbblack'))                  # WROOM-1-Traegerplatine mit Antenne
    o.append(box(x, y + 21.4, zt + 0.8, 16.6, 17.6, 2.3, 'metal', 0.3))
    for i in range(5):                                                           # Maeanderantenne
        o.append(box(x - 6 + i * 3, y + 34.2, zt + 0.8, 0.5, 4.2, 0.05, 'gold'))
        o.append(box(x - 4.5 + i * 3, y + 34.2 + (2 if i % 2 else -2), zt + 0.8, 3.2, 0.5, 0.05, 'gold'))
    for s in (-1, 1):
        o.append(box(x + s * 6.2, y - 28.6, zt, 8.0, 6.0, 2.8, 'metal', 0.5))    # zwei USB-Buchsen zur Rueckwand
        o.append(box(x + s * 7.5, y - 17.5, zt, 3.2, 4.2, 1.6, 'metal', 0.2))    # BOOT / RST
        o.append(cyl(x + s * 7.5, y - 17.5, zt + 1.6, 0.9, 0.5, 'black', 20))
    o.append(box(x, y - 13, zt, 5, 5, 0.9, 'chip'))
    o.append(box(x, y - 5, zt, 3.0, 6.5, 1.6, 'chip'))
    o.append(box(x, y - 22, zt, 3.5, 3.5, 1.6, 'white', 0.2))                    # RGB-LED
    return join(ref, o)


def drv8833(ref, x, y, rot):
    """HW-627 (18,5 x 16), im Sockel um 90 Grad gedreht: Pinreihen liegen waagrecht."""
    zp = TOP + SOCK + PINROW
    o = [box(x, y + s * 7.62, TOP, 6 * 2.54, 2.5, SOCK, 'black') for s in (-1, 1)]
    o += [box(x, y + s * 7.62, TOP + SOCK, 6 * 2.54, 2.5, PINROW, 'black') for s in (-1, 1)]
    o.append(box(x, y, zp, 16.0, 18.5, 1.6, 'pcbblack'))
    o += [cyl(x + (i - 2.5) * 2.54, y + s * 7.62, zp + 1.6, 0.75, 0.6, 'gold', 8) for s in (-1, 1) for i in range(6)]
    o.append(box(x, y, zp + 1.6, 5.0, 4.4, 1.0, 'chip'))
    o += [box(x + s * 5.2, y - 1, zp + 1.6, 1.4, 2.4, 1.2, 'ptc') for s in (-1, 1)]
    return join(ref, o)


def polyfuse(ref, x, y, rot):
    o = [box(x, y, TOP + 3.0, 11.0, 2.8, 14.5, 'ptc', 1.3)]
    o += [cyl(x + s * 2.54, y, TOP - 2.5, 0.4, 7, 'metal', 12) for s in (-1, 1)]
    return join(ref, o)


def mx(ref, x, y, rot):
    macro = int(ref[2:]) > 6
    o = [box(x, y, TOP, 14.0, 14.0, 5.0, 'black', 0.3), box(x, y, TOP + 5.0, 15.6, 15.6, 1.0, 'black', 0.3),
         box(x, y, TOP + 6.0, 14.0, 14.0, 5.6, 'black', 0.4, taper=0.78)]
    o.append(box(x, y, TOP + 9.0, 18.1, 18.1, 7.6, 'accent' if macro else 'cap', 1.4, taper=0.72))
    return join(ref, o)


def encoder(ref, x, y, rot):
    o = [box(x, y, TOP, 12.4, 13.2, 6.5, 'metal', 0.3), cyl(x, y, TOP + 6.5, 3.0, 13.5, 'metal'),
         cyl(x, y, TOP + 8.0, 10.0, 14.0, 'knob', 72, 0.8), box(x, y - 6.8, TOP + 22.0, 0.9, 5.0, 0.06, 'white')]
    return join(ref, o)


def mcp(ref, x, y, rot):
    return join(ref + ' IC', [box(x, y, TOP + 4.6, 6.6, 34.7, 3.4, 'chip', 0.3), cyl(x, y - 15.6, TOP + 7.95, 0.9, 0.08, 'black', 20)])


def belly(ref, x, y, rot):
    """MSP2807: 86 x 50, Header links (x - 2 mm vom Modulrand), auf 11-mm-Bolzen."""
    x0, y0, z = x - 2.0, y - 25.0, TOP + 11.0
    o = [box(x0 + 43, y0 + 25, z, 86, 50, 1.6, 'pcbred', 0.0)]
    o.append(box(x0 + 45.0, y0 + 25, z + 1.6, 69.2, 50.0, 0.9, 'white'))
    o.append(box(x0 + 45.0, y0 + 25, z + 2.5, 69.2, 49.6, 1.5, 'glass', 0.2))
    o += face(x0 + 43.0, y0 + 24, z + 4.0, 34)
    o.append(box(x, y, z - PINROW, 2.5, 14 * 2.54, PINROW, 'black'))
    o += [cyl(x, y + (i - 6.5) * 2.54, z + 1.6, 0.75, 0.7, 'gold', 8) for i in range(14)]
    for dx, dy in ((4.96, 3), (81.04, 3), (4.96, 47), (81.04, 47)):
        o += [cyl(x0 + dx, y0 + dy, TOP, 2.9, 11, 'brass', 6), cyl(x0 + dx, y0 + dy, z + 1.6, 2.7, 1.9, 'metal', 28, 0.4)]
    return join(ref, o)


def eye(ref, x, y, z=9.0):
    """GC9A01-Rundmodul (38 x 45 mm); haengt in echt am Dupont-Kabel hinter dem Visier, hier dahinter gezeigt."""
    o = [box(x, y + 4, z, 37, 7.5, 1.6, 'pcbblack'), cyl(x, y - 14, z, 19.0, 1.6, 'pcbblack', 72),
         cyl(x, y - 14, z + 1.6, 17.8, 1.6, 'glass', 72, 0.3), cyl(x, y - 14, z + 3.2, 7.4, 0.06, 'glow', 48),
         cyl(x + 2.4, y - 16.6, z + 3.26, 1.9, 0.05, 'white', 24)]
    return join(ref, o)


MODULES = {'mainboard': {'U1': devkit, 'U3': drv8833, 'U4': drv8833, 'F1': polyfuse},
           'frontpanel': {'ENC1': encoder, 'U8': mcp, 'DSP1': belly, **{f'SW{i}': mx for i in range(1, 11)}},
           'eye-adapter': {}}


def cable(x1, y1, x2, y2, z1, z2, rgb, i):
    c = bpy.data.curves.new('Kabel', 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u = '3D', 0.00065, 2, 10
    s = c.splines.new('BEZIER')
    s.bezier_points.add(1)
    for p, (x, y, z), hy in zip(s.bezier_points, ((x1, y1, z1), (x2, y2, z2)), (-1, 1)):
        p.co = (x / 1000, -y / 1000, z / 1000)
        p.handle_right = p.handle_left = (x / 1000, -y / 1000, (z + 9) / 1000)
    o = bpy.data.objects.new('Kabel', c)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    o.data.materials.append(mat(f'Kabel {i}', rgb, 0.5))
    return o


def load(board, mask, silk):
    """KiCad-GLB laden, Schichten einfaerben, Module aufsetzen. Gibt ein Eltern-Empty zurueck."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{ROOT}/{board}/fab/{board}.glb')
    new = [o for o in bpy.data.objects if o not in before]
    names = {'body': 'Platine', 'mask': 'Loetstopp', 'silk': 'Bestueckungsdruck', 'pads': 'Pads'}
    for o in [o for o in new if o.type == 'MESH']:
        w = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = w
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if o.name.startswith('=>'):
            c = [round(v, 2) for v in o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]]
            kind = 'silk' if min(c) > 0.9 else 'pads' if c[0] == c[1] == c[2] else 'mask' if c[0] < 0.2 else 'body'
            o.data.materials.clear()
            o.data.materials.append({'silk': mat('Bestueckungsdruck', silk, 0.6), 'pads': mat('Zinn', (0.78, 0.79, 0.8), 0.3, 1.0),
                                     'mask': mat('Loetstopp', mask, 0.32), 'body': mat('FR4', (0.55, 0.5, 0.33), 0.6)}[kind])
            o.name = names[kind]
            if kind == 'body':
                z = [(o.matrix_world @ v.co).z * 1000 for v in o.data.vertices]
                print(f'{board}: Platine z {min(z):.2f}..{max(z):.2f} mm')
    for o in [o for o in new if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    parts = {p['ref']: p['pcb'] for p in json.load(open(f'{ROOT}/{board}/netlist.json'))['parts']}
    for ref, fn in MODULES[board].items():
        fn(ref, parts[ref]['x'], parts[ref]['y'], parts[ref].get('rot', 0))
    if board == 'eye-adapter':
        cols = [(0.6, 0.02, 0.02), (0.02, 0.02, 0.02), (0.75, 0.6, 0.02), (0.02, 0.35, 0.05), (0.02, 0.1, 0.6), (0.6, 0.2, 0.01), (0.35, 0.05, 0.5)]
        for n, ref, ex in ((0, 'J12', -4), (1, 'J13', 46)):
            eye(f'Auge {"links" if n == 0 else "rechts"}', ex, -22)
            for i in range(7):
                px, qx = parts[ref]['x'] + (i - 3) * 2.54, ex + (i - 3) * 2.54
                box(px, parts[ref]['y'], TOP + 2.6, 2.4, 2.4, 14, 'black').name = f'Dupont {ref}.{i + 1}'
                box(qx, -16.5, 10.6, 2.4, 2.4, 9, 'black').name = f'Dupont Display {n}.{i + 1}'
                cable(px, parts[ref]['y'], qx, -16.5, TOP + 16, 19, cols[i], i)
    root = bpy.data.objects.new(board, None)
    bpy.context.collection.objects.link(root)
    for o in [o for o in bpy.data.objects if o not in before and o is not root]:
        o.parent = root
    return root


def bounds(root):
    pts = [o.matrix_world @ v.co for o in root.children_recursive if o.type == 'MESH' for v in o.data.vertices]
    return [(min(p[i] for p in pts), max(p[i] for p in pts)) for i in range(3)]


def studio(target, dist, elev, azim, lens=60, res=(1800, 1200), samples=96, ground=0.0):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        pr.compute_device_type = 'METAL'
        pr.get_devices()
        for d in pr.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e:                       # ohne Metal rechnet die CPU
        print('GPU nicht verfuegbar:', e)
    sc.cycles.samples, sc.cycles.use_denoising = samples, True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.82, 0.86, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.3
    sc.world = w
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, ground))
    bpy.context.object.data.materials.append(mat('Boden', (0.42, 0.55, 0.58), 0.7))
    tx, ty, tz = target
    e, a = math.radians(elev), math.radians(azim)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.collection.objects.link(cam)
    cam.data.lens, cam.data.clip_start = lens, 0.01
    cam.location = (tx + dist * math.cos(e) * math.sin(a), ty - dist * math.cos(e) * math.cos(a), tz + dist * math.sin(e))
    t = bpy.data.objects.new('ziel', None)
    t.location = target
    bpy.context.collection.objects.link(t)
    k = cam.constraints.new('TRACK_TO')
    k.target, k.track_axis, k.up_axis = t, 'TRACK_NEGATIVE_Z', 'UP_Y'
    sc.camera = cam
    for loc, size, power in (((-0.35, 0.25, 0.55), 0.35, 7), ((0.45, -0.25, 0.4), 0.5, 2.5), ((0.0, 0.5, 0.25), 0.4, 2)):
        l = bpy.data.lights.new('l', 'AREA')
        l.energy, l.size = power, size
        lo = bpy.data.objects.new('l', l)
        lo.location = (tx + loc[0], ty + loc[1], tz + loc[2])
        bpy.context.collection.objects.link(lo)
        c = lo.constraints.new('TRACK_TO')
        c.target, c.track_axis, c.up_axis = t, 'TRACK_NEGATIVE_Z', 'UP_Y'


def shoot(path, scale):
    bpy.context.scene.render.resolution_percentage = scale
    bpy.context.scene.render.filepath = path
    alt = os.path.getmtime(path) if os.path.exists(path) else 0
    bpy.ops.render.render(write_still=True)
    assert os.path.exists(path) and os.path.getmtime(path) > alt, f'kein Bild geschrieben (GPU-Speicher voll?): {path}'
    print('Render ->', path)


WHITE, INK = (0.78, 0.79, 0.78), (0.012, 0.014, 0.016)


def main(what, samples=96, scale=100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    if what != 'alle':
        root = load(what, WHITE, INK)
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action='DESELECT')
        for o in root.children_recursive:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f'{OUT}/{what}.glb', export_format='GLB', use_selection=True, export_apply=True,
                                  export_texcoords=False, export_animations=False)
        print(f'{what}.glb: {os.path.getsize(f"{OUT}/{what}.glb") // 1024} KB')
        b = bounds(root)
        size = max(b[0][1] - b[0][0], b[1][1] - b[1][0])
        studio(((b[0][0] + b[0][1]) / 2, (b[1][0] + b[1][1]) / 2, 0.004), size * 2.75, 48, 24, samples=samples, ground=b[2][0] - 0.0005)
        shoot(f'{ROOT}/{what}/fab/{what}-3d.png', scale)
        return
    mb, fp, ea = (load(n, WHITE, INK) for n in ('mainboard', 'frontpanel', 'eye-adapter'))
    mb.location, mb.rotation_euler = (-0.115, 0.045, 0.004), (0, 0, math.radians(8))
    # Frontpanel steht wie im Gehaeuse angewinkelt
    fp.location, fp.rotation_euler = (0.015, 0.060, 0.095), (math.radians(38), 0, math.radians(-10))
    ea.location, ea.rotation_euler = (-0.055, -0.115, 0.004), (0, 0, math.radians(4))
    bpy.context.view_layer.update()
    low = bounds(fp)[2][0]
    fp.location.z -= low
    bpy.context.view_layer.update()
    studio((0.008, -0.026, 0.02), 0.49, 38, 6, lens=52, res=(2000, 1250), samples=samples)
    shoot(f'{OUT}/alle.png', scale)


if __name__ == '__main__':                       # hardware/3d/gehaeuse.py importiert die Koerper von hier
    args = sys.argv[sys.argv.index('--') + 1:]
    main(args[0], *map(int, args[1:]))   # optional: Samples, Aufloesung in Prozent
