"""Lee las tres casas y regenera los datos de la web. Nunca escribe en el juego."""
import datetime
import hashlib
import json
import re
import time

import build as builder
import cuentas
import diario
import expediciones
import gran
import guide
import conjuntos
import epocas
import idioma
import native
import logros
import oficio
import series
from config import COCHE, DATA, DOCS, ENVIO, HOMES, OTRAS, SAVES, TRANSIT, WORK, game_build, game_running, mods_dir
from inventory import build_inventory
from read_save import parse_items


class SyncError(Exception):
    """Error que impide publicar (se registra y se reintenta en el siguiente evento)."""


def load(name, base=DATA):
    return json.loads((base / name).read_text(encoding='utf-8'))


def dump(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(text, encoding='utf-8')
    tmp.replace(path)


def en_camino(path, classes):
    """Lo que va por correo de una casa a otra: ya no está en ninguna partida, lo tiene apuntado el mod (envios.lua).
    `fresco`: el juego aún no ha guardado, así que sigue contando en la casa de donde sale."""
    try:
        slot = (json.loads(path.read_text(encoding='utf-8-sig')).get('envios') or {}).get('1') or {}
    except (OSError, ValueError, AttributeError):
        return []
    ids = {c['path'].split(' ')[-1]: c['id'] for c in classes.values()}
    lista = lambda x: x if isinstance(x, list) else []
    rows = []

    def add(p, parts, metal, wood, durability, broken, inside):
        if p in ids:
            rows.append({'index': len(rows) + 1, 'ID': ids[p], 'Transform': {}, 'SellingPrice': 0, 'IsForSale': False,
                         'MetalsRestored': metal is not False, 'WoodRestored': wood is not False, 'Toggled': False,
                         'Durability': durability or 1, 'AttachedParts': [ids[x] for x in lista(parts) if x in ids],
                         'SimulatesPhysics': False, 'IsInMuseumSlot': False, 'ItemInBox': ids.get(inside, 0),
                         'BeyondRepair': broken is True, 'DisablePriceTag': False, 'ExtraVariables': {'serialized_bytes': 8}})

    def crate(o):
        add(o.get('p'), o.get('z'), o.get('m'), o.get('w'), o.get('d'), o.get('b'), o.get('c'))
        for x in lista(o.get('l')):
            crate(x)

    pending = [c for o in lista(slot.get('l')) if o.get('mio') and not o.get('fresco') and o.get('e') in ('camino', 'aduana') for c in lista(o.get('c'))]
    pending += [p for p in lista(slot.get('p')) if p.get('mio') and (p.get('e') in ('listo', 'suelto') or p.get('e') == 'puesto' and not p.get('fijo'))]
    for c in pending:
        if c.get('j'):
            crate(c['j'])
        else:
            k = c.get('k') or {}
            add(c.get('p'), k.get('piezas'), k.get('metal'), k.get('madera'), k.get('dur'), False, None)
    return rows


def read_saves(saves=SAVES, min_age=10, log=print):
    """Copia estable de los tres guardados. Espera si alguno se está escribiendo."""
    items, hashes, dates = [], {}, {}
    for filename, (origin, prefix) in (HOMES | OTRAS).items():
        source = saves / filename
        if not source.exists() and filename in OTRAS:
            continue
        if not source.exists():
            raise SyncError(f'Falta el guardado {filename}; no se publica un inventario parcial.')
        for attempt in range(12):
            age = time.time() - source.stat().st_mtime
            if age < min_age:
                time.sleep(min_age - age + 1)
                continue
            before = source.stat()
            blob = source.read_bytes()
            after = source.stat()
            if (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns) == (len(blob), after.st_mtime_ns):
                break
            time.sleep(3)
        else:
            raise SyncError(f'{filename} no deja de cambiar; se reintentará en el próximo evento.')
        hashes[filename] = hashlib.sha256(blob).hexdigest()
        dates[origin] = datetime.datetime.fromtimestamp(after.st_mtime).astimezone().isoformat(timespec='seconds')
        try:
            records = parse_items(blob)
        except Exception as e:
            raise SyncError(f'No se pudo leer {filename}: {e}')
        for row in records:
            row.update(origin=origin, uid=prefix + '-' + str(row['index']))
            items.append(row)
    for filename in TRANSIT:  # lo que va en el coche; un mapa sin visitar no tiene lista de objetos
        source = saves / filename
        if not source.exists():
            continue
        blob = source.read_bytes()
        try:
            cargo = [r for r in parse_items(blob) if not r['IsForSale']]
        except Exception:
            continue
        if cargo:
            hashes[filename] = hashlib.sha256(blob).hexdigest()
            for row in cargo:
                row.update(origin=COCHE, uid=f'{filename[5:-4]}-{row["index"]}')
                items.append(row)
    if saves == SAVES and (mods := mods_dir()):
        for row in en_camino(mods / 'OstaCheatMenu/config.json', load('classes.json')):
            row.update(origin=ENVIO, uid=f'Correo-{row["index"]}')
            items.append(row)
    for filename, digest in hashes.items():
        if hashlib.sha256((saves / filename).read_bytes()).hexdigest() != digest:
            raise SyncError('Un guardado cambió durante la lectura; se reintentará.')
    return items, hashes, dates


def generate(items, dates, reason, base_inventory=None, base_raw=None, use_native=True, log=print, now=None, recheck=False):
    """Devuelve (payload web, ficheros de datos a guardar)."""
    classes = load('classes.json')
    evaluations = load('assembly-evaluations.json')
    old = base_inventory if base_inventory is not None else load('inventory.json')['items']
    raw = {r['uid']: r for r in (base_raw if base_raw is not None else load('raw-items.json'))}
    native_ok = False
    if use_native and native.available() and not game_running():
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        try:
            native.resolve(WORK / 'native' / stamp, items, classes, evaluations, log=log, recheck=recheck)
            native_ok = True
        except Exception as e:  # sin comprobación nativa: quedará como duda
            log(f'Aviso: la comprobación nativa falló ({e}); lo nuevo queda como duda.')
    rows, items, classes_all, doubts = build_inventory(items, classes, evaluations, old, raw,
                                                       load('photo-reviews.json'), load('chronology.json'))
    photos = load('photos.json')
    for p in photos:
        p['refs'] = [r['ref'] for r in rows if r['name'] in p['names']]
    now = now or datetime.datetime.now().astimezone()
    meta = load('snapshot-meta.json')
    if recheck and not native_ok:
        log('La versión nueva aún no se ha podido verificar: se publica con lo ya comprobado y se reintentará.')
        recheck = False
    if recheck:
        # Las clases de la versión nueva ya están comprobadas.
        meta['build'] = game_build()
        log(f'Versión del juego {meta["build"]} adoptada.')
    meta.update(revision=now.strftime('%Y-%m-%d %H:%M:%S') + ' · ' + reason,
                snapshot_times=dates,
                snapshot_dates={k: v[:10] for k, v in dates.items()},
                scope='Inventarios guardados de Estonia, Francia, Afganistán y los Balcanes. Casa recomendada indica la propuesta de exposición; ubicación guardada indica dónde está el objeto.',
                update_method='Se actualiza sola al abrir y al cerrar Osta en cualquiera de los dos ordenadores: lee las partidas guardadas y publica una revisión nueva si los datos cambian. No necesita ChatGPT ni Claude. Los cambios sin guardar todavía no aparecen.',
                autosync={'trigger': 'Al abrir y al cerrar el juego', 'last_scan': now.isoformat(timespec='seconds')})
    files = {'inventory.json': {'items': rows}, 'raw-items.json': items, 'classes.json': classes,
             'assembly-evaluations.json': evaluations, 'photos.json': photos, 'snapshot-meta.json': meta}
    universe = load('universe.json')
    # El catálogo completo del juego se vuelve a exportar una vez por versión (tarda unos minutos).
    if native_ok and meta.get('build') and meta.get('catalogue_build') != meta['build']:
        try:
            universe = native.export_universe(WORK / 'native' / ('universe-' + meta['build']), log=log)
            meta['catalogue_build'] = meta['build']
            files['universe.json'] = universe
            log(f'Catálogo del juego actualizado: {len(universe["items"])} objetos.')
        except Exception as e:  # se reintenta en la próxima actualización
            log(f'Aviso: no se pudo exportar el catálogo del juego ({e}); se conserva el anterior.')
    checks = load('plan-evaluations.json')
    links = load('plan-links.json')
    proposals = {}
    if recheck or (native_ok and checks.get('build') != meta.get('build')):
        checks, links = {'results': {}, 'templates': {}}, {}

    def calculate():
        return builder.build([dict(r) for r in rows], items, classes_all, universe, photos,
                             evaluations, checks['results'], links, meta, proposals)

    payload = calculate()
    pending = {key for vid, key in proposals.items()
               if key not in checks['results'] or links.get(vid) != key}
    if pending and native_ok:
        log(f'Comprobando {len(pending)} propuestas de montaje en el juego')
        try:
            verified = native.verify_plans(WORK / 'native' / stamp / 'plans', pending)
        except Exception as e:  # la colección se publica igual, con los montajes ya comprobados
            log(f'Aviso: no se completó la validación de montajes ({e}); se reintentará.')
            checks, links, native_ok, recheck = load('plan-evaluations.json'), load('plan-links.json'), False, False
        else:
            checks['results'].update(verified)
            links.update(proposals)
            checks['build'] = meta.get('build')
        payload = calculate()
    if recheck or (pending and native_ok):
        files['plan-evaluations.json'] = checks
        files['plan-links.json'] = links
    meta['plans_pending'] = bool(pending and not native_ok)
    payload['meta']['doubts'] = doubts
    files['diario.json'] = visits()
    payload['series'] = series.build(payload['catalogue'], len(expediciones.gifts(files['diario.json'])))
    payload['diario'] = diario.web(files['diario.json'], payload['catalogue'], universe)
    payload['expediciones'] = expediciones.web(files['diario.json'])
    files['cuentas.json'] = cuentas.merged(load('cuentas.json') if cuentas.FILE.exists() else {})
    payload['cuentas'] = cuentas.web(files['cuentas.json'])
    payload['oficio'] = oficio.web(files['diario.json'])
    files['logros.json'] = logros.merged(load('logros.json') if logros.FILE.exists() else {})
    payload['gran'] = gran.web(files['diario.json'])
    files['periodicos.json'] = payload['periodicos'] = gran.papers(load('periodicos.json') if gran.FILE.exists() else [])
    payload['logros'] = logros.web(files['diario.json'], files['logros.json'])
    modelos, fechas = epocas.tablas(universe, {c['id']: c['year'] for c in payload['catalogue']})
    tabla = conjuntos.tabla(universe, modelos, fechas)
    payload['conjuntos'] = {'modelos': tabla, 'piezas': {p: fechas[p][2] for v in tabla.values() for c in v for _, l in c['p'] for p in l + c['j']}}
    payload['nombres'] = idioma.nombres(universe) | idioma.MAPAS  # la web traduce al cargar
    payload['sin_nombre'] = idioma.sin_nombre()
    return payload, files


def visits():
    """Las salidas a excavar publicadas más las que haya apuntado el mod en este PC."""
    return diario.merged(load('diario.json') if diario.FILE.exists() else [])


def publish_key(payload):
    m = payload.get('meta', {})
    return json.dumps([m.get('dataset_hash'), m.get('doubts', []), m.get('alerts', []), payload.get('series'), payload.get('diario', []), payload.get('expediciones'), payload.get('nombres'), payload.get('oficio'), payload.get('logros'), payload.get('gran'), payload.get('periodicos'), payload.get('cuentas')], ensure_ascii=False, sort_keys=True)


def write_outputs(payload, files, hashes):
    for name, value in files.items():
        dump(DATA / name, value, compact=name == 'universe.json')
    dump(DATA / 'save-hashes.json', hashes)
    dump(DOCS / 'data.json', payload, compact=True)
    builder.write_csv(idioma.traducir(payload, payload['nombres']), DOCS / 'objetivos-coleccion.csv')
    guide.write(payload, load('universe.json'))  # la pestaña Guía del menú del juego
    stamp_assets()


def stamp_assets(index=DOCS / 'index.html'):
    """Pone ?v=<hash> a app.js y style.css para que el navegador no use una copia vieja."""
    html = index.read_text(encoding='utf-8')
    for name in ('app.js', 'style.css'):
        v = hashlib.sha256((DOCS / name).read_bytes()).hexdigest()[:10]
        html = re.sub(r'"' + re.escape(name) + r'(\?v=\w+)?"', f'"{name}?v={v}"', html)
    index.write_text(html, encoding='utf-8', newline='')


def current_build_status():
    expected = load('snapshot-meta.json')['build']
    return game_build(), expected
