"""Comprobación nativa OPCIONAL de clases y montajes nuevos.

Usa una copia aislada del juego con UE4SS (nunca la instalación del jugador ni su
partida). Si la copia no existe en este PC, no se hace nada y las combinaciones
nuevas quedan como duda. Port de collection-autosync/native.py.
"""
import json
import os
import re
import subprocess
import time
from pathlib import Path

from config import NATIVE_RUNTIME, PIPE, RETOC, game_manifest

LUA = PIPE / 'native'


def available():
    return (NATIVE_RUNTIME / 'Osta-Win64-Shipping.exe').exists() and \
        (NATIVE_RUNTIME / 'ue4ss/Mods/OstaAutoIdentify/Scripts/main.lua').exists()


def _run(stage: Path, kind: str, expected, log):
    main = NATIVE_RUNTIME / 'ue4ss/Mods/OstaAutoIdentify/Scripts/main.lua'
    original = main.read_bytes()
    (stage / (kind + '-main.before.lua')).write_bytes(original)
    source = (LUA / (kind + '.lua')).read_text(encoding='utf-8').replace('__BASE__', stage.as_posix() + '/')
    out = stage / {'classes': 'classes.json', 'evaluate': 'evaluations.json', 'universe': 'universe.json'}[kind]
    proc = None
    try:
        main.write_text(source, encoding='utf-8')
        with (stage / (kind + '-stdout.log')).open('w') as so, (stage / (kind + '-stderr.log')).open('w') as se:
            proc = subprocess.Popen([str(NATIVE_RUNTIME / 'Osta-Win64-Shipping.exe'), '-nullrhi', '-nosound', '-unattended',
                                     '-windowed', '-ResX=640', '-ResY=360', '-UserDir=' + str(stage / 'native-profile')],
                                    cwd=NATIVE_RUNTIME, stdout=so, stderr=se, env=dict(os.environ, OSTA_SIN_TRADUCIR='1'),  # el catálogo se lee con los nombres del juego
                                    creationflags=subprocess.CREATE_NO_WINDOW)
            deadline = time.monotonic() + (900 if kind == 'universe' else 150)
            while time.monotonic() < deadline:
                try:
                    v = json.loads(out.read_text(encoding='utf-8'))
                    if kind == 'universe':
                        if v['processed'] >= v['total']:
                            return v
                        if proc.poll() is not None:
                            raise RuntimeError('Exportación interrumpida')
                        time.sleep(.4)
                        continue
                    results = v if kind == 'classes' else v['results']
                    if all(str(k) in results for k in expected):
                        return v
                except (OSError, ValueError, KeyError):
                    pass
                if proc.poll() is not None:
                    raise RuntimeError('el runtime aislado terminó antes de completar ' + kind)
                time.sleep(.4)
            raise RuntimeError('tiempo agotado en ' + kind)
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()
        main.write_bytes(original)


def refresh_runtime(log=print):
    """Tras una actualización, copia la instalación nueva del juego al runtime aislado sin tocar su UE4SS."""
    m = game_manifest()
    hit = m and re.search(r'"installdir"\s+"([^"]+)"', m.read_text(encoding='utf-8', errors='replace'))
    if not hit:
        raise RuntimeError('no se encontró la instalación del juego')
    game, root = m.parent / 'common' / hit.group(1), NATIVE_RUNTIME.parents[2]
    if root.resolve() == game.resolve() or root.resolve() in game.resolve().parents or game.resolve() in root.resolve().parents or not available():
        raise RuntimeError('El destino no es una copia independiente de Osta')
    log(f'Actualizando la copia aislada del juego desde {game}')
    rc = subprocess.run(['robocopy', str(game), str(root), '/MIR', '/XD', 'ue4ss', '/XF', 'dwmapi.dll',
                         '/R:2', '/W:2', '/NFL', '/NDL', '/NJH', '/NJS', '/NP'],
                        capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW).returncode
    if rc >= 8:  # robocopy: 0-7 es éxito
        raise RuntimeError(f'robocopy falló (código {rc})')


def resolve(stage: Path, items, classes, evaluations, log=print, recheck=False):
    """Completa `classes` y `evaluations` in situ. Devuelve True si se ejecutó algo.
    recheck: tras una versión nueva del juego, vuelve a identificar todas las clases usadas y descarta
    los montajes guardados de las que hayan cambiado de significado."""
    stage.mkdir(parents=True, exist_ok=True)
    ran = False
    old = {}
    if recheck:
        used = {str(i) for r in items for i in [r['ID'], *r['AttachedParts']]}
        old = {k: classes.pop(k) for k in list(classes) if k in used}
    ids = sorted({i for r in items for i in [r['ID'], *r['AttachedParts']] if str(i) not in classes})
    if ids:
        log(f'Comprobación nativa: {len(ids)} clases nuevas')
        (stage / 'ids.lua').write_text('return {' + ','.join(map(str, ids)) + '}', encoding='utf-8')
        try:
            classes.update(_run(stage, 'classes', ids, log))
        except Exception:
            classes.update(old)  # sin comprobación: se conserva el catálogo anterior
            raise
        ran = True
    changed = {k for k, c in old.items() if classes.get(k, {}).get('path') != c['path']}
    for k, c in old.items():
        classes.setdefault(k, c)
    if changed:
        log(f'Versión nueva: {len(changed)} clases cambiaron; se vuelven a comprobar sus montajes')
        for key in [k for k in evaluations['results'] if changed & set(k.replace(':', ',').split(','))]:
            del evaluations['results'][key]
    jobs = {}
    for r in items:
        c = classes.get(str(r['ID']))
        if not c:
            continue
        cat = c['path'].split('/Items/')[-1].split('/')[0]
        if c['is_part'] or cat not in ('Receivers', 'Helmets', 'UXO', 'Misc'):
            continue
        key = str(r['ID']) + ':' + ','.join(map(str, sorted(r['AttachedParts'])))
        if key not in evaluations['results']:
            jobs[key] = {'key': key, 'ID': r['ID'], 'parts': r['AttachedParts']}
    if jobs:
        log(f'Comprobación nativa: {len(jobs)} montajes nuevos')
        lines = ['return {']
        for j in jobs.values():
            lines.append('{key=' + json.dumps(j['key']) + ',ID=' + str(j['ID']) + ',parts={' + ','.join(map(str, j['parts'])) + '}},')
        (stage / 'jobs.lua').write_text('\n'.join(lines + ['}']), encoding='utf-8')
        checks = _run(stage, 'evaluate', jobs, log)
        for k in ('results', 'templates'):
            evaluations[k].update(checks[k])
        ran = True
    return ran


def verify_plans(stage, keys):
    """Prueba el montaje por la API del juego sin imponer el resultado."""
    stage.mkdir(parents=True, exist_ok=True)
    jobs = []
    for key in sorted(keys):
        base, _, parts = key.partition(':')
        part_ids = ','.join(str(int(x)) for x in parts.split(',') if x)
        jobs.append('{strict=true,key=' + json.dumps(key) + ',ID=' + str(int(base)) +
                    ',parts={' + part_ids + '}},')
    (stage / 'jobs.lua').write_text('return {\n' + '\n'.join(jobs) + '\n}', encoding='utf-8')
    (stage / 'evaluations.json').unlink(missing_ok=True)
    return _run(stage, 'evaluate', keys, print)['results']


def item_ids():
    """Lista de objetos (/Game/Items) de la versión instalada, leída del índice de sus paquetes."""
    utoc = NATIVE_RUNTIME.parents[2] / 'Osta/Content/Paks/Osta-Windows.utoc'
    out = subprocess.run([str(RETOC), 'list', '--path', str(utoc)], capture_output=True, text=True,
                         errors='replace', creationflags=subprocess.CREATE_NO_WINDOW, check=True).stdout
    return sorted(set(re.findall(r'Osta/Content/Items/(\S+?)\.uasset', out)))


def dig_maps():
    """Mapas con objetos enterrados: los que llevan dentro el generador BuriedItemSpawner. No hace falta cargarlos."""
    utoc = str(NATIVE_RUNTIME.parents[2] / 'Osta/Content/Paks/Osta-Windows.utoc')

    def retoc(*args):
        return subprocess.run([str(RETOC), *args], capture_output=True, check=True,
                              creationflags=subprocess.CREATE_NO_WINDOW).stdout
    maps = re.findall(r'(\S+)\s+ExportBundleData\s+\S*/Osta/Content/Maps/(\w+)\.umap', retoc('list', '--path', utoc).decode(errors='replace'))
    return sorted(name for chunk, name in maps if b'BuriedItemSpawner' in retoc('get', utoc, chunk))


def export_universe(stage: Path, log=print):
    """Catálogo completo del juego (todos los objetos con sus piezas originales) desde la copia aislada."""
    if not RETOC.exists():
        raise RuntimeError(f'falta {RETOC}')
    stage.mkdir(parents=True, exist_ok=True)
    ids = item_ids()
    if len(ids) < 500:  # salvaguarda: un índice raro no debe vaciar el catálogo
        raise RuntimeError(f'sólo {len(ids)} objetos en el índice del juego')
    log(f'Catálogo del juego: exportando {len(ids)} objetos')
    (stage / 'catalogue.lua').write_text('return {\n' + ''.join(json.dumps(i) + ',\n' for i in ids) + '}\n', encoding='utf-8')
    universe = _run(stage, 'universe', None, log)
    try:
        universe['maps'] = dig_maps()
    except Exception as e:  # el contador del menú los descubre igualmente al visitarlos
        log(f'Aviso: no se pudo leer la lista de mapas ({e}).')
    return universe
