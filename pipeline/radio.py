"""Emisoras de la radio del juego: las de verdad de cada país, en directo, y las propias (cada carpeta de %USERPROFILE%/OstaRadio es una).

El juego solo abre WAV, M4A y WMA: MP3 y FLAC se convierten una vez con el propio Windows. Las canciones originales no se tocan;
las convertidas y la lista van a OstaRadio/.lista.
De las de verdad solo se guarda la dirección: una vez al día se comprueba que contestan y, si alguna ha cambiado, se busca la nueva en el
directorio abierto radio-browser.info por su nombre y su país.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import PIPE  # noqa: E402

CARPETA = Path(os.environ.get('OSTA_RADIO') or Path.home() / 'OstaRadio')
DIRECTOS, CONVERTIR = {'.wav', '.m4a', '.wma'}, {'.mp3', '.flac'}
LEEME = '''Cada carpeta de aquí es una emisora más de las radios de Osta: la VEF 202 y las de los coches.
Salen detrás de las emisoras de verdad de cada país.

- Crea una carpeta con el nombre de la emisora y mete dentro las canciones.
- Sirven MP3, M4A, FLAC, WAV y WMA. OGG no.
- Se preparan solas la próxima vez que abras el juego.
- En el juego, mira a la radio y pulsa F para encenderla o apagarla; las flechas cambian la emisora y el volumen.

La carpeta .lista la rehace el actualizador: no guardes nada ahí.
'''


def lua(s):
    return '"' + ''.join('\\' + c if c in '"\\' else ' ' if c < ' ' else c for c in str(s)) + '"'


def preparar(carpeta=CARPETA, log=print):
    lista = carpeta / '.lista'
    (carpeta / 'Mi música').mkdir(parents=True, exist_ok=True)
    lista.mkdir(exist_ok=True)
    if not (carpeta / 'LÉEME.txt').exists():
        (carpeta / 'LÉEME.txt').write_text(LEEME, encoding='utf-8')
    known = {}
    if (lista / 'duraciones.tsv').exists():
        for row in (lista / 'duraciones.tsv').read_text(encoding='utf-8').splitlines():
            key, seconds = row.split('\t')
            known[key] = int(seconds)
    stations, todo = [], []
    for d in sorted((x for x in carpeta.iterdir() if x.is_dir() and not x.name.startswith('.')), key=lambda x: x.name.casefold()):
        songs = []
        for f in sorted(d.rglob('*'), key=lambda x: str(x).casefold()):
            ext = f.suffix.lower()
            if not f.is_file() or ext not in DIRECTOS | CONVERTIR:
                continue
            st = f.stat()
            key = hashlib.sha1(f'{f.relative_to(carpeta)}|{st.st_size}|{int(st.st_mtime)}'.encode()).hexdigest()[:16]
            out = lista / f'{key}.m4a' if ext in CONVERTIR else f
            songs.append((key, f, out))
            if key not in known or not out.exists():
                todo.append((key, f, out if ext in CONVERTIR else None))
        stations.append((d.name, songs))
    if todo:
        ask, answer = lista / 'pedido.txt', lista / 'respuesta.txt'
        answer.unlink(missing_ok=True)
        ask.write_text(''.join(f'{f}\t{out or ""}\n' for _, f, out in todo), encoding='utf-8')
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(PIPE / 'radio.ps1'), str(ask), str(answer)],
                       capture_output=True, timeout=1800, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        got = dict(reversed(r.split('\t', 1)) for r in answer.read_text(encoding='utf-8-sig').splitlines()) if answer.exists() else {}
        for key, f, _ in todo:
            known[key] = int(got.get(str(f), 0))
            if not known[key]:
                log(f'Radio: Windows no sabe leer «{f.name}».')
        ask.unlink(missing_ok=True)
        answer.unlink(missing_ok=True)
    used = {key for _, songs in stations for key, _, _ in songs}
    for old in lista.glob('*.m4a'):  # solo convertidas nuestras cuyo original ya no está
        if len(old.stem) == 16 and old.stem not in used:
            old.unlink()
    (lista / 'duraciones.tsv').write_text(''.join(f'{k}\t{v}\n' for k, v in sorted(known.items()) if k in used), encoding='utf-8')
    rows = [(n, [(o, known[k], f.stem) for k, f, o in songs if known.get(k, 0) > 1]) for n, songs in stations]
    rows = [r for r in rows if r[1]]
    text = 'return {\n' + ''.join('{n=%s,t={%s}},\n' % (lua(n), ','.join('{f=%s,s=%d,n=%s}' % (lua(o), s, lua(t)) for o, s, t in songs)) for n, songs in rows) + '}\n'
    if not (lista / 'lista.lua').exists() or (lista / 'lista.lua').read_text(encoding='utf-8') != text:
        tmp = lista / 'lista.tmp'
        tmp.write_text(text, encoding='utf-8')
        tmp.replace(lista / 'lista.lua')
        log('Radio: ' + ', '.join(f'{n} ({len(s)})' for n, s in rows))
    return rows


PAIS = {'Estonia': 'EE', 'Francia': 'FR', 'Balcanes': 'BA', 'Afganistan': 'AF'}
UA = {'User-Agent': 'Mozilla/5.0'}


def contesta(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=8) as f:
            return (f.headers.get('content-type') or '').startswith('audio') and len(f.read(2000)) > 0
    except urllib.error.HTTPError as e:
        return e.code == 401  # zeno.fm solo deja pasar a reproductores: está viva
    except Exception:
        return False


def otra(nombre, pais):
    """La dirección actual de una emisora que ha cambiado, o None. Solo MP3 y AAC: el motor del juego no abre HLS ni OGG."""
    q = urllib.parse.urlencode({'name': max((w for w in nombre.split() if w not in ('Radio', 'Raadio')), key=len), 'countrycode': PAIS[pais], 'hidebroken': 'true', 'order': 'clickcount', 'reverse': 'true', 'limit': 40})
    try:
        with urllib.request.urlopen(urllib.request.Request('https://de1.api.radio-browser.info/json/stations/search?' + q, headers=UA), timeout=12) as f:
            found = json.load(f)
    except Exception:
        return None
    def junto(t):
        return re.sub(r'\W', '', t).casefold()
    # «Radio - Livno» y «ERR Raadio 2» valen; «NRJ DnB» por NRJ, no
    found = sorted((x for x in found if junto(x['name']).endswith(junto(nombre)) and len(junto(x['name'])) - len(junto(nombre)) <= 3), key=lambda x: len(junto(x['name'])))
    return next((x['url_resolved'] for x in found if not x['hls'] and x['codec'] in ('MP3', 'AAC', 'AAC+')
                 and re.fullmatch(r'https?://[^\s"\'\\\\]+', x['url_resolved']) and contesta(x['url_resolved'])), None)


def directo(fuente, carpeta=CARPETA, log=print, cada=86400):
    """Copia emisoras.lua del mod a .lista/directo.lua con las direcciones que hoy contestan. Sin internet no cambia nada."""
    dest = carpeta / '.lista/directo.lua'
    if not fuente.exists() or dest.exists() and time.time() - dest.stat().st_mtime < cada and dest.stat().st_mtime > fuente.stat().st_mtime:
        return None
    text, pais, rows = fuente.read_text(encoding='utf-8'), None, []
    for line in text.splitlines():
        if m := re.match(r'(\w+)=\{$', line):
            pais = m[1]
        elif m := re.match(r"\{n='([^']+)'.*u=\{(.+)\}\},$", line):
            rows.append((line, m[1], pais, re.findall(r"'([^']+)'", m[2])))
    with ThreadPoolExecutor(8) as x:
        ok = list(x.map(lambda r: [u for u in r[3] if contesta(u)], rows))
    if not any(ok):
        return None
    changed = []
    for (line, name, country, urls), alive in zip(rows, ok):
        if not alive and (new := otra(name, country)):
            text = text.replace(line, line.replace("u={'", f"u={{'{new}','", 1))
            changed.append(name)
        elif alive and alive[0] != urls[0]:
            order = alive + [u for u in urls if u not in alive]
            text = text.replace(line, re.sub(r'u=\{.+\}\},$', lambda _: 'u={' + ','.join(f"'{u}'" for u in order) + '}},', line))
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix('.tmp')
    tmp.write_text(text, encoding='utf-8')
    tmp.replace(dest)
    dead = [r[1] for r, a in zip(rows, ok) if not a and r[1] not in changed]
    if changed or dead:
        log('Radio en directo: ' + '; '.join(p for p in (changed and 'dirección nueva de ' + ', '.join(changed), dead and 'hoy no contestan ' + ', '.join(dead)) if p))
    return changed, dead


if __name__ == '__main__':
    preparar()
