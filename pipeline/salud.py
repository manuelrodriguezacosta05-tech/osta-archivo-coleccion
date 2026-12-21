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
import native  # noqa: E402
from config import NATIVE_RUNTIME, SAVES, WORK, game_build, game_manifest, game_running  # noqa: E402

EXE = 'Osta-Win64-Shipping.exe'
STATE = WORK / 'salud.json'
FIN = b'\nreturn '
NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


def installed():
    """Carpeta Win64 del juego instalado, o None."""
    m = game_manifest()
    hit = m and re.search(r'"installdir"\s+"([^"]+)"', m.read_text(encoding='utf-8', errors='replace'))
    return m.parent / 'common' / hit.group(1) / 'Osta/Binaries/Win64' if hit else None


def fingerprint(mods):
    h = hashlib.sha256()
    for p in sorted(mods.rglob('*.lua')):
        if p.parent.name == 'Scripts' or 'shared' in p.relative_to(mods).parts:
            h.update(p.relative_to(mods).as_posix().encode() + p.read_bytes())
    return h.hexdigest()[:16]


def log_errors(text):
    """Errores que los propios mods escriben en el registro de UE4SS. En el menú principal aún no hay partida: es normal."""
    out = []
    for line in text.splitlines():
        hit = re.search(r'\[Lua\] (?:\[Osta\w+\] )?(.*(?:\.lua:\d+:|[Ee]rror|no disponible).*)', line)
        if hit and 'Entra en una partida' not in line and hit.group(1) not in out:
            out.append(hit.group(1))
    return out


def run(game, stage, seconds=90):
    """Una pasada. Devuelve la lista de fallos (vacía si todo va bien)."""
    mods, old = NATIVE_RUNTIME / 'ue4ss/Mods', NATIVE_RUNTIME / 'ue4ss/Mods.antes'
    if old.exists():  # una pasada anterior se cortó a medias
        shutil.rmtree(mods, ignore_errors=True)
        old.rename(mods)
    shutil.rmtree(stage, ignore_errors=True)
    shutil.copytree(SAVES, stage / 'perfil/Saved/SaveGames')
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
        return faults + log_errors(trace.read_text(encoding='utf-8', errors='replace') if trace.exists() else '')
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
    game = installed()
    if not game or not (game / 'ue4ss/Mods/OstaCheatMenu').exists() or not native.available():
        return None
    now = {'build': game_build(), 'mods': fingerprint(game / 'ue4ss/Mods')}
    last = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
    if not force and all(last.get(k) == v for k, v in now.items()):
        return None
    if game_running() and not force:
        log('Los mods se probarán con esta versión al cerrar el juego.')
        return None
    if (game / EXE).stat().st_size != (NATIVE_RUNTIME / EXE).stat().st_size:
        native.refresh_runtime(log=log)
    faults = run(game, WORK / 'native/salud')
    if faults:  # un fallo suelto puede ser casualidad: sólo cuenta si se repite
        log('Prueba de los mods, primer intento: ' + ' · '.join(faults))
        faults = run(game, WORK / 'native/salud')
    STATE.write_text(json.dumps({**now, 'fallos': faults, 'manifiesto': str(game_manifest())}, ensure_ascii=False), encoding='utf-8')
    (WORK / 'salud.lua').write_text('return {build=%s,fallos={%s}}\n' % (json.dumps(now['build']), ','.join(json.dumps(x, ensure_ascii=False) for x in faults)), encoding='utf-8')
    log(f'Mods probados con la build {now["build"]}: ' + (' · '.join(faults) or 'todo bien'))
    if faults:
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
