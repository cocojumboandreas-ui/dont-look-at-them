# -*- coding: utf-8 -*-
"""
run_bridge.py — niezawodny sterownik mostu Blender.

Problem, ktory rozwiazuje: most (send_to_blender) czesto zwraca
RESULT ok:false "Timeout waiting for Blender main thread" przy dluzszych
generacjach — a Blender i tak konczy prace w tle. Dlatego NIE ufamy RESULT.
Dowodem sukcesu jest PLIK: istnieje, mtime sie posunal, rozmiar sensowny.

API:
    run(build_script_path, expected_files, poll_s=5, max_wait_s=900) -> bool

    - build_script_path : sciezka do build_*.py (wzgledna liczona od tego pliku)
    - expected_files    : lista sciezek wynikowych (wzgledne od tego pliku),
                          np. ["out/Scale_Ruler.fbx"]
    - poll_s            : co ile sekund sprawdzac pliki
    - max_wait_s        : ile maksymalnie czekac na pliki

Kryterium sukcesu (per plik): istnieje ORAZ mtime > mtime-sprzed-wyslania
(albo pliku wczesniej nie bylo) ORAZ rozmiar sensowny:
    *.fbx  -> > 1 KB (binarny, nie moze byc kikutem)
    *.json -> parsuje sie jako NIEPUSTY JSON (manifest bywa < 1 KB)
    inne   -> > 1 KB
Prog logowany per plik, zeby nie bylo cichego obcinania.

Uzycie CLI:
    python run_bridge.py build_ruler.py out/Scale_Ruler.fbx
    python run_bridge.py build_bunker.py out/Bunker_Shell.fbx out/Bunker_Gate.fbx out/manifest.json
"""

import os
import sys
import time
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
from send_to_blender import send_to_blender


def _abs(path):
    return path if os.path.isabs(path) else os.path.join(BASE_DIR, path)


def _size_ok(path):
    """Zwraca (ok, size, prog_opis). *.fbx>1KB, *.json niepusty-parsowalny."""
    size = os.path.getsize(path)
    low = path.lower()
    if low.endswith(".json"):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return (bool(data), size, "json-niepusty")
        except Exception:
            return (False, size, "json-blad-parsowania")
    return (size > 1024, size, ">1KB")


def run(build_script_path, expected_files, poll_s=5, max_wait_s=900):
    script = _abs(build_script_path)
    expected = [_abs(p) for p in expected_files]

    if not os.path.isfile(script):
        print("[run] BLAD: build script nie istnieje:", script)
        return False

    # 1) mtime PRZED wyslaniem (None = pliku jeszcze nie ma)
    pre = {}
    for p in expected:
        pre[p] = os.path.getmtime(p) if os.path.isfile(p) else None

    print("=" * 64)
    print("[run] build :", script)
    for p in expected:
        state = "brak" if pre[p] is None else ("mtime=%.0f" % pre[p])
        print("      cel   :", p, "(", state, ")")

    # 2) wyslij przez most. RESULT ok:false = mina, nie blad. Nie przerywamy.
    try:
        resp = send_to_blender(script)
        if resp is not None and resp.get("ok") is False:
            print("[run] RESULT ok:false (zwykle 'Timeout waiting for Blender"
                  " main thread') -> IGNORUJE, poluje na pliki.")
    except Exception as e:
        print("[run] wyjatek mostu (%s: %s) -> IGNORUJE, poluje na pliki."
              % (type(e).__name__, e))

    # 3) polowanie na pliki
    deadline = time.time() + max_wait_s
    while time.time() < deadline:
        done = True
        reason = ""
        for p in expected:
            if not os.path.isfile(p):
                done = False
                reason = "brak %s" % os.path.basename(p)
                break
            mt = os.path.getmtime(p)
            if pre[p] is not None and mt <= pre[p]:
                done = False
                reason = "stary mtime %s" % os.path.basename(p)
                break
            ok_size, size, prog = _size_ok(p)
            if not ok_size:
                done = False
                reason = "%s nie spelnia progu %s (%d B)" % (
                    os.path.basename(p), prog, size)
                break
        if done:
            print("[run] SUKCES — wszystkie pliki swieze i sensowne.")
            _report(expected)
            return True
        left = int(deadline - time.time())
        print("[run] ...czekam (%s), zostalo ~%ds" % (reason, left))
        time.sleep(poll_s)

    print("[run] BLAD: pliki nie pojawily sie w %ds." % max_wait_s)
    _report(expected)
    return False


def _report(expected):
    print("-" * 64)
    for p in expected:
        if os.path.isfile(p):
            size = os.path.getsize(p)
            ok_size, _, prog = _size_ok(p)
            flag = "OK " if ok_size else "!! "
            print("  %s%s  (%d B, %.1f KB, prog=%s)"
                  % (flag, p, size, size / 1024.0, prog))
        else:
            print("  -- %s  (BRAK)" % p)
    print("-" * 64)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("uzycie: python run_bridge.py <build_script.py> <expected1> [expected2 ...]")
        sys.exit(2)
    ok = run(sys.argv[1], sys.argv[2:])
    sys.exit(0 if ok else 1)
