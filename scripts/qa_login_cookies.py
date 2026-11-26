"""Log in through the API and store the browser cookie for headless screenshots.

Cookie is written to a throwaway user-data dir under the QA temp folder; it never
leaves this machine and is deleted by the caller.
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.request

API = "http://localhost:8000/api/v1/auth/login"
COOKIE_FILE = pathlib.Path(sys.argv[1])


def main() -> None:
    body = json.dumps({"email": "admin@orbita-demo.com", "password": "OrbitaAdmin123"}).encode()
    request = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request) as response:
        raw = response.headers.get_all("Set-Cookie") or []
        status = response.status
    lines = []
    for header in raw:
        pair = header.split(";")[0]
        name, value = pair.split("=", 1)
        lines.append(f"localhost\tFALSE\t/\tFALSE\t0\t{name}\t{value}")
    COOKIE_FILE.write_text(
        "# Netscape HTTP Cookie File\n" + ("\n".join(lines) + "\n" if lines else ""), encoding="utf-8"
    )
    print(f"status={status} cookies={len(lines)} names={[l.split(chr(9))[5] for l in lines]}")


if __name__ == "__main__":
    main()
