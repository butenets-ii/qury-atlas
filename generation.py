"""Local text adapter protocol. No discovery, subprocesses, model or network client.

One bundled synthetic transport exercises the exact request/response boundary.
An operator-provided capabilities document is untrusted data, never a binding.
"""
from concurrent.futures import CancelledError
from hashlib import sha256
import json
import os
import re
from threading import Event
from time import monotonic
from typing import Protocol

import storage as st

SCHEMA = "atlas-local-text/1"
MODEL = "contract-check-v1"
FIELDS = ("goal", "criteria", "summary", "next")
LIMITS = dict(downloadMiB=600, memoryMiB=2048, threads=1, parallel=1,
              contextTokens=512, outputTokens=32, seconds=30)
PROBE = "Synthetic example. Identify one pending action. The lamp was installed. Check the sign."
RECEIPT = "ТЕСТ · Запрос и лимиты проверены. Генерации не было. / TEST · Contract checked. No generation."
EXAMPLE = dict(schema=SCHEMA, model="candidate-cpu", backend="cpu", limits=LIMITS,
               network=False, fallback=False, tools=False, retainsInput=False,
               cancel=True, isolated=True, memoryEnforced=True)
CHECK = dict(EXAMPLE, model=MODEL)
INVALID = "Проверьте формат возможностей / Check the capabilities document"


class Adapter(Protocol):
    """The caller owns consent, cancellation, deadlines, reservations and persistence."""
    def capabilities(self) -> dict: ...
    def generate(self, request: dict, signal: Event, deadline: float) -> dict: ...


def encode(data):
    return json.dumps(data,ensure_ascii=False,separators=(",",":"),sort_keys=True)


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def unique(items):
    result=dict(items)
    if len(items)!=len(result):
        raise ValueError
    return result


def parse(raw):
    st.require(type(raw) is str and 0<len(raw.encode())<=4096,INVALID)
    try:
        return json.loads(raw,object_pairs_hook=unique)
    except (ValueError,RecursionError):
        raise st.Problem(INVALID) from None


def inspect(doc):
    """Structural and policy checks. These cannot establish runtime isolation."""
    st.require(type(doc) is dict and doc.keys()==EXAMPLE.keys() and
               type(doc["limits"]) is dict and doc["limits"].keys()==LIMITS.keys() and
               type(doc["model"]) is str and re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}",doc["model"]),
               INVALID)
    issues=[k for k,v in EXAMPLE.items() if k not in ("limits","model")
            and (type(doc[k]) is not type(v) or doc[k]!=v)]
    for name,cap in LIMITS.items():
        value=doc["limits"][name]
        if type(value) is not int or not 1<=value<=cap:
            issues.append(name)
    if not issues and doc["limits"]["contextTokens"]<doc["limits"]["outputTokens"]+64:
        issues.append("contextTokens")
    return dict(connected=False,compatible=not issues,issues=issues,limits=LIMITS,
                schema=SCHEMA,fingerprint=digest(encode(doc)) if not issues else "")


def status(actor,project,d):
    st.require(actor=="owner", "Только владелец / Owner only",403)
    st.require(set(d) in ({"p","op"},{"p","op","raw"}),INVALID)
    info=inspect(parse(d["raw"])) if "raw" in d else None
    return dict(connected=False,model=None,check=MODEL,example=EXAMPLE,limits=LIMITS,
                disabled=disabled() or project["archived"],report=info)


def disabled():
    return os.getenv("ATLAS_DISABLE_LOCAL","") not in ("","0") or os.getenv("ATLAS_PILOT")=="1"


def brief(card,selection):
    st.require(type(selection) is list and len(selection)<=len(FIELDS)
               and all(type(f) is str and f in FIELDS for f in selection)
               and len(set(selection))==len(selection),INVALID)
    data={k:card[k] for k in FIELDS if k in selection}
    st.require(all(type(v) is str and v.strip() for v in data.values()),INVALID)
    text=encode(data or {"sample":PROBE})
    st.require(len(text.encode())<=1024,"Сократите вход до 1024 байт / Shorten input to 1024 bytes",413)
    return text


def readiness(card,selection):
    st.require(not disabled(),"Локальные проверки отключены / Offline checks disabled",409)
    text=brief(card,selection)
    report=inspect(Synthetic().capabilities())
    st.require(report["compatible"],INVALID)
    return dict(kind="contract",model=MODEL,selection=selection,limits=LIMITS,
                fingerprint=report["fingerprint"],synthetic=True,reserve=0),text


def checkpoint(signal,deadline):
    if signal.is_set() or monotonic()>=deadline:
        raise CancelledError()


class Synthetic:
    """In-memory protocol fixture only. No language model weights or inference."""
    def capabilities(self):
        # Simulated capabilities are a test vector, not an OS attestation.
        return json.loads(encode(CHECK))

    def generate(self,request,signal,deadline):
        checkpoint(signal,deadline)
        return dict(schema=SCHEMA,requestId=request["requestId"],model=MODEL,synthetic=True,
                    inputSha256=request["inputSha256"],text=RECEIPT,outputTokens=0,finish="test")


def validate(reply,request):
    st.require(type(reply) is dict and
               set(reply)=={"schema","requestId","model","inputSha256","synthetic","text","outputTokens","finish"}
               and all(reply[k]==request[k] for k in ("schema","model","requestId","inputSha256"))
               and type(reply["outputTokens"]) is int
               and 0<=reply["outputTokens"]<=request["limits"]["outputTokens"]
               and type(reply["text"]) is str and 0<len(reply["text"].encode())<=4096
               and reply["synthetic"] is True and reply["finish"]=="test"
               and reply["text"]==RECEIPT and reply["outputTokens"]==0,INVALID,409)


def run(jid,route,text,signal,deadline):
    # This diagnostic is deliberately independent of the owner-only CPU route.
    checkpoint(signal,deadline)
    adapter: Adapter=Synthetic()
    report=inspect(adapter.capabilities())
    st.require(not disabled() and report["compatible"] and report["fingerprint"]==route["fingerprint"]
               and route["model"]==MODEL and route["synthetic"] is True and route["limits"]==LIMITS
               and len(text.encode())<=1024,INVALID,409)
    request=dict(schema=SCHEMA,requestId=jid,model=MODEL,limits=LIMITS.copy(),
                 input=text,inputSha256=digest(text))
    response=adapter.generate(json.loads(encode(request)),signal,deadline)
    checkpoint(signal,deadline)
    validate(response,request)
    return dict(text=response["text"],cost=0,usage=dict(inputBytes=len(text.encode()),outputTokens=0))

# The optional operator entry point supplies a single fixed binding in memory.
# Normal, container and pilot launches never import the Docker client.
QWEN = "qwen2.5-0.5b-instruct-q4_k_m"
Q_LIMITS = dict(LIMITS, memoryMiB=1536)
Q_CAPS = dict(EXAMPLE, model=QWEN, limits=Q_LIMITS)
Q_SAMPLE = "Монтаж завершён. Осталось проверить подсветку. Назови одно предстоящее действие"
Q_SYSTEM = "Ответь по-русски одной короткой фразой. Используй только сведения из сообщения."
Q_AUTHOR = "Qwen2.5-0.5B-Instruct · Q4_K_M · CPU"
Q_OFF = "Локальный запуск не включён / Local launch is off"
Q_UNAVAILABLE = "Проверьте файлы, Docker и память / Check assets, Docker and memory"
Q_FINGERPRINT = digest(encode(Q_CAPS))


def q_status(runtime):
    reason = Q_OFF
    if disabled():
        reason = "Локальные вычисления отключены / Local computation disabled"
    elif runtime is not None:
        try:
            if encode(runtime.capabilities()) == encode(Q_CAPS) and runtime.available() is True:
                reason = ""
            else:
                reason = Q_UNAVAILABLE
        except Exception:
            reason = Q_UNAVAILABLE
    return dict(ready=not reason, reason=reason, model=QWEN, limits=Q_LIMITS.copy(), sample=Q_SAMPLE)


def q_prompt(card, selection):
    # The empty selection is ALWAYS a fixed example, never the whole task.
    raw = brief(card, selection)
    payload = raw if selection else Q_SAMPLE
    st.require("<|" not in payload and "|>" not in payload and
               not any(0x202a <= ord(c) <= 0x202e or 0x2066 <= ord(c) <= 0x2069 for c in payload),
               "Уберите управляющие маркеры из текста / Remove control markers from text")
    text = (f"<|im_start|>system\n{Q_SYSTEM}<|im_end|>\n"
            f"<|im_start|>user\n{payload}<|im_end|>\n<|im_start|>assistant\n")
    st.require(len(text.encode()) <= 1536, INVALID, 413)
    return text


def q_route(card, selection, runtime, held=False):
    st.require(not disabled() and runtime is not None, Q_OFF, 409)
    if not held:
        status = q_status(runtime)
        st.require(status["ready"], status["reason"], 409)
    return dict(kind="qwen", model=QWEN, selection=list(selection) if isinstance(selection,list) else [],
                limits=Q_LIMITS.copy(), fingerprint=Q_FINGERPRINT, synthetic=False, reserve=0), q_prompt(card, selection)


def q_receipt_id(jid, input_sha):
    return digest("qwen/1:" + jid + ":" + input_sha)[:32]


def q_metrics(usage):
    return (type(usage) is dict and set(usage) == {"inputTokens","outputTokens","peakBytes","totalMs"}
            and all(type(v) is int and v > 0 for v in usage.values())
            and usage["inputTokens"] <= 480 and usage["outputTokens"] <= 32
            and usage["peakBytes"] <= Q_LIMITS["memoryMiB"]*2**20 and usage["totalMs"] <= 30000)


def q_run(runtime, jid, route, prompt, signal, deadline):
    checkpoint(signal, deadline)
    st.require(q_status(runtime)["ready"] and route["fingerprint"] == Q_FINGERPRINT
               and route["model"] == QWEN and route["limits"] == Q_LIMITS
               and route["synthetic"] is False and len(prompt.encode()) <= 1536, Q_UNAVAILABLE, 409)
    sha = digest(prompt)
    req = dict(schema=SCHEMA, model=QWEN, requestId=q_receipt_id(jid,sha), inputSha256=sha,
               input=prompt, limits=Q_LIMITS.copy())
    r = runtime.generate(json.loads(encode(req)), signal, deadline)
    checkpoint(signal, deadline)
    st.require(type(r) is dict and set(r) == {"schema","model","requestId","inputSha256","synthetic",
                                              "finish","text","usage","outputTokens"}
               and all(req[k] == r[k] for k in ("schema","model","requestId","inputSha256"))
               and r["synthetic"] is False and r["finish"] in ("stop","unknown")
               and type(r["text"]) is str and r["text"].strip() and "\0" not in r["text"]
               and len(r["text"].encode()) <= 4096 and type(r["usage"]) is dict, INVALID, 409)
    u = r["usage"]
    metrics = {k:u.get(k) for k in ("inputTokens","totalMs","peakBytes")}
    metrics["outputTokens"] = r["outputTokens"]
    st.require(q_metrics(metrics) and u.get("network") is False and u.get("threads")==1
               and u.get("swapBytes")==0 and u.get("memoryBytes")==Q_LIMITS["memoryMiB"]*2**20, INVALID, 409)
    return dict(text=r["text"], cost=0, usage=metrics, finish=r["finish"], requestId=req["requestId"])
