"""
send_to_studio(path) — wysyla Luau do StudioBridge huba (9977). Blizniak send_to_blender.py.

Most Studio: HTTP 127.0.0.1:9977/submit, przyjmuje {"code": "..."}, plugin wykonuje w
DataModelu (swiezy ModuleScript+require, waypoint ChangeHistoryService), zwraca {"ok","result"}.
Rownolegly do send_to_blender.py (9876) — ta sama idea, jeden helper do wolania mostu.
Roznica: Studio to HTTP+long-poll (plugin nie hostuje socketu), Blender to raw TCP.

Uzycie:
    python send_to_studio.py D:/RobloxProjects/jobs/dump_tree.luau
    python send_to_studio.py --code "return 2+2"
    from send_to_studio import send_to_studio
    send_to_studio(r"D:\RobloxProjects\jobs\dump_tree.luau", vars={"root": "Workspace", "depth": 1})
"""
import json
import sys
import urllib.request

HOST, PORT = "127.0.0.1", 9977
TIMEOUT = 310.0   # tyle CC czeka na wynik joba (dlugie joby: dump wielkich drzew)


def _submit(code, timeout=TIMEOUT):
    body = json.dumps({"code": code}).encode("utf-8")
    req = urllib.request.Request("http://{}:{}/submit".format(HOST, PORT), data=body,
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def send_to_studio(path=None, code=None, vars=None, timeout=TIMEOUT):
    """Wyslij plik .luau (albo goly code) do huba. vars -> wstrzykuje `local ARGS`."""
    if code is None:
        if path is None:
            raise ValueError("podaj path albo code")
        code = open(path, encoding="utf-8-sig").read()   # utf-8-sig zjada ewentualny BOM
    if vars:
        inject = "local ARGS = game:GetService('HttpService'):JSONDecode([[{}]])\n"
        code = inject.format(json.dumps(vars)) + code

    try:
        resp = _submit(code, timeout)
    except Exception as e:
        print("[!] hub 9977 nie odpowiada:", e, "-> odpal start_bridge.ps1?")
        return None

    print("ok     :", resp.get("ok"))
    if resp.get("ok"):
        print("result :", json.dumps(resp.get("result"), ensure_ascii=False, indent=2))
    else:
        print("[!] error:", resp.get("error"))
    return resp


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print("uzycie: python send_to_studio.py <plik.luau> | --code 'return 2+2'")
        sys.exit(1)
    if args[0] == "--code":
        send_to_studio(code=args[1])
    else:
        send_to_studio(path=args[0])
