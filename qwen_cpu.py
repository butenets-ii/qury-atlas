"""Operator-configured Windows CPU adapter. Importing it does not probe Docker.

The Atlas caller owns one-use authorization, reservation and persistence.
Only JSON is exchanged over stdin/stdout. No remote endpoint or CLI options
can be supplied by a request. The model and runner are installed separately.
"""
from concurrent.futures import CancelledError
from contextlib import contextmanager
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import tempfile
from threading import Event, Lock, Thread
from time import monotonic

import generation as gen

MODEL = "qwen2.5-0.5b-instruct-q4_k_m"
LIMITS = dict(gen.LIMITS, memoryMiB=1536)
IMAGE = "python@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f"
ASSETS = {
    "weights.gguf": (MODEL+".gguf", 491400032, "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"),
    "runner.tar.gz": ("llama-b13880-bin-ubuntu-x64.tar.gz", 24931771, "968a0f3ce8e134d4495c13cbe3eedbbbd3f41e5955024181b2bdbf8d9d5cb2f6"),
    "libgomp.deb": ("libgomp.deb", 137148, "72b7a1a33c48f3195efeb044111b34ae684b1e640bb6495c832443b798601cd5"),
}
_WORKER = Path(__file__).with_name("qwen_worker.py")
_WORKER_SHA = "9db1e4b2d6dcf99345ffb739c8c88ff1bc0aa1a09a2c6c174ad80b836f6e5df6"
_PIPE = r"\\.\pipe\dockerDesktopLinuxEngine"
_ENGINE = "npipe:////./pipe/dockerDesktopLinuxEngine"
_LANE = Lock()
_UNAVAILABLE = "Local CPU runtime unavailable"
_FAILED = "Local CPU request stopped. No retry."


def _check(ok):
    if not ok:
        raise ValueError("Invalid CPU runtime or response")


def _path(path, directory=False, allow_short=False):
    # Exclude network drives, alternate data streams, Docker mount-option
    # separators, junctions and symlinks before opening anything.
    _check(isinstance(path, Path) and path.is_absolute()
           and re.fullmatch("[A-Za-z]:", path.drive) and ".." not in path.parts
           and not re.search(r'[:,\"\x00-\x1f]', str(path)[2:]))
    _check(ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(path.anchor)) == 3)
    part = Path(path.anchor)
    for name in path.parts[1:]:
        part /= name
        info = part.lstat()
        _check(not info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    resolved = path.resolve(strict=True)
    _check(resolved == path or (allow_short and resolved.drive == path.drive and path.samefile(resolved)))
    info = path.stat()
    _check(stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def _docker():
    for key, suffix in (("ProgramFiles", "Docker/Docker/resources/bin/docker.exe"),
                        ("ProgramFiles", "DockerDesktop/resources/bin/docker.exe"),
                        ("LOCALAPPDATA", "Programs/DockerDesktop/resources/bin/docker.exe")):
        if os.getenv(key):
            exe = Path(os.environ[key])/suffix
            try:
                _path(exe)
            except FileNotFoundError:
                continue
            return exe
    raise ValueError(_UNAVAILABLE)


def _resources(folder):
    state = (ctypes.c_ulonglong * 8)()
    state[0] = ctypes.sizeof(state)
    kernel = ctypes.windll.kernel32
    _check(kernel.GlobalMemoryStatusEx(ctypes.byref(state)) and state[2] >= 2304*2**20)
    _check(shutil.disk_usage(folder).free > 512*2**20)
    _check(kernel.WaitNamedPipeW(ctypes.c_wchar_p(_PIPE), 1))


@contextmanager
def _client(exe, temp):
    # Ignore user contexts, proxies, credentials, environment overrides and PATH.
    with tempfile.TemporaryDirectory(dir=temp, prefix="atlas-cpu-") as cfg:
        env = {k: os.environ[k] for k in ("SYSTEMROOT","WINDIR") if k in os.environ}
        env.update(TEMP=cfg, TMP=cfg, LOCALAPPDATA=cfg, APPDATA=cfg,
                   DOCKER_CONFIG=cfg, USERPROFILE=cfg, HOME=cfg)
        yield [str(exe), "--config", cfg, "--host", _ENGINE], env, cfg


def _command(client, arguments, deadline, signal=None, payload=None):
    """Bound attached output and watch cancellation even if the CLI blocks on a pipe."""
    cli, env, cwd = client
    if signal is None:
        signal = Event()
    gen.checkpoint(signal, deadline)
    proc = subprocess.Popen(cli+arguments, cwd=cwd, env=env, creationflags=subprocess.CREATE_NO_WINDOW,
                            stdin=subprocess.PIPE if payload is not None else subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    data = []
    finished = Event()

    def exchange():
        try:
            if payload is not None:
                with proc.stdin:
                    proc.stdin.write(payload)
            with proc.stdout:
                data.append(proc.stdout.read(32769))
        except (OSError, ValueError):
            pass
        finally:
            finished.set()

    try:
        Thread(target=exchange, daemon=True).start()
        while not finished.wait(.05):
            gen.checkpoint(signal, deadline)
        _check(data and 0 < len(data[0]) <= 32768)
        while proc.poll() is None:
            gen.checkpoint(signal, deadline)
            signal.wait(.03)
        gen.checkpoint(signal, deadline)
        _check(proc.returncode == 0)
        return data[0].strip()
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=1)


def _preflight(client):
    deadline = monotonic()+10
    info = _command(client, ["info", "--format",
                    "{{.OSType}} {{.CgroupVersion}} {{.NCPU}} {{.MemTotal}}"], deadline).split()
    _check(len(info)==4 and info[:2]==[b"linux", b"2"] and int(info[2])>=1 and int(info[3])>=2048*2**20)
    # Inspect only local images. A missing digest must never cause a pull.
    image = _command(client, ["image", "inspect", "--format", "{{.Os}} {{.Architecture}}", IMAGE], deadline)
    _check(image == b"linux amd64")


def _cleanup(client, cid, nonce):
    # A cancelled create can leave an unstarted container. Recover only a full
    # immutable ID with our unpredictable name and matching per-call label.
    deadline = monotonic()+3
    if not cid:
        info = _command(client, ["container", "inspect", "--format",
                        '{{.Id}} {{index .Config.Labels "atlas.owner"}}', "atlas-cpu-"+nonce], deadline)
        candidate, marker = info.decode("ascii").split()
        _check(marker==nonce and re.fullmatch("[a-f0-9]{64}",candidate))
        cid = candidate
    _command(client, ["rm", "--force", cid], deadline)


def _run(client, assets, source, signal, deadline, payload):
    nonce = secrets.token_hex(16)
    args = ["create", "--rm", "--name", "atlas-cpu-"+nonce, "--label", "atlas.owner="+nonce,
            "--pull=never", "--network=none", "--read-only", "-i", "--cap-drop=ALL",
            "--security-opt=no-new-privileges", "--user", "18444:18444", "--cpus=1",
            "--memory=1536m", "--memory-swap=1536m", "--pids-limit=32", "--log-driver=none",
            "--ulimit", "core=0:0", "--no-healthcheck",
            "--tmpfs", "/run/atlas:rw,nosuid,nodev,exec,size=80m,uid=18444,gid=18444,mode=700"]
    for target,(name,_,_) in ASSETS.items():
        args.extend(["--mount", f"type=bind,source={assets/name},target=/{target},readonly"])
    args.extend([IMAGE, "python", "-I", "-B", "-c", source])
    cid = None
    try:
        created = _command(client,args,min(deadline,monotonic()+6),signal).decode("ascii")
        _check(re.fullmatch("[a-f0-9]{64}",created))
        cid = created
        return _command(client,["start","--attach","--interactive",cid],deadline,signal,payload)
    except BaseException:
        # Stop only this run. If the local engine itself has gone away, PID 1
        # has its own 27 s watchdog and --rm requests automatic removal.
        try:
            _cleanup(client,cid,nonce)
        except Exception:
            pass
        raise


def _request(request):
    _check(type(request) is dict and set(request)==
           {"schema","model","requestId","limits","input","inputSha256"})
    _check(request["schema"]==gen.SCHEMA and request["model"]==MODEL)
    _check(type(request["limits"]) is dict and request["limits"]==LIMITS
           and all(type(n) is int for n in request["limits"].values()))
    _check(re.fullmatch("[0-9a-f]{32}",request["requestId"]))
    text = request["input"]
    _check(type(text) is str and 0<len(text.encode())<=1536 and gen.digest(text)==request["inputSha256"])
    _check(not re.search(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]",text))
    _check(text.count("<|")==5 and text.count("|>")==5)
    _check(re.fullmatch(r"<\|im_start\|>system\n.+?<\|im_end\|>\n"
                        r"<\|im_start\|>user\n.+?<\|im_end\|>\n"
                        r"<\|im_start\|>assistant\n",text,re.S))
    packet = gen.encode(request).encode()
    _check(len(packet)<=4096)
    return packet


def _reply(raw, request, total):
    reply = json.loads(raw.decode("utf8"),object_pairs_hook=gen.unique)
    _check(type(reply) is dict and set(reply)==
           {"requestId","model","schema","inputSha256","usage","synthetic","text","finish","outputTokens"})
    _check(all(reply[k]==request[k] for k in ("requestId","schema","model","inputSha256")))
    _check(reply["synthetic"] is False and reply["finish"] in ("stop","unknown"))
    _check(type(reply["outputTokens"]) is int and 1<=reply["outputTokens"]<=32)
    text = reply["text"]
    _check(type(text) is str and 0<len(text.encode())<=4096 and text==text.strip()
           and not re.search(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]",text))
    u = reply["usage"]
    ints = {"inputTokens","memoryBytes","swapBytes","threads","cpuQuota","hashAndSetupMs",
            "tokenizeMs","peakBytes","workerMs","completionMs","cpuMicros"}
    _check(type(u) is dict and set(u)==ints|{"network","sha256","archive","libgomp"})
    _check(all(type(u[k]) is int and 0<=u[k]<2**53 for k in ints))
    _check(u["sha256"]==ASSETS["weights.gguf"][2] and u["archive"]==ASSETS["runner.tar.gz"][2]
           and u["libgomp"]==ASSETS["libgomp.deb"][2])
    _check(u["network"] is False and u["swapBytes"]==0 and u["threads"]==u["cpuQuota"]==1)
    _check(0<u["peakBytes"]<=u["memoryBytes"]==LIMITS["memoryMiB"]*2**20 and 1<=u["inputTokens"]<=480)
    _check(0<u["completionMs"]<=u["workerMs"]<=total<=30000)
    u["totalMs"] = total
    return reply


class Runtime:
    """A local installation explicitly selected by the operator, never by the browser."""

    def __init__(self, assets: Path):
        try:
            _check(os.name=="nt" and not gen.disabled() and not os.getenv("ATLAS_ORIGIN")
                   and not os.getenv("ATLAS_CONNECTIONS"))
            _path(assets,directory=True)
            self._assets = assets
            self._exe = _docker()
            temp = Path(os.environ["TEMP"])
            _path(temp, directory=True, allow_short=True)
            self._temp = temp.resolve(strict=True)
            self._stamps = self._inspect(starting=True)
            self._source = _WORKER.read_text("utf8")  # normalize CRLF before checking and sending
            _check(gen.digest(self._source)==_WORKER_SHA)
            for name,_,expected in ASSETS.values():
                with (assets/name).open("rb") as f:
                    _check(hashlib.file_digest(f,"sha256").hexdigest()==expected)
            with _client(self._exe,self._temp) as client:
                _preflight(client)
            _check(self._inspect(starting=True)==self._stamps)
        except Exception:
            raise RuntimeError(_UNAVAILABLE) from None

    def _inspect(self, starting=False):
        _check(not gen.disabled() and not os.getenv("ATLAS_ORIGIN") and not os.getenv("ATLAS_CONNECTIONS"))
        _path(self._temp,directory=True)
        if not starting:
            _resources(self._temp)
        _path(self._assets,directory=True)
        stamps = [_path(self._exe),_path(_WORKER)]
        for name,length,_ in ASSETS.values():
            stamp = _path(self._assets/name)
            _check(stamp[2]==length)
            stamps.append(stamp)
        return stamps

    def available(self) -> bool:
        """Cheap readiness signal. A present engine pipe does not prove successful execution."""
        try:
            return self._inspect()==self._stamps
        except Exception:
            return False

    def capabilities(self) -> dict:
        return dict(gen.EXAMPLE,model=MODEL,limits=LIMITS.copy())

    def generate(self, request: dict, signal: Event, deadline: float) -> dict:
        begin = monotonic()
        if not _LANE.acquire(blocking=False):
            raise RuntimeError(_UNAVAILABLE)
        try:
            _check(type(signal) is Event and type(deadline) in (float,int) and math.isfinite(deadline))
            deadline = min(deadline,begin+LIMITS["seconds"])
            gen.checkpoint(signal,deadline)
            _check(self.available() and gen.inspect(self.capabilities())["compatible"])
            payload = _request(request)
            with _client(self._exe,self._temp) as client:
                raw = _run(client,self._assets,self._source,signal,deadline,payload)
            reply = _reply(raw,json.loads(payload),round((monotonic()-begin)*1000))
            gen.checkpoint(signal,deadline)
            return reply
        except CancelledError:
            raise CancelledError() from None
        except Exception:
            raise RuntimeError(_FAILED) from None
        finally:
            _LANE.release()
