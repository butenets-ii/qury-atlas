"""Read one handoff in memory. Never extract members or look up local projects."""
import base64
import io
import re
import struct
import zipfile
import zlib

import handoff
import storage as st
from project_transfer import decode, sha
from transfer_validation import MIB, attachment, identifier, integer, keys, when

LIMIT = 10*MIB
INVALID = "Нужен исходный ZIP из «Пакет передачи» / Select the original Handoff packet ZIP"
CORE = ("ASSIGNMENT.txt","context.json","report.json","reply.json")
HASHES = "SHA256SUMS.txt"


def check(ok):
    st.require(ok,INVALID)


def members(raw):
    # A small ordinary ZIP with contiguous local records, no paths from the sender.
    check(22 < len(raw) <= LIMIT)
    sig,disk,start,n,total,size,offset,comment=struct.unpack("<4s4H2IH",raw[-22:])
    check(sig==b"PK\x05\x06" and not (disk or start or comment) and n==total and 5<=n<=13)
    check(size<=n*96 and offset+size==len(raw)-22 and raw[-42:-38]!=b"PK\x06\x07")
    out={}
    pos=0
    with zipfile.ZipFile(io.BytesIO(raw),allowZip64=False) as z:
        check(len(z.infolist())==n and z.start_dir==offset)
        for item in z.infolist():
            name=item.filename
            check(name==item.orig_filename and name not in out and item.header_offset==pos)
            check(name in (*CORE,HASHES) or re.fullmatch(r"evidence/F-[0-9A-F]{10}\.(?:txt|md|log|csv|json|png|jpe?g|pdf)",name))
            check(not (item.flag_bits or item.extra or item.comment) and item.create_system in (0,3)
                  and item.external_attr==0o600<<16 and item.compress_type==zipfile.ZIP_DEFLATED)
            cap={HASHES:4096,"report.json":512*1024,"context.json":128*1024,"reply.json":4096}.get(name,MIB)
            check(0<item.file_size<=cap and 0<item.compress_size<=MIB+4096)
            # Check both header copies, then bound inflation independently of the central directory.
            local=struct.unpack_from("<4s5H3I2H",raw,pos)
            check(local[0]==b"PK\x03\x04" and local[2:4]==(0,8)
                  and local[6:]==(item.CRC,item.compress_size,item.file_size,len(name),0))
            pos+=30
            check(raw[pos:pos+len(name)]==name.encode("ascii"))
            pos+=len(name)
            stream=zlib.decompressobj(-15)
            body=stream.decompress(raw[pos:pos+item.compress_size],item.file_size+1)
            check(stream.eof and not stream.unused_data and not stream.unconsumed_tail
                  and len(body)==item.file_size and zlib.crc32(body)==item.CRC)
            out[name]=body
            pos+=item.compress_size
    check(pos==offset and sum(map(len,out.values()))<=LIMIT)
    manifest=out.pop(HASHES)
    check(manifest=="".join(sha(b)+"  "+k+"\n" for k,b in out.items()).encode())
    return out


def decision_history(rows,ctx):
    check(type(rows) is list)
    projected=[]
    alive=set()
    last=0
    for row in rows:
        i=row["id"]
        check(integer(i) and i>last)
        when(row["at"])
        last=i
        prev=row["supersedes"]
        if prev is not None:
            check(integer(prev) and prev in alive)
            alive.remove(prev)
        alive.add(i)
        st.clean(row,"version",100)
        st.clean(row,"text",2000,True)
        ref=st.clean(row,"evidence",500)
        if ref.startswith("F-"):
            check(re.fullmatch("F-[A-F0-9]{10}",ref))
        else:
            st.url(ref)
        projected.append(dict(id=i,kind="decision",body=row["text"],at=row["at"],meta=row))
    check(handoff.decisions(projected)==rows)
    check(ctx["decision"]==(rows[-1]["text"] if rows else ""))


def review(raw):
    parts=members(raw)
    c=decode(parts["context.json"])
    r=decode(parts["report.json"])
    required=set("format project p t title rev status profile role model run goal criteria summary facts limits version decision result result_source questions next parent deps links".split())
    report=set("format review projectRev packetId lang p t created run profile role model version snapshot sourceRev replyRev files decisions".split())
    check(type(c) is dict and required<=c.keys()<=required|{"priority","due"})
    check(type(r) is dict and report<=r.keys()<=report|{"office"})
    check(c["format"]=="qury-atlas/2" and r["format"]==handoff.PACKET and integer(r["review"]) and r["review"]==1)
    if "office" in r:
        import office
        o=r["office"]
        keys(o,"source scope revision build id title status evidence")
        check(office.matches("office-[a-z][a-z0-9]{0,16}",o["source"])
              and office.matches("[a-z][a-z0-9-]{7,47}",o["scope"])
              and integer(o["revision"],0) and o["revision"]<2**31
              and (not o["build"] or office.matches(r"[0-9]{1,6}(?:\.[0-9]{1,6}){2}",o["build"]))
              and type(o["build"]) is str and office.matches("TASK-[1-9][0-9]{0,8}",o["id"])
              and office.matches(office.TITLE,o["title"]) and o["status"] in ("queued","active","blocked","review","done")
              and office.matches("(?:TEST|LOG|BUILD|CHECK)-[1-9][0-9]{0,8}@[0-9a-f]{64}",o["evidence"]))
    check(r["lang"] in ("ru","en") and r["profile"] in st.PROFILES and c["status"] in st.STATES)
    for key,prefix in (("p","P"),("t","T"),("packetId","H")):
        identifier(r[key],prefix)
    check(all(integer(r[key]) for key in ("run","snapshot","projectRev","sourceRev","replyRev")))
    check(integer(c["rev"]) and integer(c["run"]) and r["sourceRev"]==c["rev"]
          and r["replyRev"]==c["rev"]+1)
    when(r["created"])
    check(all(r[k]==c[k] for k in ("p","t","profile","role","run","version","model")))
    st.task_fields(dict(c,status=st.STATES[0]))
    st.clean(c,"project",65,True)
    for ref in [c["parent"],*c["deps"]]:
        if ref:
            identifier(ref,"T")
    for key in ("model","result_source","result","decision"):
        st.clean(c,key,16000)
    check(c==st.shared_brief(c))
    decision_history(r["decisions"],c)
    check(type(r["files"]) is list and len(r["files"])<=8)
    check(list(parts)==[*CORE,*(f["path"] for f in r["files"])])
    check(len({f["id"] for f in r["files"]})==len(r["files"]))
    checked=[]
    for f in r["files"]:
        keys(f,"name id size sha256 path")
        path="evidence/"+f["id"]+"."+f["name"].rsplit(".",1)[-1].lower()
        check(path==f["path"] and integer(f["size"]) and f["size"]==len(parts[path]))
        attachment(f,parts[path],rehearsal=True)
        if path.endswith((".txt",".md",".csv",".json",".log")):
            check(b"\0" not in parts[path])
        checked.append(dict(f,content=base64.b64encode(parts[path]).decode("ascii")))
    # Regenerate the human brief and blank reply. Never trust a supplied
    # reply destination, language label or changed assignment text.
    check(all(parts[k]==v for k,v in handoff.packet_members(r,c).items()))
    return dict(context=c,decisions=r["decisions"],reply=decode(parts["reply.json"]),
                office=r.get("office"),files=checked,sha256=sha(raw),created=r["created"])


def inspect(raw):
    try:
        return review(raw)
    except (st.Problem,ValueError,KeyError,IndexError,TypeError,UnicodeError,RecursionError,
            AttributeError,OverflowError,struct.error,zlib.error,zipfile.BadZipFile,EOFError,NotImplementedError):
        raise st.Problem(INVALID) from None
