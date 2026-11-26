"""Screenshot helper: headless Chrome + CDP, optional cookie injection and clicks.

Usage: python scripts/qa_shot.py <out.png> <url> [width] [height] [--clicks "sel|sel"] [--click-text "Selector::Text"]
Uses the DevTools protocol over a local websocket; no extra dependencies beyond stdlib.
"""
from __future__ import annotations

import base64
import json
import pathlib
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333
COOKIES: dict[str, str] = {}


def load_cookies(path: str) -> None:
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") and "\t" not in line:
            continue
        fields = line.split("\t")
        if len(fields) >= 7:
            COOKIES[fields[5]] = fields[6]


def wait_port(timeout=20.0) -> None:
    start = time.time()
    while time.time() - start < timeout:
        try:
            with socket.create_connection(("127.0.0.1", PORT), timeout=0.5):
                return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError("chrome devtools port did not open")


class WS:
    def __init__(self, url: str) -> None:
        _, rest = url.split("://", 1)
        hostport, path = rest.split("/", 1)
        host, port = hostport.split(":")
        self.sock = socket.create_connection((host, int(port)))
        key = base64.b64encode(b"orbita-qa-key-01").decode()
        request = (
            f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(request.encode())
        buffer = b""
        while b"\r\n\r\n" not in buffer:
            buffer += self.sock.recv(4096)
        self.buffer = buffer.split(b"\r\n\r\n", 1)[1]
        self.next_id = 0

    def send(self, payload: dict) -> None:
        data = json.dumps(payload).encode()
        header = bytearray([0x81])
        length = len(data)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header += struct.pack(">H", length)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", length)
        mask = b"\x01\x02\x03\x04"
        header += mask
        self.sock.sendall(bytes(header) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def read(self, timeout=60.0) -> dict:
        self.sock.settimeout(timeout)
        while True:
            while len(self.buffer) < 2:
                self.buffer += self.sock.recv(65536)
            first, second = self.buffer[0], self.buffer[1]
            offset = 2
            length = second & 0x7F
            if length == 126:
                while len(self.buffer) < 4:
                    self.buffer += self.sock.recv(65536)
                length = struct.unpack(">H", self.buffer[2:4])[0]
                offset = 4
            elif length == 127:
                while len(self.buffer) < 10:
                    self.buffer += self.sock.recv(65536)
                length = struct.unpack(">Q", self.buffer[2:10])[0]
                offset = 10
            while len(self.buffer) < offset + length:
                self.buffer += self.sock.recv(65536)
            payload = self.buffer[offset : offset + length]
            self.buffer = self.buffer[offset + length :]
            if first & 0x0F == 0x1:
                message = json.loads(payload)
                if message.get("id") is not None or "method" in message:
                    return message

    def call(self, method: str, params: dict | None = None) -> dict:
        self.next_id += 1
        self.send({"id": self.next_id, "method": method, "params": params or {}})
        while True:
            message = self.read()
            if message.get("id") == self.next_id:
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error']}")
                return message.get("result", {})


def main() -> None:
    args = sys.argv[1:]
    out = args[0]
    url = args[1]
    width = int(args[2]) if len(args) > 2 else 1440
    height = int(args[3]) if len(args) > 3 else 1000
    clicks: list[str] = []
    click_text: list[str] = []
    actions: list[str] = []
    wait = 6000
    full = False
    index = 4
    while index < len(args):
        flag = args[index]
        if flag == "--clicks":
            clicks = args[index + 1].split("|")
            index += 2
        elif flag == "--click-text":
            click_text.append(args[index + 1])
            index += 2
        elif flag == "--eval":
            actions.append(args[index + 1])
            index += 2
        elif flag == "--wait":
            wait = int(args[index + 1])
            index += 2
        elif flag == "--full":
            full = True
            index += 1
        elif flag == "--cookies":
            load_cookies(args[index + 1])
            index += 2
        else:
            raise SystemExit(f"unknown flag {flag}")

    profile = tempfile.mkdtemp(prefix="orbita-qa-")
    proc = subprocess.Popen(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--disk-cache-dir=" + tempfile.mkdtemp(prefix="orbita-cache-"),
            "--hide-scrollbars",
            f"--remote-debugging-port={PORT}",
            f"--user-data-dir={profile}",
            f"--window-size={width},{height}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_port()
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list") as response:
            targets = json.load(response)
        page = next(t for t in targets if t["type"] == "page")
        cookie_params = [
            {"name": name, "value": value, "domain": "localhost", "path": "/", "httpOnly": True}
            for name, value in COOKIES.items()
        ]
        if cookie_params:
            page["url"] = "http://localhost:3100/"
            cdp = urllib.request.Request(
                f"http://127.0.0.1:{PORT}/json/new?http://localhost:3100/", method="PUT"
            )
            with urllib.request.urlopen(cdp) as response:
                page = json.load(response)
        ws = WS(page["webSocketDebuggerUrl"])
        ws.call("Page.enable")
        ws.call("Runtime.enable")
        ws.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": width < 768})
        if COOKIES:
            ws.call("Network.enable")
            target_host, target_path = url.split("://", 1)[1].split("/", 1)
            host = target_host.split(":")[0]
            domain = "." + host
            results = []
            for cookie_name, value in COOKIES.items():
                result = ws.call(
                    "Network.setCookie",
                    {
                        "name": cookie_name,
                        "value": value,
                        "domain": domain,
                        "path": "/",
                        "httpOnly": True,
                        "secure": False,
                    },
                )
                results.append((cookie_name, result))
            print("cookies", results)
        ws.call("Page.navigate", {"url": url, "cacheBust": True})
        time.sleep(wait / 1000)
        for selector in clicks:
            result = ws.call(
                "Runtime.evaluate",
                {"expression": f"(() => {{ const el = document.querySelector({json.dumps(selector)}); if (!el) return 'missing'; el.click(); return 'clicked'; }})()"},
            )
            print("click", selector, result.get("result", {}).get("value"))
            time.sleep(1.5)
        for text in click_text:
            selector, label = text.split("::", 1)
            expr = (
                "(() => { const nodes = [...document.querySelectorAll(" + json.dumps(selector) + ")];"
                " const el = nodes.find(n => (n.textContent || '').trim() === " + json.dumps(label) + ");"
                " if (!el) return 'missing'; el.click(); return 'clicked'; })()"
            )
            result = ws.call("Runtime.evaluate", {"expression": expr})
            print("click-text", label, result.get("result", {}).get("value"))
            time.sleep(1.5)
        for expression in actions:
            result = ws.call("Runtime.evaluate", {"expression": expression, "awaitPromise": True})
            print("eval", expression[:60], result.get("result", {}).get("value"))
            time.sleep(1.0)

        metrics = None
        if full:
            metrics = ws.call("Page.getLayoutMetrics")["cssContentSize"]
            ws.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": int(metrics["height"]), "deviceScaleFactor": 1, "mobile": width < 768})
            time.sleep(1.0)
        shot = ws.call("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": full})
        pathlib.Path(out).write_bytes(base64.b64decode(shot["data"]))
        overflow = ws.call(
            "Runtime.evaluate",
            {"expression": "JSON.stringify({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, sh: document.documentElement.scrollHeight})"},
        )
        print("saved", out, overflow.get("result", {}).get("value"))
    finally:
        proc.terminate()


if __name__ == "__main__":
    main()
