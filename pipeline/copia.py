"""La copia modificada del juego, aparte de la original de Steam.

  python pipeline/copia.py             qué versión tiene cada una
  python pipeline/copia.py --pasar     trae a la copia la versión que tiene Steam (guarda la anterior al lado)

La ruta de la copia va en .work/config.json ("copia"). Las dos usan la misma carpeta de partidas. Una versión nueva de Steam
no se pasa sola: se avisa, se prueban los mods con ella y se decide.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import game_build, game_running, mod_copy, steam_game  # noqa: E402

WIN64 = Path('Osta/Binaries/Win64')
MODS = WIN64 / 'ue4ss/Mods'
# Lo que escriben los mods al jugar: la versión más reciente vale para las dos carpetas.
STATE = ('OstaCheatMenu/config.json', 'OstaAutoIdentify/config.json', 'OstaCheatMenu/diario.tsv', 'OstaCheatMenu/cuentas.tsv',
         'OstaCheatMenu/tratos.tsv', 'OstaCheatMenu/mapas-visitas.lua')


def build():
    """Versión del juego que lleva la copia, o None."""
    c = mod_copy()
    try:
        return json.loads((c / 'copia.json').read_text(encoding='utf-8'))['build']
    except (OSError, ValueError, KeyError, TypeError):
        return None


def match(a, b, log=print):
    """Iguala los ficheros de estado de dos carpetas de mods: gana el más reciente. Del que se pisa queda un .antes."""
    done = []
    if not (a / 'OstaCheatMenu').is_dir() or not (b / 'OstaCheatMenu').is_dir():
        return done
    for name in STATE:
        x, y = a / name, b / name
        if not x.exists() and not y.exists():
            continue
        if x.exists() and y.exists() and x.read_bytes() == y.read_bytes():
            continue
        new, old = (x, y) if not y.exists() or x.exists() and x.stat().st_mtime > y.stat().st_mtime else (y, x)
        if old.exists():
            shutil.copy2(old, old.with_name(old.name + '.antes'))
        shutil.copy2(new, old)
        done.append(name)
    if done:
        log('Copia y original igualadas: ' + ', '.join(done))
    return done


def level(log=print):
    """Por si se juega en la de Steam mientras aún tiene los mods."""
    c, s = mod_copy(), steam_game()
    return match(c / MODS, s / MODS, log) if c and s and not game_running() else []


def mirror(source, dest, *extra):
    rc = subprocess.run(['robocopy', str(source), str(dest), '/MIR', '/R:2', '/W:2', '/NFL', '/NDL', '/NJH', '/NJS', '/NP', *extra],
                        capture_output=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).returncode
    if rc >= 8:  # robocopy: 0-7 es éxito
        raise RuntimeError(f'robocopy falló (código {rc})')


def bring(log=print):
    c, s = mod_copy(), steam_game()
    if not c or not s:
        raise RuntimeError('Falta la copia o el juego de Steam')
    a, b = c.resolve(), s.resolve()
    if a == b or a in b.parents or b in a.parents:
        raise RuntimeError('La copia y la original no pueden ser la misma carpeta')
    if game_running():
        raise RuntimeError('Cierra Osta primero')
    before = c.with_name(c.name + ' (anterior)')
    mirror(c, before)
    mirror(s, c, '/XD', 'ue4ss', '/XF', 'dwmapi.dll', 'copia.json')
    (c / 'copia.json').write_text(json.dumps({'build': game_build()}), encoding='utf-8')
    log(f'La copia ya tiene la versión {game_build()}. La anterior está en {before}')


def selftest():
    import os
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        a, b = Path(t, 'a'), Path(t, 'b')
        for d in (a, b):
            (d / 'OstaCheatMenu').mkdir(parents=True)
        x, y = a / STATE[2], b / STATE[2]
        x.write_text('viejo')
        y.write_text('nuevo')
        os.utime(x, (1, 1))
        assert match(a, b, lambda _: None) == [STATE[2]]
        assert x.read_text() == 'nuevo' and x.with_name('diario.tsv.antes').read_text() == 'viejo'
        assert match(a, b, lambda _: None) == []


if __name__ == '__main__':
    selftest()
    if '--pasar' in sys.argv:
        bring()
    print('copia:', mod_copy(), build(), '| Steam:', steam_game(), game_build())
