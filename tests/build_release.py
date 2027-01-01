"""Offline allow-listed release. The live data and backups are never packaged."""
import hashlib
import re
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
FILES="""
.dockerignore .env.example .gitignore LICENSE Start-Atlas.cmd README.md README.ru.md
CHANGELOG.md RELEASE_NOTES.md SECURITY.md CONTRIBUTING.md
atlas.py storage.py execution.py adapters.py handoff.py office.py operations.py calendar_export.py project_changes.py owner_requests.py reply_merge.py project_transfer.py transfer_validation.py recovery.py received.py model_routes.py permits.py local_model.py generation.py
deploy/Dockerfile deploy/compose.yaml deploy/qury-atlas-pilot.service deploy/pilot-admin.sh deploy/atlasctl.py
docs/GENERATION.md docs/qwen.png docs/contract.png docs/contract-mobile.png
docs/LOCAL-MODEL.md docs/local.png docs/local-mobile.png
docs/RUNS.md docs/runners.png docs/runners-mobile.png docs/START.md docs/welcome.png docs/assignment-mobile.png docs/RECOVERY.md docs/recovery.png docs/recovery-mobile.png docs/TRANSFER.md docs/transfer.png docs/transfer-mobile.png docs/MERGE.md docs/merge.png docs/merge-mobile.png docs/REQUESTS.md docs/requests.png docs/requests-mobile.png docs/PILOT.md docs/HANDOFF.md docs/OFFICE.md docs/CALENDAR.md docs/CHANGES.md docs/ADAPTERS.md docs/ARCHITECTURE.md docs/BACKUP-RESTORE.md docs/DECISIONS.md
docs/DEPLOYMENT.md docs/PROVIDERS.md docs/ROADMAP.md docs/SOURCES-2.md docs/TASK-TREE.md docs/THIRD_PARTY_NOTICES.md
web/app.css web/app.js web/index.html web/mark.svg
qwen_atlas.py qwen_cpu.py qwen_worker.py tests/check_qwen.py tests/qwen.js
tests/build_release.py tests/check_generation.py tests/generation.js
tests/check_local_model.py tests/local_model.js tests/check_office_read.py
tests/permits.js tests/roundtrip.js tests/check_recovery.py tests/recovery.js tests/check_transfer.py tests/transfer.js tests/check_merge.py tests/merge.js tests/check_requests.py tests/requests.js tests/check_handoff.py tests/check_office.py tests/check_operations.py tests/ops.js tests/check_calendar.py tests/week.js tests/check_changes.py tests/changes.js tests/preview-changes.png tests/preview-changes-mobile.png tests/preview-focus.png tests/preview-week.png tests/preview-narrow-week.png tests/preview-calendar.png tests/preview-office.png tests/preview-plan.png tests/preview-diff.png tests/check_browser.py tests/check_storage.py tests/check_adapter.py
tests/check_backup.py tests/scenario.js tests/preview-card.png tests/preview-desktop.png tests/preview-phone.png tests/preview-en.png
""".split()


def build():
    if not __debug__:
        raise SystemExit("Run without optimization to enable verification")
    target=ROOT/"Qury-Atlas-1.4.0.zip"
    assert len(FILES)==len({name.casefold() for name in FILES}),"Duplicate release file"
    content={}
    for name in FILES:
        assert re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*",name) and not {"..","."}.intersection(name.split("/")),name
        path=ROOT/name
        assert path.resolve()==path and path.is_file(),name
        content[name]=path.read_bytes()
        if path.suffix==".png":
            continue
        text=content[name].decode("utf-8-sig")
        if name=="REPORT.html" or name.endswith(".md"):
            links=re.findall(r'(?:href|src)="([^"]+)"',text) if name.endswith(".html") else re.findall(r'\]\(([^)]+)\)',text)
            for link in links:
                if link.startswith(("http:","https:","#")):
                    continue
                local,_,anchor=link.partition("#")
                relative=(path.parent/local).resolve().relative_to(ROOT).as_posix()
                if anchor:
                    target_text=(ROOT/relative).read_text("utf8")
                    assert ('id="'+anchor+'"') in target_text or re.search(
                        r"^#+ +"+re.escape(anchor.replace("-"," "))+r" *$",target_text,re.I|re.M),(name,link)
                assert relative in FILES,(name,link)
        forbidden=r"(?<!\d)(?!(?:0\.0\.0\.0|127\.0\.0\.1)(?!\d))(?:\d{1,3}\.){3}\d{1,3}(?!\d)|#login=[A-Za-z0-9_-]{15,}"
        if re.search(forbidden,text):
            raise ValueError("Review address or login material in "+name)
        if re.search(r"(?i)C:\\Users\\|github_pat_[A-Za-z0-9_]{24,}|gh[pousr]_[A-Za-z0-9]{27,}|sk-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----",text):
            raise ValueError("Review secret-like material in "+name)
    manifest="".join(hashlib.sha256(data).hexdigest()+"  "+name+"\n" for name,data in content.items())
    content["SHA256SUMS.txt"]=manifest.encode()
    with zipfile.ZipFile(target,"x") as archive:
        for name,data in content.items():
            item=zipfile.ZipInfo("QuryAtlas/"+name,(2027,1,1,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(item,data)
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None and len(archive.namelist())==len(content)
        for name,data in content.items():
            assert archive.read("QuryAtlas/"+name)==data
    checksum=hashlib.sha256(target.read_bytes()).hexdigest()
    print(target,len(content),target.stat().st_size,checksum)


if __name__=="__main__":
    build()
