"""Qury Atlas · owner-only HTTP entry point."""
import argparse
import hashlib
import http.client
import json
import os
import re
import secrets
import sys
import threading
import time
import webbrowser
from contextlib import closing
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import execution
import permits
import operations
from storage import (BASE, DATA, VERSION, Problem, api, clean, connect, dump, exclusive,
                     initialize, now, require, transaction)

AUTH = DATA / "local-auth.sqlite3"
PORT = int(os.environ.get("ATLAS_PORT") or "18861")
LIMIT = 1450000
PUBLIC = {"/":("index.html","text/html"),"/app.js":("app.js","text/javascript"),
          "/app.css":("app.css","text/css"),"/mark.svg":("mark.svg","image/svg+xml")}
TRANSFER_SLOT=threading.BoundedSemaphore(1)
READS = {"generationStatus","officeConfigPreview","officeRead","transferPreview","transferZip","inspectTransfer","previewMerge","previewRequest","changes","calendarPreview","board","project","task","readSnapshot","zip","download","projectZip","packetZip","previewReply","officePreview","officeSample","officeReport","providerPlan"}


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def init_auth(origin):
    with closing(connect(AUTH)) as db, db:
        db.executescript("""
            BEGIN IMMEDIATE;
            CREATE TABLE IF NOT EXISTS auth(key TEXT PRIMARY KEY,kind TEXT,actor TEXT,expires INTEGER);
            DELETE FROM auth;
            CREATE TABLE IF NOT EXISTS service(origin TEXT);
            DELETE FROM service;
        """)
        db.execute("INSERT INTO service VALUES(?)",(origin,))


def issue(origin,actor="owner"):
    require(AUTH.is_file(),"Сначала запустите Atlas")
    value=secrets.token_urlsafe(32)
    with closing(connect(AUTH)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        require(db.execute("SELECT 1 FROM service WHERE origin=?",(origin,)).fetchone(),
                "Адрес экземпляра не совпал")
        db.execute("DELETE FROM auth WHERE expires<=?",(time.time(),))
        db.execute("INSERT INTO auth VALUES(?,?,?,?)",(digest(value),"once",actor,int(time.time())+300))
    return origin+"/#login="+value


def owner_session(key):
    with closing(connect(AUTH)) as db:
        return bool(db.execute("SELECT 1 FROM auth WHERE key=? AND kind='session' AND actor='owner' AND expires>?",
                               (key,time.time())).fetchone())


def identify(value,exchange=False):
    with closing(connect(AUTH)) as db, db:
        if exchange:
            db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT actor FROM auth WHERE key=? AND kind=? AND expires>?",
            (digest(value),"once" if exchange else "session",time.time())).fetchone()
        require(row,"Войдите через Start-Atlas.cmd или получите у владельца новую ссылку",401)
        if exchange:
            db.execute("DELETE FROM auth WHERE key=?",(digest(value),))
            session=secrets.token_urlsafe(32)
            db.execute("INSERT INTO auth VALUES(?,?,?,?)",
                       (digest(session),"session",row["actor"],int(time.time())+43200))
            return session
        return row["actor"]


class AtlasHTTP(ThreadingHTTPServer):
    daemon_threads=False
    # Linux retains closed HTTP sockets in TIME_WAIT. Allow immediate restarts
    # without SO_REUSEPORT or changes to Windows' exclusive binding behavior.
    allow_reuse_address=sys.platform.startswith("linux")
    slots=threading.BoundedSemaphore(12)

    def process_request(self,request,address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        request.settimeout(12)
        super().process_request(request,address)

    def process_request_thread(self,request,address):
        try:
            super().process_request_thread(request,address)
        finally:
            self.slots.release()


class Handler(BaseHTTPRequestHandler):
    server_version="QuryAtlas/"+VERSION
    sys_version=""

    def log_message(self,*args):
        pass

    def respond(self,data,status=200,kind="application/json",headers=()):
        if not isinstance(data,bytes):
            data=dump(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",kind+("" if kind=="application/zip" else "; charset=utf-8"))
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy",
            "default-src 'none'; connect-src 'self'; img-src 'self'; script-src 'self'; "
            "style-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        for name,value in headers:
            self.send_header(name,value)
        self.end_headers()
        self.wfile.write(data)

    def cookie(self,session):
        secure="; Secure" if self.server.remote else ""
        return ("Set-Cookie",f"{self.server.cookie}={session}; HttpOnly; SameSite=Strict; "
                f"Path={'/' if self.server.remote else '/api'}; Max-Age={43200 if session else 0}{secure}")

    def receive_transfer(self):
        import project_transfer
        require(self.headers.get("Transfer-Encoding") is None and
                self.headers.get_all("Content-Type")==["application/zip"],"ZIP",415)
        lengths=self.headers.get_all("Content-Length",[])
        require(len(lengths)==1 and re.fullmatch("[0-9]{1,8}",lengths[0]),"Size",411)
        size=int(lengths[0])
        require(0<size<=project_transfer.MAX_ZIP,"Максимум 37 МиБ / Maximum 37 MiB",413)
        current=SimpleCookie(self.headers.get("Cookie","")).get(self.server.cookie)
        actor=identify(current.value if current else "")
        require(actor=="owner","Только владелец / Owner only",403)
        op=self.headers.get("X-Atlas-Operation")
        require(len(self.headers.get_all("X-Atlas-Operation",[]))==1)
        require(op in ("inspectTransfer","applyTransfer","readPacket"))
        if op=="readPacket":
            import received
            require(size<=received.LIMIT,"Максимум 10 МиБ / Maximum 10 MiB",413)
        require(TRANSFER_SLOT.acquire(blocking=False),"Перенос уже идёт / Transfer busy",409)
        try:
            raw=self.rfile.read(size)
            require(len(raw)==size)
            if op=="readPacket":
                return self.respond(received.inspect(raw))
            with transaction(op=="applyTransfer") as db:
                result=api(db,actor,dict(op=op,binary=raw,seal=self.headers.get("X-Atlas-Seal"),
                                         confirmed=self.headers.get("X-Atlas-Confirm")=="yes"))
            return self.respond(result)
        finally:
            TRANSFER_SLOT.release()

    def dispatch(self):
        if self.command=="GET" and self.path=="/healthz":
            return self.respond(dict(ok=True))
        require(self.headers.get_all("Host")==[self.server.host],"Неверный узел",403)
        if self.command=="GET":
            require(self.path in PUBLIC,"Не найдено",404)
            file,kind=PUBLIC[self.path]
            return self.respond((BASE/"web"/file).read_bytes(),kind=kind)
        require(self.path=="/api","Не найдено",404)
        require(self.headers.get_all("Origin")==[self.server.origin],"Неверный источник",403)
        if self.headers.get_content_type()=="application/zip":
            return self.receive_transfer()
        require(self.headers.get_content_type()=="application/json"
                and "Transfer-Encoding" not in self.headers,"Нужен JSON",415)
        lengths=self.headers.get_all("Content-Length",[])
        require(len(lengths)==1 and re.fullmatch("[0-9]{1,7}",lengths[0]),"Нужен размер",411)
        size=int(lengths[0])
        require(0<size<=LIMIT,"Слишком большой запрос",413)
        data=json.loads(self.rfile.read(size).decode("utf-8"))
        require(isinstance(data,dict))
        dump(data).encode("utf-8")
        op=clean(data,"op",24,True)
        require(op=="attach" or size<=96*1024,"Слишком большой запрос",413)
        if op=="login":
            session=identify(clean(data,"code",100,True),True)
            return self.respond(dict(ok=True),headers=[self.cookie(session)])
        cookies=SimpleCookie(self.headers.get("Cookie",""))
        current=cookies.get(self.server.cookie)
        key=current.value if current else ""
        actor=identify(key)
        if op=="logout":
            self.server.desk.close(key)
            with closing(connect(AUTH)) as db:
                db.execute("DELETE FROM auth WHERE key=?",(digest(key),))
            return self.respond(dict(ok=True),headers=[self.cookie("")])
        if op in permits.OPS:
            require(self.server.runtime!="pilot","Пилот работает вручную / Manual pilot only",403)
            return self.respond(self.server.desk.handle(actor,key,data))
        if op=="stop":
            require(not self.server.remote and actor=="owner","Остановка недоступна",403)
            execution.shutdown()
            self.server.desk.close()
            self.respond(dict(ok=True))
            threading.Thread(target=self.server.shutdown,daemon=True).start()
            return
        require(self.server.runtime!="pilot" or op not in ("probe","execute","generationStatus"),
                "Пилот работает вручную / Manual pilot only",403)
        if op in ("operations","checkDatabase","createBackup","recoveryList","testRestore","prepareRollback"):
            return self.respond(operations.handle(self.server,actor,data,execution._fault.is_set()))
        if op=="probe":
            return self.respond(execution.probe(actor,data))
        if op in ("transferPreview","transferZip","inspectTransfer","applyTransfer"):
            require(actor=="owner","Только владелец / Owner only",403)
            require(TRANSFER_SLOT.acquire(blocking=False),"Перенос уже идёт / Transfer busy",409)
            try:
                with transaction(op not in READS) as db:
                    result=api(db,actor,data)
                if op=="transferZip":
                    return self.respond(result,kind="application/zip",
                          headers=[("Content-Disposition",'attachment; filename="atlas-transfer.zip"')])
                return self.respond(result)
            finally:
                TRANSFER_SLOT.release()
        with transaction(op not in READS) as db:
            result=api(db,actor,data)
            if op=="board":
                result["local"]=not self.server.remote
                result["runtime"]=self.server.runtime
                if execution._fault.is_set():
                    result["paused"]=True
        if op in ("task","board") and actor=="owner" and not self.server.remote:
            self.server.desk.annotate(op,result)
        if op in ("pauseAll","cancelJob","projectFlags","updateProject"):
            self.server.desk.prune()
            execution.notify()
        if op in ("zip","projectZip","packetZip"):
            name={"zip":"atlas-context.zip","projectZip":"atlas-project.zip","packetZip":"atlas-handoff.zip"}[op]
            return self.respond(result,kind="application/zip",
                                headers=[("Content-Disposition",f'attachment; filename="{name}"')])
        self.respond(result)

    def handle_http(self):
        try:
            self.dispatch()
        except Problem as exc:
            self.respond(dict(error=str(exc)),exc.status)
        except (ValueError,RecursionError,TypeError):
            self.respond(dict(error="Неверный формат запроса"),400)
        except (ConnectionError,TimeoutError):
            pass
        except Exception as exc:
            print("Request failed",type(exc).__name__,file=sys.stderr)
            self.respond(dict(error="Операция не выполнена. Обновите карточку."),500)

    do_POST=do_GET=handle_http


def serve(args,origin,qwen=None):
    remote=args.container or args.pilot
    bind=("0.0.0.0",8080) if args.container else ("127.0.0.1",0 if args.check else PORT)
    with AtlasHTTP(bind,Handler) as server:
        if args.check:
            origin="http://127.0.0.1:"+str(server.server_port)
        server.origin=origin
        server.host=urlsplit(origin).netloc
        server.remote=remote
        server.runtime="pilot" if args.pilot else ("container" if args.container else "local")
        server.cookie="__Host-qa" if remote else "qa_"+str(server.server_port)
        # New public workspaces start blank. Explicit samples and the
        # disposable browser fixtures keep their opt-in demo data.
        if not args.check and os.getenv("ATLAS_SAMPLE") not in ("en","ru"):
            os.environ.setdefault("ATLAS_EMPTY","1")
        initialize()
        operations.started()
        server.since=time.monotonic()
        server.started=now()
        init_auth(origin)
        server.desk=permits.Desk(owner_session, None if remote else qwen)
        print("Qury Atlas",VERSION,server.runtime if remote else origin,flush=True)
        if args.open:
            if not webbrowser.open(issue(origin)):
                print("Browser unavailable. Use python -B atlas.py --issue")
        try:
            server.serve_forever(poll_interval=0.25)
        except KeyboardInterrupt:
            pass
        finally:
            execution.shutdown()
            server.desk.close()
            with closing(connect(AUTH)) as db:
                db.executescript("DELETE FROM auth; DELETE FROM service;")


def verify_existing():
    """Check the local server before giving a reopened tab a login link."""
    expected=(BASE/"web"/"index.html").read_bytes()
    with closing(http.client.HTTPConnection("127.0.0.1",PORT,timeout=3)) as client:
        client.request("GET","/")
        response=client.getresponse()
        require(response.status==200
                and response.getheader("Server","").strip()==Handler.server_version
                and response.read(len(expected)+1)==expected,
                "На локальном порту отвечает другое приложение. Вход отменён.")


def main(qwen=None):
    os.umask(0o077)
    require(1024<=PORT<=65535,"ATLAS_PORT must be 1024–65535")
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    for name in ("open","serve","container","pilot","check","issue"):
        mode.add_argument("--"+name,action="store_true")
    args=parser.parse_args()
    local=f"http://127.0.0.1:{PORT}"
    origin=local
    pilot_flag=os.environ.get("ATLAS_PILOT","")
    require(pilot_flag in ("","0","1") and (pilot_flag!="1" or args.issue or args.pilot),
            "ATLAS_PILOT=1 accepts only --pilot or --issue")
    pilot=args.pilot or (args.issue and pilot_flag=="1")
    marker=DATA/".atlas-pilot"
    if not pilot:
        require(not marker.exists(),"Pilot storage requires pilot mode")
    if pilot or args.container or (args.issue and os.environ.get("ATLAS_ORIGIN")):
        origin=os.environ.get("ATLAS_ORIGIN","")
        require(re.fullmatch(r"https://[a-z0-9.-]+(?::[0-9]{1,5})?",origin)
                and urlsplit(origin).hostname,"Set ATLAS_ORIGIN to a dedicated HTTPS origin")
        if pilot:
            require(os.environ.get("ATLAS_DATA") and DATA!=BASE/"state" and not os.getenv("ATLAS_CONNECTIONS"),
                    "Pilot requires a separate ATLAS_DATA and no provider configuration")
            require(re.fullmatch(r"https://(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",origin),
                    "Pilot requires a dedicated DNS hostname on HTTPS port 443")
        else:
            require(DATA.as_posix()=="/data","Set ATLAS_DATA=/data")
    if args.issue:
        if pilot:
            require(marker.is_file() and marker.read_text("ascii")==origin,"Pilot origin mismatch")
        if origin==local:
            verify_existing()
        print(issue(origin))
        return
    if args.check:
        require(DATA.parent.name.startswith("qa-check-") and DATA.name=="state",
                "Только для временного стенда")
    entered=False
    try:
        with exclusive():
            entered=True
            if pilot:
                if not marker.exists():
                    require(all(f.name=="instance.lock" for f in DATA.iterdir()),
                            "First pilot start requires empty storage")
                    with marker.open("x",encoding="ascii") as f:
                        f.write(origin)
                require(marker.read_text("ascii")==origin,"Pilot origin mismatch")
            else:
                require(not marker.exists(),"Pilot storage requires pilot mode")
            serve(args,origin,qwen)
    except OSError:
        if not entered and args.open and AUTH.exists():
            verify_existing()
            webbrowser.open(issue(origin))
            return
        raise


if __name__=="__main__":
    try:
        main()
    except Problem as exc:
        sys.exit(str(exc))
    except OSError as exc:
        if getattr(exc,"winerror",None)==10048 or exc.errno==98:
            sys.exit(f"Port {PORT} is busy. Set ATLAS_PORT to a free port. No application was stopped.")
        sys.exit(f"Atlas unavailable. Check instance, port {PORT} and data permissions ({exc.errno}).")

