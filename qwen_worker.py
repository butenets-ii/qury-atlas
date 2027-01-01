"""One offline CPU inference. The operator embeds this source in a disposable container."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tarfile
import time

ARCHIVE = "968a0f3ce8e134d4495c13cbe3eedbbbd3f41e5955024181b2bdbf8d9d5cb2f6"
LIBGOMP = "72b7a1a33c48f3195efeb044111b34ae684b1e640bb6495c832443b798601cd5"
WEIGHTS = "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"
MODEL = "qwen2.5-0.5b-instruct-q4_k_m"
LIMITS = dict(downloadMiB=600, memoryMiB=1536, threads=1, parallel=1,
              contextTokens=512, outputTokens=32, seconds=30)
ROOT = Path("/run/atlas")
CG = Path("/sys/fs/cgroup")
ENV = dict(LD_LIBRARY_PATH=str(ROOT), OMP_NUM_THREADS="1", HOME=str(ROOT), LC_ALL="C.UTF-8",
           HF_HUB_OFFLINE="1", LLAMA_ARG_OFFLINE="1", PATH="/usr/bin:/bin")
CLI = ["-m", "/weights.gguf", "-ngl", "0", "--offline", "--no-escape", "-t", "1", "-tb", "1"]


def check(ok):
    if not ok:
        raise ValueError("unsupported sandbox or response")


def unique(entries):
    obj = dict(entries)
    check(len(obj) == len(entries))
    return obj


def receive():
    raw = sys.stdin.buffer.read(4097)
    check(0 < len(raw) <= 4096)
    req = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
    check(type(req) is dict and set(req) ==
          {"schema", "model", "requestId", "limits", "input", "inputSha256"})
    check(req["schema"] == "atlas-local-text/1" and req["model"] == MODEL)
    check(req["limits"] == LIMITS and all(type(n) is int for n in req["limits"].values()))
    check(re.fullmatch("[0-9a-f]{32}", req["requestId"]))
    text = req["input"]
    check(type(text) is str and 0 < len(text.encode()) <= 1536)
    check(hashlib.sha256(text.encode()).hexdigest() == req["inputSha256"])
    check(not re.search(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]", text))
    check(text.count("<|") == 5 and text.count("|>") == 5)
    check(re.fullmatch(r"<\|im_start\|>system\n.+?<\|im_end\|>\n"
                       r"<\|im_start\|>user\n.+?<\|im_end\|>\n"
                       r"<\|im_start\|>assistant\n", text, re.S))
    return req


def verify_sandbox():
    check(os.getpid() == 1 and os.getuid() == os.getgid() == 18444)
    check({x.name for x in Path("/sys/class/net").iterdir()} == {"lo"})
    check(not Path("/var/run/docker.sock").exists())
    check(int((CG/"memory.max").read_text()) == 1610612736)
    check(int((CG/"memory.swap.max").read_text()) == int((CG/"memory.swap.current").read_text()) == 0)
    quota, period = map(int, (CG/"cpu.max").read_text().split())
    check(0 < quota == period and 0 < int((CG/"pids.max").read_text()) <= 32)
    status = Path("/proc/self/status").read_text().splitlines()
    check("NoNewPrivs:\t1" in status and "CapEff:\t0000000000000000" in status)
    check(os.statvfs("/").f_flag & os.ST_RDONLY)
    mounts = [line for line in Path("/proc/self/mountinfo").read_text().splitlines()
              if line.split()[4] == str(ROOT)]
    check(len(mounts) == 1 and " - tmpfs " in mounts[0])
    os.chdir(ROOT)
    for path, expected in (("/runner.tar.gz", ARCHIVE), ("/libgomp.deb", LIBGOMP),
                           ("/weights.gguf", WEIGHTS)):
        check(os.statvfs(path).f_flag & os.ST_RDONLY)
        with open(path, "rb") as f:
            check(hashlib.file_digest(f, "sha256").hexdigest() == expected)


def setup():
    # No archive paths are extracted. Only fixed regular files are copied to tmpfs.
    names = {"libllama.so.1.3.0": "libllama.so.1", "libggml.so.1.4.0": "libggml.so.1",
             "libllama-common.so.1.3.0": "libllama-common.so.1", "libggml-base.so.1.4.0": "libggml-base.so.1",
             "libmtmd.so.1.3.0": "libmtmd.so.1"}
    for name in ("llama-completion", "libllama-completion-impl.so", "llama-tokenize",
                 "libggml-cpu-haswell.so", "libggml-cpu-x64.so"):
        names[name] = name
    with tarfile.open("/runner.tar.gz", "r|gz") as archive:
        for member in archive:
            key = member.name.removeprefix("llama-b13880/")
            if key != member.name and key in names:
                check(member.isfile() and 0 < member.size < 20000000)
                dest = Path(names.pop(key))
                with dest.open("xb") as out:
                    out.write(archive.extractfile(member).read())
                dest.chmod(0o500)
    check(not names)
    payload = subprocess.check_output(["/usr/bin/dpkg-deb", "--fsys-tarfile", "/libgomp.deb"],
                                      stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                      env=ENV, timeout=3)
    with tarfile.open(fileobj=io.BytesIO(payload)) as tar:
        library = tar.getmember("./usr/lib/x86_64-linux-gnu/libgomp.so.1.0.0")
        check(library.isfile() and 0 < library.size < 2000000)
        with open("libgomp.so.1", "xb") as out:
            out.write(tar.extractfile(library).read())


def call(args):
    # No shell, no child access to request stdin. Diagnostics never leave the worker.
    with subprocess.Popen(args, stdin=subprocess.DEVNULL, env=ENV,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        try:
            data = proc.stdout.read(16385)
            check(len(data) <= 16384 and proc.wait(timeout=1) == 0)
        finally:
            if proc.poll() is None:
                proc.kill()
    return data.decode("utf8")


def tokens(text, *, displayed=False):
    extra = ["--no-bos", "--no-parse-special"] if displayed else []
    ids = json.loads(call(["./llama-tokenize", *CLI, "--ids", *extra, "-p", text]))
    check(type(ids) is list and all(type(i) is int and 0 <= i < 200000 for i in ids))
    return ids


def sandbox():
    begin = time.monotonic()
    verify_sandbox()
    req = receive()
    setup()
    ready = time.monotonic()
    prompt = req["input"]
    ids = tokens(prompt)
    check(1 <= len(ids) <= 480)
    check([n for n in ids if n >= 151643] == [151644, 151645, 151644, 151645, 151644])
    started = time.monotonic()
    # Single bounded completion. The caller supplies only a literal ChatML argument.
    raw = call(["./llama-completion", *CLI, "-c", "512", "-n", "32", "-b", "64", "-ub", "64",
                "-np", "1", "--seed", "42", "--temp", "0", "--perf",
                "--no-context-shift", "--no-conversation", "--no-display-prompt", "--color", "off",
                "--log-colors", "off", "-p", prompt]).rstrip()
    ended = time.monotonic()
    marker = " [end of text]"
    answer = raw.removesuffix(marker).strip()
    check(0 < len(answer.encode()) <= 4096 and "\x00" not in answer)
    # Count visible tokens, not internal decode steps or the stop token.
    n = len(tokens(answer, displayed=True))
    check(1 <= n <= 32)
    peak = int((CG/"memory.peak").read_text())
    check(0 < peak <= 1610612736 and int((CG/"memory.swap.current").read_text()) == 0)
    cpu = int(dict(x.split() for x in (CG/"cpu.stat").read_text().splitlines())["usage_usec"])
    metrics = dict(inputTokens=len(ids), memoryBytes=1610612736, network=False, swapBytes=0,
                   peakBytes=peak, threads=1, cpuQuota=1, cpuMicros=cpu,
                   sha256=WEIGHTS, archive=ARCHIVE, libgomp=LIBGOMP,
                   hashAndSetupMs=round((ready-begin)*1000), tokenizeMs=round((started-ready)*1000),
                   completionMs=round((ended-started)*1000), workerMs=round((time.monotonic()-begin)*1000))
    reply = dict(schema=req["schema"], requestId=req["requestId"], model=MODEL,
                 inputSha256=req["inputSha256"], synthetic=False, usage=metrics, text=answer,
                 finish="stop" if raw.endswith(marker) else "unknown", outputTokens=n)
    print(json.dumps(reply, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    if sys.platform != "linux" or os.getpid() != 1:
        raise SystemExit(1)
    signal.signal(signal.SIGALRM, lambda *_: os._exit(124))
    signal.alarm(27)
    try:
        sandbox()
    except Exception:
        raise SystemExit(1) from None
