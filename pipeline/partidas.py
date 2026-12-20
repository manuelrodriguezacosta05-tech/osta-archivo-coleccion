"""Copia de seguridad de las partidas, con fecha, fuera del repositorio. Se llama al abrir y cerrar el juego."""
import datetime
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import SAVES  # noqa: E402

DEST = Path.home() / 'OstaPartidas'
KEEP = 20
NAME = re.compile(r'\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d')  # sólo se borran carpetas creadas aquí


def content(folder):
    """Sólo las partidas: GameSettings.sav cambia cada vez que se abre el juego."""
    return {p.name: p.read_bytes() for p in folder.glob('Save*.sav')}


def copies(dest=DEST):
    return sorted(p for p in dest.glob('*') if p.is_dir() and NAME.fullmatch(p.name)) if dest.exists() else []


def backup(saves=SAVES, dest=DEST, keep=KEEP, now=None, wait=3):
    """Devuelve la carpeta nueva, o None si la última copia ya es igual."""
    tmp = dest / 'copiando.tmp'
    for _ in range(5):
        before = content(saves)
        if not before:
            raise RuntimeError(f'No hay partidas en {saves}')
        old = copies(dest)
        if old and content(old[-1]) == before:
            return None
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        for p in saves.iterdir():
            if p.is_file():
                shutil.copy2(p, tmp)
        if content(tmp) == before == content(saves):
            break
        time.sleep(wait)  # el juego estaba guardando
    else:
        raise RuntimeError('Las partidas no dejan de cambiar')
    new = tmp.rename(dest / (now or datetime.datetime.now()).strftime('%Y-%m-%d_%H-%M-%S'))
    for p in copies(dest)[:-keep]:
        shutil.rmtree(p)
    return new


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
    print('partidas: correcto')
