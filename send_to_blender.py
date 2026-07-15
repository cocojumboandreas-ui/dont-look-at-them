"""
send_to_blender(path) — wysyła skrypt do mostu Roblox Bridge w Blenderze.

Most: TCP 127.0.0.1:9876, przyjmuje {"code": "..."}\n, wykonuje na
glownym watku Blendera, zwraca {"ok", "stdout", "result"}.

Nie czyta calego pliku do JSON-a — wysyla jednolinijkowca
    exec(open(path, encoding="utf-8-sig").read())
zeby Blender sam otworzyl plik (utf-8-sig zjada ewentualny BOM).

Uzycie:
    python send_to_blender.py D:/RobloxProjects/io/bridge/wyspa_export/wyspa_heightmap.py
albo z REPL:
    from send_to_blender import send_to_blender
    send_to_blender(r"D:\RobloxProjects\io\bridge\wyspa_export\wyspa_heightmap.py")
"""

import socket
import json
import sys

HOST = "127.0.0.1"
PORT = 9876
TIMEOUT = 900.0  # v2: ~1.5 mln wywolan, 3-8 min, dajemy duzy zapas


def send_to_blender(path, host=HOST, port=PORT, timeout=TIMEOUT):
    # jednolinijkowiec wykonywany po stronie Blendera
    code = 'exec(open(r"{}", encoding="utf-8-sig").read())'.format(path)
    payload = json.dumps({"code": code}) + "\n"

    with socket.create_connection((host, port), timeout=timeout) as s:
        s.settimeout(timeout)
        s.sendall(payload.encode("utf-8"))

        # odbieramy do napotkania newline (most konczy odpowiedz \n)
        buf = bytearray()
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            buf += chunk
            if buf.endswith(b"\n"):
                break

    raw = bytes(buf).decode("utf-8", errors="replace").strip()
    try:
        resp = json.loads(raw)
    except json.JSONDecodeError:
        print("[!] Odpowiedz nie jest JSON-em, surowo:")
        print(raw)
        return None

    # ladny wydruk
    print("ok     :", resp.get("ok"))
    if resp.get("stdout"):
        print("-" * 60)
        print(resp["stdout"].rstrip())
        print("-" * 60)
    if resp.get("result") is not None:
        print("result :", resp.get("result"))
    if resp.get("error"):
        print("[!] error:", resp.get("error"))

    return resp


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("uzycie: python send_to_blender.py <sciezka_do_.py>")
        sys.exit(1)
    send_to_blender(sys.argv[1])
