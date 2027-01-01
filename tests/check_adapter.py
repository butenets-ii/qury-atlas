"""Offline integration check. Only synthetic data and a temporary loopback socket."""
import json
import os
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import sys
from tempfile import TemporaryDirectory
from threading import Event, Thread
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import adapters


def denied(code, operation, *args):
    try:
        operation(*args)
    except adapters.AdapterError as exc:
        assert exc.code == code, (code, exc.code)
        assert "SYNTHETIC" not in str(exc)
    else:
        raise AssertionError(f"expected {code}")


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, obj, status=200):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        if status == 307:
            self.send_header("Location", "/never-follow")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.server.calls.append((self.path, self.headers.get("Authorization")))
        self.reply(dict(object="model", id=self.server.model,
                        shutdown_date=getattr(self.server, "shutdown_date", None)))

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append((self.path, self.headers.get("Authorization"), body))
        if self.server.mode == "hold":
            self.server.started.set()
            self.server.release.wait(2)
            return
        if self.server.mode in (307, 403, 429):
            return self.reply({"error": "SYNTHETIC-private"}, self.server.mode)
        self.reply(dict(object="response", status="completed", model=self.server.model,
                        service_tier="default",
                        output=[{"type": "reasoning", "text": "SYNTHETIC-hidden"},
                                {"type": "message", "role": "assistant", "content": [
                                    {"type": "output_text", "text": "Тестовый ответ"}]}],
                        usage={"input_tokens": 19, "output_tokens": self.server.mode}))


def verify(folder, server):
    os.environ["ATLAS_CONNECTIONS"] = str(folder)
    p = "P-STUDIO"
    cancel = Event()
    prompt = "Только разрешённая сводка"
    port = server.server_port
    profile_file = folder / (p + ".json")

    def save(data):
        profile_file.write_text(json.dumps(data), encoding="utf-8")

    assert adapters.describe(p)["kind"] == "blocked"
    local = dict(project=p, kind="test", port=port, model="atlas-loopback")
    save(local)
    server.model = local["model"]
    server.calls, server.mode = [], 7
    expected = adapters.describe(p)
    assert expected["kind"] == "test" and expected["reserve"] == 0
    assert not adapters.describe("../P-STUDIO")["enabled"]
    (folder / "P-FIELD.json").write_bytes(profile_file.read_bytes())
    assert not adapters.describe("P-FIELD")["enabled"]
    denied("blocked", adapters.check, "P-FIELD", expected, cancel)
    denied("changed", adapters.check, p, None, cancel)
    save(dict(local, endpoint="http://127.0.0.1"))
    assert not adapters.describe(p)["enabled"]
    save(dict(local, port=(1025 if port != 1025 else 1026)))
    denied("changed", adapters.check, p, expected, cancel)
    save(local)
    denied("invalid", adapters.run, p, expected, "я" * 8193, cancel)
    cancel.set()
    denied("cancelled", adapters.run, p, expected, prompt, cancel)
    cancel.clear()
    assert not server.calls

    adapters.check(p, expected, cancel)
    result = adapters.run(p, expected, prompt, cancel)
    assert result == dict(text="Тестовый ответ", cost=0,
                          usage=dict(input_tokens=19, output_tokens=7))
    assert server.calls == [("/v1/models/atlas-loopback", None),
                            ("/v1/responses", None,
                             dict(model="atlas-loopback", input=prompt, store=False,
                                  max_output_tokens=1024, tools=[], tool_choice="none",
                                  stream=False, background=False, service_tier="default"))]
    server.shutdown_date = "2000-01-01"
    denied("forbidden", adapters.check, p, expected, cancel)
    server.shutdown_date = None
    server.model = "mismatch"
    denied("forbidden", adapters.check, p, expected, cancel)
    denied("response", adapters.run, p, expected, prompt, cancel)
    server.model = local["model"]
    for mode, code in ((307, "redirect"), (403, "forbidden"), (429, "unavailable"),
                       (1025, "usage"), (False, "usage")):
        server.mode = mode
        before = len(server.calls)
        denied(code, adapters.run, p, expected, prompt, cancel)
        assert len(server.calls) == before + 1

    server.mode = "hold"
    server.started, server.release = Event(), Event()
    thread = Thread(target=lambda: server.started.wait(2) and cancel.set())
    thread.start()
    denied("cancelled", adapters.run, p, expected, prompt, cancel)
    thread.join()
    cancel.clear()
    with patch.object(adapters, "TIMEOUT", 0.15):
        denied("timeout", adapters.run, p, expected, prompt, cancel)
    server.release.set()
    print("OK blocked, isolation, policy change, request, model mismatch, errors, cancel, timeout")

    # Test the real transport selection with an in-process replacement, no DNS or live TLS.
    synthetic = "SYNTHETIC-key-for-offline-check"
    key_file = folder / (p + ".key")
    real = dict(project=p, kind="openai", allow_network=True, model="synthetic-model",
                input_limit=32768, input_rate=1_500_000, output_rate=6_000_000)
    save(real)
    assert not adapters.describe(p)["enabled"]
    key_file.write_text(synthetic, encoding="ascii")
    if os.name == "posix":
        key_file.chmod(0o600)
    server.model, server.mode = real["model"], 7
    expected = adapters.describe(p)
    assert synthetic not in repr(expected)
    assert expected["kind"] == "openai" and expected["reserve"] == 55_296
    key_file.write_text(synthetic + "-rotated", encoding="ascii")
    assert adapters.describe(p) == expected
    save(dict(real, input_rate=real["input_rate"] - 1))
    denied("changed", adapters.run, p, expected, prompt, cancel)
    save(dict(real, allow_network=False))
    assert not adapters.describe(p)["enabled"]
    save(real)

    def local_transport(host, port_number, *, timeout):
        assert (host, port_number) == ("api.openai.com", 443)
        return HTTPConnection("127.0.0.1", port, timeout=timeout)

    with patch.object(adapters, "HTTPSConnection", local_transport):
        adapters.check(p, expected, cancel)
        assert adapters.run(p, expected, prompt, cancel)["cost"] == 71
        assert server.calls[-2] == ("/v1/models/synthetic-model", "Bearer " + synthetic + "-rotated")
        assert server.calls[-1][1] == server.calls[-2][1]
    print("OK synthetic credentials, fixed host, reservation, metered cost; no external access")


if __name__ == "__main__":
    resolve = socket.getaddrinfo

    def loopback_only(host, *args, **kwargs):
        if host != "127.0.0.1":
            raise AssertionError("Only loopback is allowed")
        return resolve(host, *args, **kwargs)

    with TemporaryDirectory(prefix="atlas-offline-") as tmp, \
            patch.object(socket, "getaddrinfo", loopback_only), \
            patch.object(socket, "getfqdn", return_value="localhost"), \
            ThreadingHTTPServer(("127.0.0.1", 0), Stub) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            verify(Path(tmp).resolve(), server)
        finally:
            server.shutdown()
            worker.join()
