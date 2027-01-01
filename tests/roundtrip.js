// Disposable browser copies only. Pass actual downloaded bytes to the next installation.
(async()=>{
  document.body.dataset.width=innerWidth;
  const {step,content,sha}=roundTrip;
  const check=(ok,m)=>{if(!ok)throw Error(m)};
  const wait=async(fn,m)=>{
    for(let i=0;i<650;i++){
      if(!busy&&fn())return;
      if($(".error")?.textContent)throw Error($(".error").textContent);
      await new Promise(r=>setTimeout(r,20));
    }
    throw Error(m);
  };
  const press=async s=>{await wait(()=>$(s),s);$(s).click()};
  const action=a=>press('[data-a="'+a+'"]');
  const submit=()=>press('#editor button[type="submit"]');
  const write=(k,v)=>$('#editor [name="'+k+'"]').value=v;
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth&&(!dialog.open||dialog.scrollWidth<=dialog.clientWidth+1),"overflow");
  const pick=(bytes,name)=>{
    const x=new DataTransfer();
    x.items.add(new File([bytes],name));$('#editor input[type="file"]').files=x.files;
  };
  let download;
  saveBlob=blob=>{download=blob};
  const collect=async()=>{
    check(download?.size>0,"no download");
    document.body.dataset.saved=btoa(String.fromCharCode(...new Uint8Array(await download.arrayBuffer())));
  };
  try{
    if(step==="return"){
      await wait(()=>B?.projects.length===1,"primary");
      const p=B.projects[0],t=p.tasks[0];
      location.hash=taskURL(p,t);
      await wait(()=>T?.t===t.t,"card");
      await action("previewReply");
      pick(Uint8Array.from(atob(content),v=>v.charCodeAt(0)),"reply.json");
      await submit();
      await wait(()=>$(".merge-head"),"review");fits();
      for(const field of ["result","next","due"])await press('[name="pick-'+field+'"][value="accept"]');
      await submit();
      await wait(()=>T?.next==="Check sight lines"&&T.due==="2031-05-12","merge");
      check(T.result==="Six lamps verified"&&T.decision==="Six lamps"&&D.decisions[0].state==="cancelled","record");
      document.body.dataset.test="returned";return;
    }
    await wait(()=>$(".launch"),"first screen");fits();
    if(step==="origin"){
      await action("firstProject");
      write("name","Lantern workshop");write("title","Light the reading room");write("goal","Use the approved plan");
      await submit();
      await wait(()=>T?.title==="Light the reading room","first card");
      await action("attach");pick("6 lamps","light.txt");await submit();
      await wait(()=>T.files?.length===1,"file");
      for(const [i,value] of ["Four lamps","Six lamps"].entries()){
        await action("decision");write("text",value);write("version","plan-"+(i+1));
        if(i){write("supersedes",D.decisions[0].id);await action("useFile")}
        await submit();await wait(()=>T.decision===value,"decision");
      }
      await action("makePacket");await press('#editor [name="files"]');await submit();
      await wait(()=>$("#sent-packet"),"ZIP saved");await collect();
      document.body.dataset.test="sent";return;
    }
    await action("lang");
    await action("readPacket");
    pick(Uint8Array.from(atob(content),v=>v.charCodeAt(0)),"handoff.zip");write("checksum",sha);
    await submit();await wait(()=>$(".received"),"received");fits();
    check($(".received-decision p").textContent==="Six lamps"&&$(".retired p").textContent==="Four lamps","cancelled");
    await action("evidenceDownload");check((await download.text())==="6 lamps","bytes");
    write("source","Lighting review");write("text","Six lamps verified");
    if(step==="preview"){dialog.scrollTop=0;return}
    await press(".reply-input summary");write("next","Check sight lines");write("due","2031-05-12");
    await submit();await wait(()=>download?.type==="application/json","reply");
    await collect();check(B.projects.length===0,"no project created");document.body.dataset.test="replied";
  }catch(e){document.body.dataset.test="failed "+e.message}
})();
