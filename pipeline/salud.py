"""Comprueba que los mods instalados funcionan con la versión del juego que hay ahora.

Lo hace en la copia aislada, con una copia de los mods y de la partida: no toca ni el juego ni los guardados.
Sólo se repite cuando cambia el juego o cambian los mods. El resultado se avisa en Windows y sale en F8 > Guía.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import copia  # noqa: E402
import native  # noqa: E402
from config import NATIVE_RUNTIME, SAVES, WORK, game_build, game_manifest, game_running, mods_dir, steam_game  # noqa: E402

EXE = 'Osta-Win64-Shipping.exe'
STATE = WORK / 'salud.json'
FIN = b'\nreturn '
NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


def installed():
    """Carpeta Win64 donde están los mods con los que se juega (la copia modificada, si la hay), o None."""
    mods = mods_dir()
    return mods and mods.parents[1]


def fingerprint(mods):
    h = hashlib.sha256()
    paths = [p for p in mods.rglob('*') if p.is_file() and
             (p.suffix == '.lua' and p.name != 'mapas-visitas.lua' or
              p.name in ('enabled.txt', 'mods.txt', 'mods.json'))]
    paths += [mods.parent / 'UE4SS.dll', mods.parent / 'UE4SS-settings.ini',
              mods.parent.parent / 'dwmapi.dll', native.LUA / 'salud.lua', Path(__file__)]
    for p in sorted(paths):
        if p.is_file():
            name = p.relative_to(mods).as_posix() if p.is_relative_to(mods) else p.name
            h.update(name.encode() + p.read_bytes())
    return h.hexdigest()[:16]


def log_errors(text):
    """Errores que los propios mods escriben en el registro de UE4SS. En el menú principal aún no hay partida: es normal."""
    out = []
    for line in text.splitlines():
        if 'prueba-ajustes.json' in line: continue  # la avería que provoca la propia prueba
        hit = re.search(r'\[Lua\] (?:\[Osta\w+\] )?(.*(?:\.lua:\d+:|[Ee]rror|no disponible).*)', line)
        if not hit:
            hit = re.search(r'(Error loading script.*|\[Osta\w+\] (?:Ajustes|Tiempo|Rendimiento|Mapas|Escenas|Retos|Expediciones|Placas|Hojas|Lamparas|Diario|Idioma|Reloj|Luciernagas|Lluvia|Sonido|Tormenta|Carteles|Panel|Letras|Estufa|Interruptores|Radio|Usar|Colocar|Buzon|Portadas|Rueda|Navidad|Mascotas|Coche|Cabezas|Marcos|Cuentas|Fiestas|Piezas de fiesta|Aviso de fiesta|Mercado|Menu): .*)', line)
        if hit and 'Entra en una partida' not in line and hit.group(1) not in out:
            out.append(hit.group(1))
    return out


def run(game, stage, seconds=240):
    """Una pasada. Devuelve la lista de fallos (vacía si todo va bien)."""
    mods, old = NATIVE_RUNTIME / 'ue4ss/Mods', NATIVE_RUNTIME / 'ue4ss/Mods.antes'
    if old.exists():  # una pasada anterior se cortó a medias
        shutil.rmtree(mods, ignore_errors=True)
        old.rename(mods)
    shutil.rmtree(stage, ignore_errors=True)
    shutil.copytree(SAVES, stage / 'perfil/Saved/SaveGames', ignore=shutil.ignore_patterns('BackupSaves'))
    out, trace = stage / 'resultado.txt', NATIVE_RUNTIME / 'ue4ss/UE4SS.log'
    mods.rename(old)
    proc = None
    try:
        shutil.copytree(game / 'ue4ss/Mods', mods)
        main = mods / 'OstaCheatMenu/Scripts/main.lua'
        head, mark, tail = main.read_bytes().rpartition(FIN)
        if not mark:
            return ['no reconozco el arranque del menú']
        (stage / 'salud.lua').write_text((native.LUA / 'salud.lua').read_text(encoding='utf-8').replace('__OUT__', out.as_posix()), encoding='utf-8')
        main.write_bytes(head + f"\nassert(loadfile('{(stage / 'salud.lua').as_posix()}'))(UI,Guide,Ops,Panel)".encode() + mark + tail)
        trace.unlink(missing_ok=True)
        proc = subprocess.Popen([str(NATIVE_RUNTIME / EXE), '-RenderOffScreen', '-nosound', '-unattended', '-windowed', '-ResX=640',
                                 '-ResY=360', '-UserDir=' + str(stage / 'perfil')], cwd=NATIVE_RUNTIME, creationflags=NO_WINDOW)
        end, text = time.monotonic() + seconds, ''
        while time.monotonic() < end and proc.poll() is None and not text.endswith('FIN\n'):
            time.sleep(.5)
            text = out.read_text(encoding='utf-8', errors='replace') if out.exists() else ''
        faults = [x[6:] for x in text.splitlines() if x.startswith('FALLO ')]
        if not text.endswith('FIN\n'):
            faults.insert(0, 'los mods no arrancan' if not text else
                          ('el juego se cierra' if proc.poll() is not None else 'el juego se queda parado') + ' después de: ' + text.splitlines()[-1])
        if not trace.exists():
            faults.append('No se generó el registro de UE4SS')
        else:
            report = trace.read_text(encoding='utf-8', errors='replace')
            faults += log_errors(report)
            if '[OstaIdentify] Cargado.' not in report:
                faults.append('El identificador no arrancó')
        return faults
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        for _ in range(20):  # Windows tarda un instante en soltar los archivos
            shutil.rmtree(mods, ignore_errors=True)
            if not mods.exists():
                break
            time.sleep(.5)
        old.rename(mods)


def notify(title, text):
    script = ("Add-Type -AssemblyName System.Windows.Forms,System.Drawing;$n=New-Object Windows.Forms.NotifyIcon;"
              "$n.Icon=[Drawing.SystemIcons]::Information;$n.Visible=$true;$n.ShowBalloonTip(15000,$env:T,$env:M,'None');Start-Sleep 12;$n.Dispose()")
    subprocess.Popen(['powershell', '-NoProfile', '-WindowStyle', 'Hidden', '-Command', script],
                     env=dict(os.environ, T=title, M=text[:240]), creationflags=NO_WINDOW)


def check(log=print, force=False):
    game, steam = installed(), steam_game()
    steam = steam and steam / 'Osta/Binaries/Win64'  # el motor con el que se prueba es siempre el de Steam: así se sabe antes de pasarlo
    if game and game.resolve() == NATIVE_RUNTIME.resolve():
        raise RuntimeError('La copia de prueba no puede ser el juego instalado')
    if not game or not (game / 'ue4ss/Mods/OstaCheatMenu').exists() or not native.available():
        return None
    now = {'build': game_build(), 'mods': fingerprint(game / 'ue4ss/Mods')}
    last = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
    if not force and all(last.get(k) == v for k, v in now.items()):
        return None
    if game_running():
        log('Los mods se probarán con esta versión al cerrar el juego.')
        return None
    def runtime_signature(root):
        targets = [root / EXE, *sorted((root / '../../Content/Paks').glob('*'))]
        result = []
        for p in targets:
            if p.is_file():
                with p.open('rb') as f:
                    digest = hashlib.sha256()
                    for block in iter(lambda: f.read(1024 * 1024), b''):
                        digest.update(block)
                    result.append((p.name, digest.hexdigest()))
        return result
    if runtime_signature(steam) != runtime_signature(NATIVE_RUNTIME):
        native.refresh_runtime(log=log)
        if runtime_signature(steam) != runtime_signature(NATIVE_RUNTIME):
            raise RuntimeError('El motor de prueba difiere de Steam')
    faults = run(game, WORK / 'native/salud')
    now['primer_intento'] = list(faults)
    if faults:  # un fallo suelto puede ser casualidad: sólo cuenta si se repite
        log('Prueba de los mods, primer intento: ' + ' · '.join(faults))
        faults = run(game, WORK / 'native/salud')
        if not faults:
            log('Segundo intento correcto: queda apuntado, pero no cuenta como fallo.')
    STATE.write_text(json.dumps({**now, 'fallos': faults, 'manifiesto': str(game_manifest())}, ensure_ascii=False), encoding='utf-8')
    mine = copia.build()
    behind = mine and mine != now['build']
    shown = f'{now["build"]} de Steam (tu copia sigue en la {mine})' if behind else now['build']
    (WORK / 'salud.lua').write_text('return {build=%s,fallos={%s}}\n' % (json.dumps(shown, ensure_ascii=False), ','.join(json.dumps(x, ensure_ascii=False) for x in faults)), encoding='utf-8')
    log(f'Mods probados con la build {now["build"]}: ' + (' · '.join(faults) or 'todo bien'))
    if behind and last.get('build') != now['build']:
        notify('Osta: Steam ha actualizado el juego', f'Tu copia sigue en la {mine}, sin tocar. Los mods con la nueva: ' +
               ('fallan. ' if faults else 'funcionan. ') + 'Díselo a Claude antes de abrir la original.')
    elif faults:
        notify('Osta: los mods fallan con esta versión', 'Tus partidas están a salvo. Díselo a Claude: ' + ' · '.join(faults))
    elif last.get('build') != now['build']:
        notify('Osta: mods comprobados', 'Funcionan con la versión nueva del juego.')
    return faults


if __name__ == '__main__':
    assert log_errors('[x] [Lua] [OstaCheats] Panel: a/operations.lua:41: Entra en una partida para usar\n[x] [Lua] [OstaCheats] Saldo 3') == []
    assert log_errors('[x] [Lua] [OstaCheats] Mapas: a/mapas.lua:9: nil\n' * 2) == ['Mapas: a/mapas.lua:9: nil']
    if '--ahora' in sys.argv:
        t = time.time()
        print(check(force=True), round(time.time() - t), 's')
