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
    # Intentionally no live binding until the operator authorizes an isolated
    # runtime. Never resolve a class, path, service or target from JSON.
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
