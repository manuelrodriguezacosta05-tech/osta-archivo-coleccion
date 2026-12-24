"""Copia de seguridad de las partidas, con fecha, fuera del repositorio. Se llama al abrir y cerrar el juego."""
import datetime
import tempfile
import json
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import SAVES, HOMES  # noqa: E402

DEST = Path.home() / 'OstaPartidas'
KEEP = 20
NAME = re.compile(r'\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d')  # sólo se borran carpetas creadas aquí


def content(folder):
    """Sólo las partidas: GameSettings.sav cambia cada vez que se abre el juego."""
    return {p.name: p.read_bytes() for p in folder.glob('Save*.sav')}


def copies(dest=DEST):
    return sorted(p for p in dest.glob('*') if p.is_dir() and NAME.fullmatch(p.name)) if dest.exists() else []


PROGRESS = ('OstaCheatMenu/config.json', 'OstaCheatMenu/diario.tsv',
            'OstaCheatMenu/tratos.tsv', 'OstaCheatMenu/mapas-visitas.lua', 'OstaAutoIdentify/config.json')


def progress(mods):
    return {name: (mods / name).read_bytes() for name in PROGRESS
            if mods and (mods / name).is_file()}


def backup(saves=SAVES, dest=DEST, keep=KEEP, now=None, wait=3, mods=None):
    """Verifica partidas y progreso antes de sustituir la copia más antigua."""
    if keep < 1:
        raise ValueError('Se necesita al menos una copia')
    if saves == SAVES and mods is None:
        from salud import installed
        game = installed()
        mods = game / 'ue4ss/Mods' if game else None
    dest.mkdir(parents=True, exist_ok=True)
    old = copies(dest)
    required = {name for name in HOMES if any((p / name).exists() for p in old)}
    if saves == SAVES:
        required.update(HOMES)
    for attempt in range(5):
        before, extra = content(saves), progress(mods)
        if not before or required.difference(before):
            raise RuntimeError(f'Guardado incompleto en {saves}. Se conservan las copias anteriores')
        previous = progress(old[-1] / 'Mods') if old else {}
        healthy = not previous.keys() - extra.keys()  # si algo falta o no se lee, se copia igual pero no se borra ninguna anterior
        if old and content(old[-1]) == before and extra == previous:
            return None
        try:
            if saves == SAVES:
                from read_save import parse_items
                for name in HOMES:
                    parse_items(before[name])
            for name, blob in extra.items():
                if name.endswith('.json'):
                    json.loads(blob.decode('utf-8-sig'))
        except Exception:
            healthy = False
        tmp = Path(tempfile.mkdtemp(dir=dest, prefix='copiando-'))
        try:
            for p in saves.iterdir():
                if p.is_file():
                    shutil.copy2(p, tmp)
            for name in extra:
                dst = tmp / 'Mods' / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(mods / name, dst)
            if content(tmp) == before == content(saves) and progress(tmp / 'Mods') == extra == progress(mods):
                stamp = now or datetime.datetime.now()
                new = dest / stamp.strftime('%Y-%m-%d_%H-%M-%S')
                while new.exists():
                    stamp += datetime.timedelta(seconds=1)
                    new = dest / stamp.strftime('%Y-%m-%d_%H-%M-%S')
                tmp.rename(new)
                for p in old[:max(0, len(old)+1-keep)] if healthy else []:
                    shutil.rmtree(p)
                return new
        finally:
            if tmp.exists():
                shutil.rmtree(tmp)
        time.sleep(wait)
    raise RuntimeError('La partida o los mods siguen cambiando')


if __name__ == '__main__':
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        s, out = Path(d) / 's', Path(d) / 'out'
        (s / 'BackupSaves').mkdir(parents=True)
        (s / 'BackupSaves/x.sav').write_bytes(b'x')
        day = lambda n: datetime.datetime(2026, 1, n)
        try:
            backup(s, out)
            raise SystemExit('debía avisar: sin partidas')
        except RuntimeError:
            assert not copies(out)
        (s / 'GameSettings.sav').write_bytes(b'a')
        (s / 'Save1Home.sav').write_bytes(b'1')
        first = backup(s, out, 3, day(1))
        assert sorted(p.name for p in first.iterdir()) == ['GameSettings.sav', 'Save1Home.sav']
        (s / 'GameSettings.sav').write_bytes(b'b')
        assert backup(s, out, 3, day(2)) is None
        (out / 'mia').mkdir()  # una carpeta del usuario no se toca
        for n in range(3, 7):
            (s / 'Save1Home.sav').write_bytes(bytes([n]))
            assert backup(s, out, 3, day(n))
        assert [p.name[8:10] for p in copies(out)] == ['04', '05', '06'] and (out / 'mia').exists()
        assert (copies(out)[-1] / 'Save1Home.sav').read_bytes() == b'\x06' and not (out / 'copiando.tmp').exists()
        mods = Path(d) / 'mods'
        (mods / 'OstaCheatMenu').mkdir(parents=True)
        (mods / PROGRESS[1]).write_bytes(b'd')
        assert backup(s, out, 3, day(7), mods=mods)
        (mods / PROGRESS[1]).unlink()  # falta el diario: se copia igual y no se borra nada
        assert backup(s, out, 3, day(8), mods=mods) and [p.name[8:10] for p in copies(out)] == ['05', '06', '07', '08']
    print('partidas: correcto')
