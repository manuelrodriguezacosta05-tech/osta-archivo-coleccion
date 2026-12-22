"""Emisoras de la radio del juego: cada carpeta de %USERPROFILE%/OstaRadio es una emisora.

El juego solo abre WAV, M4A y WMA: MP3 y FLAC se convierten una vez con el propio Windows. Las canciones originales no se tocan;
las convertidas y la lista van a OstaRadio/.lista.
"""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import PIPE  # noqa: E402

CARPETA = Path(os.environ.get('OSTA_RADIO') or Path.home() / 'OstaRadio')
DIRECTOS, CONVERTIR = {'.wav', '.m4a', '.wma'}, {'.mp3', '.flac'}
LEEME = '''Cada carpeta de aquí es una emisora de la radio VEF 202 de tu casa en Osta.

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


if __name__ == '__main__':
    preparar()
