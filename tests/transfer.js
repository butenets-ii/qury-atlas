// Injected only into the disposable test application. No network beyond its own /api.
(async()=>{
  document.body.dataset.width=innerWidth;
  const x=transferFixture;
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const wait=async(f,label)=>{
    for(let i=0;i<500;i++){
      if(!busy&&f())return;
      await new Promise(resolve=>setTimeout(resolve,18));
    }
    throw Error(label+" "+($(".error")?.textContent||""));
  };
  const press=async sel=>{await wait(()=>$(sel),sel);$(sel).click()};
  const fits=()=>{
    check(document.documentElement.scrollWidth<=innerWidth,"overflow");
    if(dialog.open)check(dialog.scrollWidth<=dialog.clientWidth+1,"dialog overflow");
  };
  const submit=()=>press('#editor button[type="submit"]');
  try{
    await wait(()=>!!$(".tiles"),"home");
    if(innerWidth<600)await press('[data-a="lang"]');
    if(x.step==="export"){
      location.hash="project/"+x.p+"/tasks";
      await press('[data-a="transferPreview"]');
      await wait(()=>$('.move-review[data-state="export"]'),"export preview");fits();
      check($(".move-hash code").textContent===x.sha&&!$("#editor").checkValidity(),"consent");
      let zip;
      saveBlob=blob=>{zip=blob};
      await press('[name="consent"]');await submit();
      await wait(()=>!!zip,"download");
      check(zip.type==="application/zip"&&zip.size>100,"bytes");
      document.body.dataset.test="export-ok";return;
    }
    const file=new File([Uint8Array.from(atob(x.content),c=>c.charCodeAt(0))],"project.zip",{type:"application/zip"});
    await press('[data-a="inspectTransfer"]');
    const transfer=new DataTransfer();transfer.items.add(file);
    $("#editor input[type=file]").files=transfer.files;
    $("#editor input[name=checksum]").value=x.sha;
    await submit();
    await wait(()=>!!$(".move-review"),"preview");fits();
    check($(".move-hash code").textContent===x.sha,"sha");
    if(x.step==="restored"){
      check($(".move-review").dataset.state==="same"&&!$("#editor button[type=submit]"),"repeat");
      await press('[data-a="close"]');
      location.hash="task/"+x.p+"/"+x.t;
      await wait(()=>T?.t===x.t,"task");fits();
      check(T.due==="2030-10-17"&&D.decisions[0].evidence===x.f&&T.decision==="North door","references");
      check((await api("download",{p:x.p,t:x.t,id:x.f})).content==="TW9zYWlj","file");
      await api("note",{...ident(),text:"Changed locally"});
      const conflict=await uploadProject("inspectTransfer",{file});
      check(conflict.state==="conflict","conflict");
      document.body.dataset.test="restored-ok";return;
    }
    check($(".move-review").dataset.state==="new"&&B.projects.length===1,"read-only preview");
    if(x.step==="preview")return;
    await press('[name="consent"]');await submit();
    await wait(()=>$(".move-hash")&&!$(".move-review")&&B.projects.length===2,"commit");
    check(B.projects.some(p=>p.p===x.p&&p.paused&&p.tasks.length===2),"paused");
    await press('#editor a[href^="#project/"]');
    await wait(()=>P?.p===x.p,"project");fits();
    document.body.dataset.test="import-ok";
  }catch(e){document.body.dataset.test="failed "+e.message}
})();
