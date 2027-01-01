"""Read-only preflight and first-install staging for the private systemd pilot."""
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

NAME = "qury-atlas-pilot"
UNIT = NAME + ".service"
APP = Path("/opt") / NAME
CONF = Path("/etc") / NAME
SERVICE = Path("/etc/systemd/system") / UNIT
STATE = Path("/var/lib") / NAME
PRIVATE = STATE.parent / "private" / NAME
ROOT = None if globals().get("__file__", "<stdin>") == "<stdin>" else Path(__file__).absolute().parent.parent
BASE = ("atlas.py", "storage.py", "execution.py", "adapters.py", "handoff.py",
        "web/index.html", "web/app.css", "web/app.js", "web/mark.svg")
WITH_OFFICE = BASE + ("office.py", "operations.py")
WITH_CALENDAR = WITH_OFFICE + ("calendar_export.py",)
WITH_CHANGES = WITH_CALENDAR + ("project_changes.py",)
WITH_REQUESTS = WITH_CHANGES + ("owner_requests.py",)
WITH_MERGE = WITH_REQUESTS + ("reply_merge.py",)
WITH_TRANSFER = WITH_MERGE + ("project_transfer.py", "transfer_validation.py")
WITH_RECOVERY = WITH_TRANSFER + ("recovery.py",)
WITH_PACKET_READER = WITH_RECOVERY + ("received.py",)
WITH_PERMITS = WITH_PACKET_READER + ("model_routes.py", "permits.py")
WITH_LOCAL_MODEL = WITH_PERMITS + ("local_model.py",)
RUNTIME = WITH_LOCAL_MODEL + ("generation.py",)
RELEASE_FILES = {
    "0.3.0": BASE,
    "0.4.0": WITH_OFFICE,
    "0.5.0": WITH_OFFICE,
    "0.6.0": WITH_CALENDAR,
    "0.7.0": WITH_CHANGES,
    "0.8.0": WITH_REQUESTS,
    "0.9.0": WITH_MERGE,
    "0.10.0": WITH_TRANSFER,
    "0.11.0": WITH_RECOVERY,
    "1.0.0-rc.1": WITH_PACKET_READER,
    "1.0.0": WITH_PACKET_READER,
    "1.1.0": WITH_PERMITS,
    "1.2.0": WITH_LOCAL_MODEL,
    "1.3.0": RUNTIME,
    "1.4.0": RUNTIME,
}
FILES = RUNTIME + ("deploy/" + UNIT, "deploy/pilot-admin.sh", "deploy/atlasctl.py")
MIB = 1024 * 1024


def source_version(source):
    """Read a single supported VERSION literal without importing installed code."""
    lines = re.findall(rb"^VERSION\b.*$", source, re.MULTILINE)
    if len(lines) != 1:
        return ""
    match = re.fullmatch(rb'VERSION[ \t]*=[ \t]*"([0-9]+\.[0-9]+\.[0-9]+(?:-rc\.[1-9][0-9]*)?)"[ \t]*\r?', lines[0])
    value = match[1].decode("ascii") if match else ""
    return value if value in RELEASE_FILES else ""


def valid_origin(value):
    """Syntax only. The operator, not a DNS lookup, must attest to isolation."""
    if len(value) > 261 or not re.fullmatch(
        r"https://(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", value
    ):
        return False
    host = "." + value[8:]
    return not host.endswith((".invalid", ".test", ".example", ".localhost",
                              ".example.org", ".example.com", ".example.net"))


def present(path):
    try:
        path.lstat()  # A dangling link is a conflict too.
        return True
    except FileNotFoundError:
        return False


def trusted(path, directory=False):
    info = path.lstat()
    correct = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)
    return correct and info.st_uid == 0 and not info.st_mode & 0o022


def package():
    """Verify an explicit file set. Never interpret manifest paths as input paths."""
    if ROOT is None:
        return "not_staged", {}
    try:
        manifest = ROOT / "SHA256SUMS.txt"
        if not present(manifest):
            return "missing", {}
        for path in (ROOT / "deploy", ROOT / "web"):
            if not stat.S_ISDIR(path.lstat().st_mode):
                return "unsafe", {}
        if not stat.S_ISREG(manifest.lstat().st_mode) or manifest.stat().st_size > MIB:
            return "unsafe", {}
        sums = {}
        for line in manifest.read_text("ascii").splitlines():
            match = re.fullmatch(r"([a-f0-9]{64})  ([a-zA-Z0-9_./-]+)", line)
            if not match or match[2] in sums:
                return "invalid", {}
            sums[match[2]] = match[1]
        content = {}
        for name in FILES:
            path = ROOT / name
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_size > 4 * MIB:
                return "unsafe", {}
            data = path.read_bytes()
            if sums.get(name) != hashlib.sha256(data).hexdigest():
                return "mismatch", {}
            content[name] = data  # Stage precisely these verified bytes.
        if source_version(content["storage.py"]) != "1.4.0":
            return "mismatch", {}
        return "verified", content
    except (OSError, ValueError):
        return "unreadable", {}


def trusted_source():
    directories = (ROOT, *ROOT.parents, ROOT / "deploy", ROOT / "web")
    return (all(trusted(path, True) for path in directories)
            and all(trusted(ROOT / name) for name in (*FILES, "SHA256SUMS.txt")))


def query(tool, *args, codes=(0,)):
    """Fixed system tools only. No shell, inherited user settings or diagnostic output."""
    proc = subprocess.run(["/usr/bin/" + tool, *args], cwd="/", timeout=6,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, env={"PATH": "/usr/bin:/usr/sbin", "LC_ALL": "C"})
    if proc.returncode not in codes:
        raise ValueError("query failed")
    return proc.returncode, proc.stdout.decode("utf-8", "replace").strip()


def resource_checks(report):
    report["python"] = query("python3", "-I", "-B", "-c",
        "import sys,sqlite3,ssl; print('%d.%d' % sys.version_info[:2])")[1]
    if tuple(map(int, report["python"].split("."))) < (3, 11):
        report["blockers"].append("python_3_11")
    memory = Path("/proc/meminfo").read_text("ascii")
    report["available_mib"] = int(re.search(r"MemAvailable:\s+(\d+)", memory)[1]) // 1024
    report["free_mib"] = {k: shutil.disk_usage(p).free // MIB for k, p in
                          (("code", APP.parent), ("config", CONF.parent), ("state", STATE.parent))}
    report["cpus"] = len(os.sched_getaffinity(0))
    if report["available_mib"] < 512 or report["cpus"] < 1:
        report["blockers"].append("capacity")
    if any(report["free_mib"][k] < minimum for k, minimum in
           (("code", 32), ("config", 8), ("state", 512))):
        report["blockers"].append("disk")
    controllers = Path("/sys/fs/cgroup/cgroup.controllers").read_text("ascii").split()
    report["cgroup_v2"] = all(k in controllers for k in ("cpu", "memory", "pids"))
    if not report["cgroup_v2"]:
        report["blockers"].append("cgroup_v2")


def service_checks(report):
    version = query("systemctl", "show", "--property=Version", "--value")[1]
    report["systemd"] = int(re.match(r"\d+", version)[0])
    if report["systemd"] < 255:
        report["blockers"].append("systemd_255")
    props = "LoadState,ActiveState,FragmentPath,DropInPaths,DynamicUser,User"
    output = query("systemctl", "show", "--property=" + props, UNIT, codes=(0, 4))[1]
    unit = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
    free = unit.get("LoadState") == "not-found" and unit.get("ActiveState") == "inactive"
    known = (unit.get("FragmentPath") == str(SERVICE) and unit.get("LoadState") == "loaded"
             and unit.get("DynamicUser") == "yes" and unit.get("User") == NAME)
    active = unit.get("ActiveState") == "active"
    report["unit"] = "free" if free else "active" if known and active else "present"
    report["dropins_or_links"] = bool(unit.get("DropInPaths"))
    # Include inactive overrides and dangling enablement links before installing a unit.
    paths = query("systemd-analyze", "unit-paths")[1].splitlines()
    if str(SERVICE.parent) not in paths:
        raise ValueError("unit paths unavailable")
    for folder in map(Path, paths):
        if not folder.is_absolute():
            raise ValueError("unexpected unit path")
        if not present(folder):
            continue
        if (folder / UNIT != SERVICE and present(folder / UNIT)) or any(
            present(folder / (prefix + ".d")) for prefix in
            (UNIT, "qury-atlas-.service", "qury-.service", "service")
        ):
            report["dropins_or_links"] = True
        if free and any(p.name.endswith((".wants", ".requires", ".upholds"))
                        and p.is_dir() and present(p / UNIT) for p in folder.iterdir()):
            report["dropins_or_links"] = True
    if report["dropins_or_links"]:
        report["blockers"].append("unit_overrides")
    report["identity"] = {}
    for db in ("passwd", "group"):
        occupied = query("getent", db, NAME, codes=(0, 2))[0] == 0
        report["identity"][db] = "occupied" if occupied else "free"
        if occupied and not (active and known):
            report["blockers"].append(db)
    return free, known, active


def layout(report, content, free, known):
    locations = {"application": APP, "configuration": CONF, "unit_file": SERVICE, "state": STATE}
    used = {k: present(p) for k, p in locations.items()}
    report["destinations"] = used
    if not all(trusted(p, True) for p in {d for p in locations.values() for d in p.parents}):
        report["blockers"].append("unsafe_destination")
    private = None
    try:
        if present(PRIVATE.parent) and not trusted(PRIVATE.parent, True):
            report["blockers"].append("unsafe_private_parent")
        private = present(PRIVATE)
        if private and not stat.S_ISDIR(PRIVATE.lstat().st_mode):
            report["blockers"].append("unsafe_private_state")
    except PermissionError:
        if report["operator"] == "root":
            raise
    report["private_state"] = "operator_check" if private is None else "present" if private else "free"
    if free and not any(used.values()) and not private:
        return "fresh"
    if known and all(used.values()) and all(trusted(p, True) for p in (APP, APP / "web", CONF)):
        link = os.readlink(STATE) if STATE.is_symlink() else ""
        matching = (private is not False and os.path.normpath(STATE.parent / link) == str(PRIVATE)
                    and trusted(SERVICE) and "deploy/" + UNIT in content
                    and SERVICE.read_bytes() == content["deploy/" + UNIT]
                    and all(trusted(APP / name) for name in BASE))
        if matching:
            # Check the installed release before switching to a new runtime tree.
            with (APP / "storage.py").open("rb") as src:
                source = src.read(4 * MIB + 1)
            installed = source_version(source) if len(source) <= 4 * MIB else ""
            expected = RELEASE_FILES.get(installed)
            report["installed_version"] = installed if expected else "unknown"
            matching = expected is not None and all(
                (present(APP / name) and trusted(APP / name)) if name in expected else not present(APP / name)
                for name in RUNTIME[len(BASE):])
        if matching and report["operator"] == "root":
            matching = (trusted(CONF / "runtime.env") and trusted(CONF / "pilot-admin.sh")
                        and (CONF / "pilot-admin.sh").read_bytes() == content["deploy/pilot-admin.sh"])
        if matching:
            return "update"
    report["blockers"].append("existing_or_partial_install")
    return "unknown"


def inspect(action, dry_run, confirmed, origin):
    status, content = package()
    reasons = []
    report = dict(action=action, dry_run=dry_run, status="blocked", package=status,
                  operator="root" if hasattr(os, "geteuid") and os.geteuid() == 0 else "required",
                  blockers=reasons)
    install = action == "install"
    if status != "verified" and (install or status != "not_staged"):
        reasons.append("package")
    if install:
        if not valid_origin(origin):
            reasons.append("https_origin")
        if not dry_run:
            if not confirmed:
                reasons.append("confirm_private")
            if report["operator"] != "root" or not sys.flags.isolated:
                reasons.append("isolated_root_operator")
    if sys.platform != "linux":
        reasons.append("linux_required")
        return report, content
    if status == "verified":
        try:
            report["root_owned_release"] = trusted_source()
        except OSError:
            report["root_owned_release"] = False
        if install and not dry_run and not report["root_owned_release"]:
            reasons.append("unsafe_source")
    checks = (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError)
    try:
        resource_checks(report)
    except checks:
        reasons.append("resource_probe")
    rows = ""
    try:
        rows = query("ss", "-Hltnp", "sport = :18861")[1]
        report["tcp_18861"] = "listening" if rows else "free"
    except checks:
        reasons.append("port_probe")
    try:
        free, known, active = service_checks(report)
        report["layout"] = layout(report, content, free, known)
        if report["layout"] == "update" and active:
            pid = query("systemctl", "show", "--property=MainPID", "--value", UNIT)[1]
            listeners = rows.splitlines()
            verified = (pid.isdecimal() and int(pid) > 1 and len(listeners) == 1
                        and listeners[0].split()[3] == "127.0.0.1:18861"
                        and re.findall(r"\bpid=(\d+),", rows) == [pid])
            report["pilot_listener_verified"] = verified
            if not verified:
                reasons.append("listener_identity")
        elif report.get("tcp_18861") == "listening":
            reasons.append("port_busy")
        if install and report["layout"] != "fresh":
            reasons.append("first_install_only")
    except checks:
        reasons.append("systemd_or_destination_probe")
    if not reasons:
        report["status"] = report["layout"]
    return report, content


def write_new(path, data, mode):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fchmod(stream.fileno(), mode)
        os.fsync(stream.fileno())


def stage(content, origin):
    # Only exclusive creations. Retain partial output for operator inspection on failure.
    os.umask(0o022)
    APP.mkdir(mode=0o755)
    CONF.mkdir(mode=0o700)
    (APP / "web").mkdir(mode=0o755)
    for name in RUNTIME:
        write_new(APP / name, content[name], 0o644)
    write_new(CONF / "pilot-admin.sh", content["deploy/pilot-admin.sh"], 0o700)
    write_new(CONF / "runtime.env", ("ATLAS_ORIGIN=" + origin + "\n").encode("ascii"), 0o600)
    # Publish the unit last, atomically, without replacing existing files or links.
    with tempfile.NamedTemporaryFile(dir=SERVICE.parent, prefix=".atlas-") as tmp:
        tmp.write(content["deploy/" + UNIT])
        tmp.flush()
        os.fchmod(tmp.fileno(), 0o644)
        os.fsync(tmp.fileno())
        os.link(tmp.name, SERVICE)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("preflight", help="read-only checks, no DNS lookup or socket bind")
    install = commands.add_parser("install", help="stage a fresh installation only", allow_abbrev=False)
    install.add_argument("--origin", required=True, help="approved private HTTPS origin on port 443")
    install.add_argument("--dry-run", action="store_true", help="check without root or writing files")
    install.add_argument("--confirm-private", action="store_true",
                         help="attest to a verified release, sandbox and dedicated private access")
    args = parser.parse_args()
    report, content = inspect(args.action, getattr(args, "dry_run", False),
                              getattr(args, "confirm_private", False), getattr(args, "origin", ""))
    if args.action == "install" and not args.dry_run and report["status"] == "fresh":
        try:
            stage(content, args.origin)
            report["status"] = "staged"
        except OSError:
            report["status"] = "blocked"
            report["blockers"].append("stage_failed_review_partial_files")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 1 if report["blockers"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
