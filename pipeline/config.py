"""Rutas y constantes del lector. Detecta Steam/Osta en cualquier PC."""
import json
import os
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PIPE = REPO / 'pipeline'
DATA = PIPE / 'data'
DOCS = REPO / 'docs'
WORK = REPO / '.work'          # no versionado: copias de guardados, logs, pruebas nativas

APP_ID = '3997240'             # Osta en Steam
GAME_EXE = 'Osta-Win64-Shipping.exe'
SAVES = Path(os.environ.get('OSTA_SAVES') or Path(os.environ.get('LOCALAPPDATA', '')) / 'Osta/Saved/SaveGames')

# Las tres casas: archivo de guardado -> (nombre, prefijo de referencia)
HOMES = {
    'Save1Home.sav': ('Estonia', 'EE'),
    'Save1AfghanHotel.sav': ('Afganistán', 'AF'),
    'Save1FrenchHotel.sav': ('Francia', 'FR'),
}

# Casas que puede no tener todavía: se leen si existen.
OTRAS = {'Save1BalkanHotel.sav': ('Balcanes', 'BA')}

# La carga del coche viaja con él: al volar se queda en el aeropuerto y al parar en una tienda, en la tienda. En estos mapas lo que no está
# a la venta es del jugador. Los de excavación y el mercado de casa no cuentan: tienen cosas propias que tampoco se venden.
COCHE = 'En el coche'
ENVIO = 'En camino por correo'  # cajones y paquetes que se mandan de una casa a otra con el móvil del mod
TRANSIT = [f'Save1{m}.sav' for m in ('Airport', 'AfghanAirport', 'Highway', 'StoresNew', 'FrenchStores', 'FrenchMarket', 'BalkanStores', 'Bazaar', 'Fair', 'Dealership')]

# Runtime aislado (copia del juego con UE4SS) para comprobar montajes nuevos.
# Opcional: si no existe, los montajes nuevos quedan como duda en vez de inventarse.
NATIVE_RUNTIME = Path(os.environ.get('OSTA_NATIVE_RUNTIME') or
                      Path.home() / 'Documents/Codex/2026-08-15/iy/work/original-runtime/Osta/Binaries/Win64')
# Lector de paquetes IoStore (retoc) para listar los objetos de una versión nueva del juego.
RETOC = Path(os.environ.get('OSTA_RETOC') or Path.home() / 'Documents/Codex/2026-08-15/iy/work/tools/retoc/retoc.exe')


def game_running():
    import subprocess
    try:
        # Bytes: tasklist responde en la codificación OEM del sistema (p. ej. «INFORMACIÓN» en cp850).
        out = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {GAME_EXE}', '/NH'], capture_output=True,
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout or b''
        return GAME_EXE.lower().encode() in out.lower()
    except OSError:
        return False


def steam_libraries():
    roots = []
    try:
        import winreg
        for hive, key in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam'),
                          (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam')):
            try:
                with winreg.OpenKey(hive, key) as k:
                    for name in ('SteamPath', 'InstallPath'):
                        try:
                            roots.append(Path(winreg.QueryValueEx(k, name)[0]))
                        except OSError:
                            pass
            except OSError:
                pass
    except ImportError:
        pass
    libs = []
    for root in roots:
        vdf = root / 'steamapps/libraryfolders.vdf'
        if vdf.exists():
            libs += [Path(p.replace('\\\\', '\\')) for p in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(encoding='utf-8', errors='replace'))]
        libs.append(root)
    seen, out = set(), []
    for lib in libs:
        key = str(lib).lower()
        if key not in seen:
            seen.add(key)
            out.append(lib)
    return out


def game_manifest():
    for lib in steam_libraries():
        m = lib / 'steamapps' / f'appmanifest_{APP_ID}.acf'
        if m.exists():
            return m
    return None


def steam_game():
    """Carpeta del juego de Steam, o None."""
    m = game_manifest()
    hit = m and re.search(r'"installdir"\s+"([^"]+)"', m.read_text(encoding='utf-8', errors='replace'))
    return m.parent / 'common' / hit.group(1) if hit else None


def mod_copy():
    """Carpeta de la copia modificada (ver copia.py), o None si en este PC los mods van en la de Steam."""
    try:
        path = json.loads((WORK / 'config.json').read_text(encoding='utf-8-sig')).get('copia')
    except (OSError, ValueError):
        return None
    return Path(path) if path and (Path(path) / 'Osta/Binaries/Win64/ue4ss/Mods').is_dir() else None


def mods_dir():
    """Carpeta de los mods con los que se juega, o None."""
    game = mod_copy() or steam_game()
    return game and game / 'Osta/Binaries/Win64/ue4ss/Mods'


def game_build():
    m = game_manifest()
    if not m:
        return None
    hit = re.search(r'"buildid"\s+"(\d+)"', m.read_text(encoding='utf-8', errors='replace'))
    return hit.group(1) if hit else None
