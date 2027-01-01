"""Project-scoped text providers. The Atlas server owns ACL, approval and budget."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from hashlib import sha256
from http.client import HTTPConnection, HTTPSConnection
import json
import os
from pathlib import Path
import re
import socket
import stat
from threading import Event, Thread
from time import monotonic
from typing import Protocol


ROOT = Path(__file__).resolve().parent
MAX_INPUT_BYTES = 16_384
MAX_OUTPUT_TOKENS = 1_024
MAX_RESPONSE_BYTES = 256 * 1024
TIMEOUT = 25
_ERRORS = {
    "blocked": "Провайдер не настроен или профиль проекта недоступен",
    "changed": "Профиль изменился. Проверьте настройки и подтвердите заново",
    "invalid": "Нужен непустой текст до 16 КиБ в UTF-8",
    "cancelled": "Ожидание отменено. Остановка у провайдера не подтверждена",
    "timeout": "Время ожидания истекло. Требуется сверка",
    "forbidden": "Провайдер отклонил доступ к модели",
    "unavailable": "Провайдер не принял запрос",
    "redirect": "Перенаправление запрещено",
    "response": "Нет подтверждённого полного текстового ответа",
    "usage": "Расход токенов требует сверки",
    "network": "Нет подтверждения от провайдера",
}


class AdapterError(Exception):
    def __init__(self, code: str):
        self.code = code if code in _ERRORS else "network"
        super().__init__(_ERRORS[self.code])



# This single built-in model has no URL, credentials, plug-ins or access to
# storage. It is not selected through an external provider configuration.
ACTION_MODEL = "atlas-action-v1"
ACTION_ID = "8728ad37a81564094e499fad8df5e45e9031f5701bb0aa66e79f1c2156bf5d03"
ACTION_FIELDS = ("facts", "summary", "next")


class ActionAdapter:
    @staticmethod
    def _runtime():
        if os.getenv("ATLAS_DISABLE_LOCAL","") not in ("","0") or os.getenv("ATLAS_PILOT")=="1":
            raise AdapterError("blocked")
        try:
            # Only the bundled implementation, never load from a supplied path.
            from importlib.util import find_spec
            spec=find_spec("local_model")
            source=ROOT / "local_model.py"
            if not source.is_file() or not spec or Path(spec.origin).resolve()!=source:
                raise AdapterError("unavailable")
            import local_model
            if (Path(local_model.__file__).resolve() == ROOT / "local_model.py"
                    and local_model.MODEL == ACTION_MODEL):
                return local_model
        except (ImportError, AttributeError, SyntaxError, OSError):
            pass
        raise AdapterError("unavailable")

    def describe(self, p):
        descriptor = dict(project=p, kind="local", model=ACTION_MODEL, reserve=0)
        try:
            value = self._runtime().fingerprint()
            if value == ACTION_ID:
                return dict(descriptor, enabled=True, fingerprint=value, reason="")
        except Exception:
            # Missing or disabled model must not prevent manual access.
            pass
        return dict(descriptor, enabled=False, fingerprint="", reason="unavailable")

    def check(self, p, expected, cancel):
        if cancel.is_set():
            raise AdapterError("cancelled")
        actual = self.describe(p)
        if not actual["enabled"]:
            raise AdapterError("unavailable")
        if actual != expected:
            raise AdapterError("changed")

    def brief(self, task):
        values = {key: task[key] for key in ACTION_FIELDS}
        try:
            self._runtime().validate(values)
            if not any(v.strip() for v in values.values()):
                raise ValueError
        except (TypeError, ValueError):
            raise AdapterError("invalid") from None
        return json.dumps(values,ensure_ascii=False,separators=(",",":"))

    def run(self, p, expected, prompt, cancel):
        self.check(p, expected, cancel)
        data = json.loads(prompt,object_pairs_hook=_unique)
        if self.brief(data) != prompt:
            raise AdapterError("invalid")
        result = self._runtime().infer(data, cancel)
        self.check(p, expected, cancel)
        field, text, label = result["field"], result["quote"], result["label"]
        if not (_integer(result["score"],0,100) and (
                label=="action" and field in data and text and
                text in data[field].splitlines() or
                label=="abstain" and field==text=="")):
            raise AdapterError("response")
        return dict(text=text or "Нет уверенного выбора / No confident match",
                    cost=0, usage=dict(label=label, field=field, score=result["score"],
                                       input_bytes=sum(len(v.encode()) for v in data.values())))


action = ActionAdapter()


class TextAdapter(Protocol):
    """Server-side interface. A module implementing these methods is interchangeable."""
    def describe(self, p: str) -> dict: ...
    def check(self, p: str, expected: dict, cancel: Event) -> None: ...
    def run(self, p: str, expected: dict, prompt: str, cancel: Event) -> dict: ...


def _unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError
    return obj


def _integer(value, low, high):
    return type(value) is int and low <= value <= high


def _external(path: Path, limit: int, *, private=False, metadata_only=False):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or not 0 < info.st_size <= limit or path.resolve(strict=True) != path
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or (private and info.st_size < 20)
            or (private and os.name == "posix" and info.st_mode & 0o077)):
        raise AdapterError("blocked")
    if metadata_only:
        return
    with path.open("rb") as f:
        if not os.path.samestat(info, os.fstat(f.fileno())):
            raise AdapterError("blocked")
        raw = f.read(limit + 1)
    if len(raw) > limit:
        raise AdapterError("blocked")
    return raw.decode("utf-8-sig")


@dataclass(frozen=True)
class _Profile:
    kind: str
    model: str
    fingerprint: str
    port: int = 0
    key_path: Path | None = None
    input_limit: int = 32768
    input_rate: int = 0
    output_rate: int = 0

    def cost(self, n_in, n_out):
        total = n_in * self.input_rate + n_out * self.output_rate
        return (total + 999_999) // 1_000_000

    def public(self):
        return dict(enabled=True, kind=self.kind, model=self.model,
                    reserve=self.cost(self.input_limit, MAX_OUTPUT_TOKENS),
                    reason="", fingerprint=self.fingerprint)

    def connect(self):
        if self.kind == "test":
            return HTTPConnection("127.0.0.1", self.port, timeout=TIMEOUT), {}
        if self.kind != "openai":
            raise AdapterError("blocked")
        try:
            key = _external(self.key_path, 1024, private=True).rstrip("\r\n")
            if re.fullmatch(r"[A-Za-z0-9._~-]{20,1024}", key):
                return HTTPSConnection("api.openai.com", 443, timeout=TIMEOUT), {
                    "Authorization": "Bearer " + key}
        except (OSError, ValueError, RuntimeError):
            pass
        raise AdapterError("blocked")


def _load(p: str) -> _Profile:
    if not isinstance(p, str) or not re.fullmatch(r"P-[A-Z0-9]{1,32}", p):
        raise AdapterError("blocked")
    folder = Path(os.environ.get("ATLAS_CONNECTIONS", ""))
    if not folder.is_absolute() or folder.drive.startswith("\\"):
        raise AdapterError("blocked")
    if folder.resolve(strict=True) != folder or folder.is_relative_to(ROOT):
        raise AdapterError("blocked")
    data = json.loads(_external(folder / (p + ".json"), 4096), object_pairs_hook=_unique)
    common = {"kind", "model", "project"}
    if not isinstance(data, dict) or data.get("project") != p:
        raise AdapterError("blocked")
    model = data.get("model")
    if not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,95}", model):
        raise AdapterError("blocked")
    # Only allowlisted, non-credential policy data can affect public identity.
    if data.get("kind") == "test" and data.keys() == common | {"port"}:
        if model == "atlas-loopback" and _integer(data["port"], 1024, 65535):
            return _Profile("test", model, _fingerprint(data), port=data["port"])
    real = common | {"allow_network", "input_limit", "input_rate", "output_rate"}
    if (data.get("kind") == "openai" and data.keys() == real
            and data["allow_network"] is True and model != "atlas-loopback"
            and not model.lower().startswith("sk-")
            and _integer(data["input_limit"], 32_768, 10_000_000)
            and all(_integer(data[k], 1, 10**10) for k in ("input_rate", "output_rate"))):
        key_path = folder / (p + ".key")
        _external(key_path, 1024, private=True, metadata_only=True)
        return _Profile("openai", model, _fingerprint(data), key_path=key_path,
                        input_limit=data["input_limit"], input_rate=data["input_rate"],
                        output_rate=data["output_rate"])
    raise AdapterError("blocked")


def _fingerprint(data):
    policy = ["atlas-text/1", MAX_INPUT_BYTES, MAX_OUTPUT_TOKENS, data]
    return sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest()


def _profile(p, expected=None):
    try:
        provider = _load(p)
    except (OSError, ValueError, RuntimeError):
        provider = None
    if provider is None:
        raise AdapterError("blocked")
    if expected is not None and expected != provider.public():
        raise AdapterError("changed")
    return provider


def describe(p: str) -> dict:
    """Offline. Neither read key contents nor claim a live connection."""
    try:
        return _profile(p).public()
    except AdapterError as error:
        return dict(enabled=False, kind="blocked", model="", reserve=0,
                    reason=str(error), fingerprint="")


def _exchange(conn, headers, path, body, cancel):
    """One HTTP request, no redirects, environment proxies or automatic retries."""
    deadline = monotonic() + TIMEOUT
    done = Event()
    stop = Event()
    result = {}

    def request():
        try:
            if stop.is_set() or cancel.is_set():
                raise AdapterError("cancelled")
            conn.auto_open = False
            conn.connect()
            if stop.is_set() or cancel.is_set() or monotonic() >= deadline:
                raise AdapterError("cancelled" if cancel.is_set() else "timeout")
            conn.request("GET" if body is None else "POST", path, body, headers)
            with conn.getresponse() as response:
                if 300 <= response.status < 400:
                    raise AdapterError("redirect")
                if response.status in (401, 403, 404):
                    raise AdapterError("forbidden")
                if response.status != 200:
                    raise AdapterError("unavailable")
                if response.headers.get_content_type() != "application/json":
                    raise AdapterError("response")
                raw = response.read(MAX_RESPONSE_BYTES + 1)
                if len(raw) > MAX_RESPONSE_BYTES:
                    raise AdapterError("response")
                obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
                if not isinstance(obj, dict):
                    raise AdapterError("response")
                result["ok"] = obj
        except AdapterError as err:
            result["code"] = err.code
        except TimeoutError:
            result["code"] = "timeout"
        except (ValueError, RecursionError):
            result["code"] = "response"
        except Exception:
            # Never put provider headers, error bodies or network details in the audit.
            result["code"] = "network"
        finally:
            conn.close()
            done.set()

    headers["Accept"] = "application/json"
    if body is not None:
        headers["Content-Type"] = "application/json"
    # DNS and some socket operations can block beyond a socket timeout.
    Thread(target=request, daemon=True, name="atlas-provider").start()
    while True:
        if cancel.is_set() or monotonic() >= deadline:
            stop.set()
            sock = conn.sock
            if sock:
                try:
                    sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
            raise AdapterError("cancelled" if cancel.is_set() else "timeout")
        if done.is_set():
            if "code" in result:
                raise AdapterError(result["code"])
            return result["ok"]
        done.wait(0.05)


def _approved(p, expected, cancel):
    if cancel.is_set():
        raise AdapterError("cancelled")
    if type(expected) is not dict:
        raise AdapterError("changed")
    return _profile(p, expected)


def check(p: str, expected: dict, cancel: Event) -> None:
    """Check visibility of exactly the selected model without sending task data."""
    provider = _approved(p, expected, cancel)
    info = _exchange(*provider.connect(), "/v1/models/" + provider.model, None, cancel)
    if info.get("object") != "model" or info.get("id") != provider.model:
        raise AdapterError("forbidden")
    if info.get("shutdown_date") is not None:
        try:
            shutdown = date.fromisoformat(info["shutdown_date"])
        except (TypeError, ValueError):
            raise AdapterError("response") from None
        if shutdown <= datetime.now(timezone.utc).date():
            raise AdapterError("forbidden")


def _parse(data, provider):
    if (data.get("object") != "response" or data.get("status") != "completed"
            or data.get("error") is not None or data.get("model") != provider.model
            or data.get("service_tier", "default" if provider.kind == "test" else None) != "default"
            or not isinstance(data.get("output"), list)):
        raise AdapterError("response")
    usage = data.get("usage")
    if (not isinstance(usage, dict)
            or not _integer(usage.get("input_tokens"), 1, provider.input_limit)
            or not _integer(usage.get("output_tokens"), 1, MAX_OUTPUT_TOKENS)):
        raise AdapterError("usage")
    incoming, outgoing = usage["input_tokens"], usage["output_tokens"]
    parts = []
    for msg in data["output"]:
        if not isinstance(msg, dict):
            raise AdapterError("response")
        if msg.get("type") == "reasoning":
            continue
        if (msg.get("type") != "message" or msg.get("role") != "assistant"
                or msg.get("status", "completed") != "completed"
                or not isinstance(msg.get("content"), list)):
            raise AdapterError("response")
        for part in msg["content"]:
            if (not isinstance(part, dict) or part.get("type") != "output_text"
                    or not isinstance(part.get("text"), str)):
                raise AdapterError("response")
            parts.append(part["text"])
    text = "\n".join(parts).strip()
    if not text or len(text) > 12000 or re.search(r"[\x00\ud800-\udfff]", text):
        raise AdapterError("response")
    return dict(text=text, cost=provider.cost(incoming, outgoing),
                usage=dict(input_tokens=incoming, output_tokens=outgoing))


def run(p: str, expected: dict, prompt: str, cancel: Event) -> dict:
    """Submit once, after Atlas validates the exact prompt, scope and reservation."""
    provider = _approved(p, expected, cancel)
    if (not isinstance(prompt, str) or not prompt.strip() or len(prompt) > MAX_INPUT_BYTES
            or re.search(r"[\x00\ud800-\udfff]", prompt)
            or len(prompt.encode("utf-8")) > MAX_INPUT_BYTES):
        raise AdapterError("invalid")
    body = json.dumps(dict(model=provider.model, input=prompt, store=False,
                           max_output_tokens=MAX_OUTPUT_TOKENS, tools=[], tool_choice="none",
                           stream=False, background=False, service_tier="default"),
                      ensure_ascii=False).encode("utf-8")
    data = _exchange(*provider.connect(), "/v1/responses", body, cancel)
    return _parse(data, provider)


def plan(project, request, paused):
    """Offline planning only. No credential, config file, hostname or user URL is accepted."""
    from storage import require
    kind=request.get("kind")
    allowed={"op","p","kind"}
    require(kind in ("openai","local"),"Unknown provider plan")
    reasons=[]
    if paused or project["paused"] or project["archived"]:
        reasons.append("paused")
    if not project["allowed"]:
        reasons.append("profiles")
    available=project["budget"]-project["spent"]-project["held"]
    if kind=="local":
        require(set(request)==allowed)
        return dict(kind=kind,enabled=False,available=available,blockers=["noLocalTransport"]+reasons,
                    contract={"schema":"atlas-local-plan/1","project":project["p"],
                              "transport":"private-unix-socket","egress":False,"tools":False,
                              "sharedRuntime":False,"maxInputBytes":MAX_INPUT_BYTES,
                              "maxOutputTokens":MAX_OUTPUT_TOKENS,"timeoutSeconds":TIMEOUT})
    allowed.update(("input_limit","input_rate","output_rate"))
    require(set(request)==allowed and _integer(request.get("input_limit"),32768,10**7)
            and all(_integer(request.get(k),1,10**10) for k in ("input_rate","output_rate")),
            "Проверьте лимит и тарифы / Check token limit and rates")
    policy=_Profile("openai","","",input_limit=request["input_limit"],
                    input_rate=request["input_rate"],output_rate=request["output_rate"])
    reserve=policy.cost(policy.input_limit,MAX_OUTPUT_TOKENS)
    if available<reserve:
        reasons.append("budget")
    return dict(kind=kind,enabled=False,available=available,reserve=reserve,
                blockers=["operator"]+reasons,
                contract=dict(project=project["p"],kind="openai",allow_network=False,
                              model="<approved-model>",input_limit=policy.input_limit,
                              input_rate=policy.input_rate,output_rate=policy.output_rate))
