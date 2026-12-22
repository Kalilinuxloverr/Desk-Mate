#!/usr/bin/env python3
"""Packt ansicht/index.html samt Modellen, Bildern, Schrift und three.js in eine Datei:
hardware/3d/Desk-Mate-Platinen.html (Doppelklick genuegt, laeuft offline).
Vorher die GLBs mit ../kicad/gen/render3d.py und gehaeuse.py erzeugen. Braucht beim Bauen Internet."""
import base64, gzip, pathlib, re, subprocess

HIER = pathlib.Path(__file__).parent
A = HIER / 'ansicht'
UA = 'Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/130 Safari/537.36'  # sonst liefert Google TTF statt WOFF2
b64 = lambda b: base64.b64encode(b).decode()
# curl statt urllib: das Python von python.org kennt die macOS-Zertifikate nicht
get = lambda u: subprocess.run(['curl', '-sSfL', '-A', UA, u], check=True, capture_output=True).stdout


def ersetze(s, alt, neu):
    assert s.count(alt) == 1, f'{s.count(alt)}x gefunden: {alt[:70]}'
    return s.replace(alt, neu)


s = (A / 'index.html').read_text()
s = re.sub(r'<meta name="claude:search".*?>\n?', '', s, flags=re.S)

link = re.search(r'<link rel="stylesheet" href="(https://fonts[^"]+)">', s)
css = ''.join(re.findall(r'/\* latin \*/\s*(@font-face \{.*?\})', get(link[1]).decode(), re.S))
css = re.sub(r'url\((https:[^)]+)\)', lambda m: f'url(data:font/woff2;base64,{b64(get(m[1]))})', css)
assert css.count('data:font') == 3
s = s.replace(link[0], f'<style>{css}</style>')

s = ersetze(s, '<img id="poster" src="gehaeuse.jpg" alt="">', '<img id="poster" alt="">')
s = re.sub(r'<img src="([\w-]+)\.jpg"', lambda m: f'<img data-b="{m[1]}" src="data:image/jpeg;base64,{b64((A / (m[1] + ".jpg")).read_bytes())}"', s)
s = ersetze(s, "$('#poster').src=n+'.jpg'", "$('#poster').src=$(`[data-b=\"${n}\"]`).src")

start = s.index("new Promise((ok,no)=>L.load(n+'.glb'")
ende = s.index('.then(g=>g.scene)', start)
s = s[:start] + "modell(n).then(b=>L.parseAsync(b,''))" + s[ende:]
glb = ''.join(f'<script type="text/plain" id="glb-{n}">{b64(gzip.compress((A / (n + ".glb")).read_bytes(), 9, mtime=0))}</script>\n'
              for n in ('gehaeuse', 'mainboard', 'frontpanel', 'eye-adapter'))
glb += """<script>
const modell=n=>new Response(new Blob([Uint8Array.from(atob(document.getElementById('glb-'+n).textContent),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
</script>
"""


def js(m):
    code = get(m[1]).decode()
    assert '</script' not in code
    return f'<script>{code}</script>'


s = re.sub(r'<script src="(https://[^"]+)"></script>', js, s)
i = s.index('<script>')
s = s[:i] + glb + s[i:]

rest = re.findall(r'(?:src|href)="(?!data:|https://www\.(?:reichelt|amazon)|#)[^"$]+"', re.sub(r'<script.*?</script>', '', s, flags=re.S))
assert not rest, rest
ziel = HIER / 'Desk-Mate-Platinen.html'
ziel.write_text(s)
print(ziel, f'{ziel.stat().st_size / 1e6:.1f} MB')
