"""Actualizador: guardados -> datos -> GitHub Pages.

Uso:
  python pipeline/update.py --reason "al cerrar el juego" [--sync] [--no-push] [--force] [--accept-build]

--sync      Antes de nada alinea el clon con origin/main (sólo en el clon del actualizador).
--no-push   Genera los datos pero no hace commit ni push.
--force     Regenera aunque los guardados no hayan cambiado.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import DATA, DOCS, REPO, WORK, mods_dir  # noqa: E402
import copia  # noqa: E402
import partidas  # noqa: E402
import radio  # noqa: E402
import salud  # noqa: E402
import sync  # noqa: E402

LOG = WORK / 'logs' / 'actualizador.log'


def log(msg):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    if LOG.exists() and LOG.stat().st_size > 1_000_000:
        LOG.replace(LOG.with_suffix('.old.log'))
    line = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S') + '  ' + msg
    with LOG.open('a', encoding='utf-8') as f:
        f.write(line + '\n')
    try:
        print(line, flush=True)
    except Exception:
        pass


def git(*args, check=True):
    p = subprocess.run(['git', *args], cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace',
                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if check and p.returncode:
        raise RuntimeError('git ' + ' '.join(args) + ' -> ' + (p.stderr or p.stdout).strip())
    return p


def align_with_remote():
    """En el clon dedicado no trabaja nadie: si algo quedó a medias se guarda en refs/osta/pendiente y se sigue.
    En cualquier otra carpeta, lo que haya sin publicar es de alguien y no se toca."""
    git('fetch', '--quiet', 'origin')
    if git('branch', '--show-current').stdout.strip() != 'main':
        raise RuntimeError('El actualizador solo trabaja sobre main')
    if (WORK / 'config.json').is_file():
        ahead = git('merge-base', '--is-ancestor', 'HEAD', 'origin/main', check=False).returncode
        if ahead or git('status', '--porcelain', '--untracked-files=no').stdout.strip():
            git('update-ref', '--create-reflog', 'refs/osta/pendiente', git('stash', 'create').stdout.strip() or 'HEAD')
            log('Quedó una actualización a medias: guardada en refs/osta/pendiente, se rehace sobre lo publicado.')
        git('reset', '--quiet', '--hard', 'origin/main')
        return
    if git('diff', '--cached', '--quiet', check=False).returncode:
        raise RuntimeError('Hay cambios preparados por el usuario')
    if git('status', '--porcelain', '--', 'docs', 'pipeline/data').stdout.strip():
        raise RuntimeError('Cambios locales en la web o los datos. Se conservan sin publicar')
    if git('merge-base', '--is-ancestor', 'HEAD', 'origin/main', check=False).returncode:
        raise RuntimeError('El clon tiene commits locales. Se conservan sin publicar')
    git('merge', '--quiet', '--ff-only', 'origin/main')


class Lock:
    def __init__(self, path):
        self.path = path

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(120):
            try:
                self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(self.fd, str(os.getpid()).encode())
                return self
            except FileExistsError:
                if time.time() - self.path.stat().st_mtime > 900:  # bloqueo huérfano
                    self.path.unlink(missing_ok=True)
                    continue
                time.sleep(5)
        raise RuntimeError('Otra actualización sigue en curso.')

    def __exit__(self, *exc):
        os.close(self.fd)
        self.path.unlink(missing_ok=True)


def run_once(reason, do_sync, push, force, accept_build):
    if do_sync:
        align_with_remote()
    found, expected = sync.current_build_status()
    published = json.loads((DOCS / 'data.json').read_text(encoding='utf-8'))
    # Una versión nueva del juego se adopta sola, sin congelar la web: con el juego cerrado se actualiza la
    # copia aislada y se vuelven a identificar todas las piezas; lo que no cuadre queda como duda.
    # Sólo hacia delante: si este PC aún tiene una versión anterior (Steam no actualizó), no se retrocede.
    newer = bool(found and expected and int(found) > int(expected))
    new_build, manual, retry = newer and sync.native.available(), force, False
    if found and expected and int(found) < int(expected):
        raise sync.SyncError(f'Este PC tiene la build {found}, anterior a la publicada ({expected}); actualiza Osta en Steam.')
    if newer and not new_build:
        log(f'La build {found} se comprobará en el PC que tiene la copia de pruebas; aquí se publica con lo ya comprobado.')
    if new_build:
        log(f'El juego ha cambiado de la build {expected} a la {found}.')
        if sync.game_running():
            log('Se adaptará a la versión nueva al cerrar el juego.')
            return 'sin cambios'
        sync.native.refresh_runtime(log=log)
        retry = True
    if accept_build and found and found != expected:
        meta = sync.load('snapshot-meta.json')
        meta['build'] = found
        sync.dump(DATA / 'snapshot-meta.json', meta)
        log(f'Build {found} aceptada a mano.')
    items, hashes, dates = sync.read_saves(log=log)
    previous_hashes = sync.load('save-hashes.json') if (DATA / 'save-hashes.json').exists() else {}
    meta = published['meta']
    for filename, (house, _) in sync.HOMES.items():
        if hashes.get(filename) == previous_hashes.get(filename):
            continue
        last = meta.get('snapshot_times', {}).get(house)
        if last:
            stale = datetime.datetime.fromisoformat(dates[house]) < datetime.datetime.fromisoformat(last)
        else:
            stale = dates[house][:10] < meta.get('snapshot_dates', {}).get(house, '')
        if stale and not manual:
            raise sync.SyncError(f'{house} tiene una partida anterior a la publicada. Si la has restaurado a propósito, usa --force')
    if sync.native.available() and not sync.game_running() and (
            sync.load('snapshot-meta.json').get('plans_pending') or
            sync.load('plan-evaluations.json').get('build') != expected):
        retry = True
    if hashes == previous_hashes and not (force or retry) and sync.visits() == sync.load('diario.json'):
        log(f'Sin cambios en los guardados ({reason}).')
        return 'sin cambios'
    payload, files = sync.generate(items, dates, reason, log=log, recheck=new_build)
    if sync.publish_key(payload) == sync.publish_key(published) and not force and 'plan-links.json' not in files and all(
            files['snapshot-meta.json'].get(k) == sync.load('snapshot-meta.json').get(k) for k in ('build', 'plans_pending')):
        log(f'Los guardados cambiaron pero los datos de la colección son idénticos (hash {payload["meta"]["dataset_hash"]}); no se publica.')
        return 'sin cambios'
    sync.write_outputs(payload, files, hashes)
    m = payload['meta']
    log(f'Datos nuevos: {m["inventory_count"]} objetos, hash {m["dataset_hash"]}, dudas {len(m["doubts"])}.')
    return commit_and_push(f'Colección actualizada {reason} · {m["inventory_count"]} objetos · {m["dataset_hash"]}', push)


def commit_and_push(message, push):
    if not push:
        log('Generado sin publicar (--no-push).')
        return 'generado'
    if git('diff', '--cached', '--quiet', check=False).returncode:
        raise RuntimeError('Se han encontrado cambios preparados por el usuario')
    git('add', '--', 'docs/index.html', 'docs/data.json', 'docs/objetivos-coleccion.csv', 'pipeline/data')
    if not git('diff', '--cached', '--quiet', check=False).returncode:
        log('Nada que publicar.')
        return 'sin cambios'
    parent = git('rev-parse', 'HEAD').stdout.strip()
    git('commit', '--quiet', '-m', message)
    pending = git('rev-parse', 'HEAD').stdout.strip()
    p = git('push', '--quiet', 'origin', 'HEAD:main', check=False)
    if p.returncode:
        # Solo deshacer nuestro commit recién creado y preservar su contenido en una referencia.
        git('update-ref', 'refs/osta/pendiente', pending)
        if git('rev-parse', 'HEAD').stdout.strip() != pending:
            raise RuntimeError('El clon cambió durante la publicación')
        git('reset', '--keep', parent)
        raise PushConflict(p.stderr.strip())
    log('Publicado en origin/main: ' + message)
    return 'publicado'


class PushConflict(Exception):
    pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reason', default='actualización manual')
    ap.add_argument('--sync', action='store_true')
    ap.add_argument('--no-push', action='store_true')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--accept-build', action='store_true')
    ap.add_argument('--locked', action='store_true', help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.locked:
        if not (WORK / 'update.lock').exists() or (WORK / 'update.lock').read_text() != str(os.getppid()):
            raise RuntimeError('Bloqueo de actualización no válido')
        return run_locked(a)
    try:
        copia.level(log=log)
    except Exception as e:
        log(f'AVISO: no se pudieron igualar la copia y la original: {e!r}')
    try:  # lo primero, para que haya copia aunque no haya internet; si falla, la web se actualiza igual
        with Lock(WORK / 'partidas.lock'):
            copy = partidas.backup()
        if copy:
            log(f'Copia de las partidas guardada en {copy}')
    except Exception as e:
        log(f'AVISO: no se pudo copiar las partidas: {e!r}')
    try:
        radio.preparar(log=log)
        if mods := mods_dir():
            radio.directo(mods / 'OstaCheatMenu/Scripts/emisoras.lua', log=log)
    except Exception as e:
        log(f'AVISO: no se pudo preparar la radio: {e!r}')
    with Lock(WORK / 'update.lock'):
        if a.sync:
            if not (WORK / 'config.json').is_file():
                log('Se necesita el clon dedicado del actualizador para sincronizar')
                return 5
            try:
                align_with_remote()
            except Exception as e:
                log('No se pudo sincronizar con GitHub: ' + str(e))
                return 5
            argv = [x for x in sys.argv[1:] if x != '--sync']
            return subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).resolve()), '--locked', *argv],
                                  creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).returncode
        return run_locked(a)


def run_locked(a):
    code = publish(a)
    try:
        salud.check(log=log)
    except Exception as e:
        log(f'AVISO: no se pudieron probar los mods: {e!r}')
    return code


def publish(a):
    for attempt in (1, 2, 3):
        try:
            result = run_once(a.reason, a.sync, not a.no_push, a.force, a.accept_build)
            return 0 if result else 1
        except PushConflict as e:
            # El otro PC publicó a la vez: se descarta lo local y se regenera sobre lo último.
            log(f'Push rechazado ({e}); reintentando sobre la versión remota.')
            a.sync = True
        except sync.SyncError as e:
            log('No se publica: ' + str(e))
            return 2
        except Exception as e:
            log('ERROR: ' + repr(e))
            return 3
    return 4


if __name__ == '__main__':
    sys.exit(main())
