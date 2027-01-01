
// Appended to a disposable build by check_browser.py --operations.
(async()=>{
  document.body.dataset.width=innerWidth;
  const check=(ok,label)=>{if(!ok)throw Error(label)};
  const wait=async (f,label)=>{
    for(let n=0;n<450;n++){
      if(!busy&&f())return;
      await new Promise(done=>setTimeout(done,18));
    }
    throw Error(label+" "+($(".error")?.textContent||""));
  };
  const click=async sel=>{await wait(()=>$(sel),sel);$(sel).click()};
  const submit=()=>click("#editor [type=submit]");
  const action=id=>click('[data-a="'+id+'"]');
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth&&
    (!dialog.open||dialog.scrollWidth<=dialog.clientWidth+2),"overflow");
  try{
    await wait(()=>!!$(".tiles"),"start");
    const phone=innerWidth<600;
    if(phone){await action("lang");await wait(()=>document.documentElement.lang==="en","English")}
    location.hash="project/P-STUDIO/office";
    await wait(()=>P?.p==="P-STUDIO"&&!!$(".tabs"),"source");
    if(!phone){
      await action("officeDemo");
      await wait(()=>formState?.op==="officeApply"&&!!$("#editor .office-row"),"preview");
      check(P.tasks.length===2,"preview must not write");
      fits();
      await submit();
      await wait(()=>!dialog.open&&D?.office,"applied");
    }
    check(D.office.items.length===2&&P.tasks.length===4&&D.office.source==="office-a","restart state");
    fits();
    if(!phone){
      await click(".office-row a");
      await wait(()=>!!T&&D?.office?.id==="TASK-101","card");
      check(!!$(".office-ref")&&T.model==="manual","card source");
      await action("makePacket");
      await wait(()=>!!$('#editor [name=includeOffice]'),"opt in");
      check(!$('#editor [name=includeOffice]').checked,"metadata default");
      await action("close");
      location.hash="project/P-STUDIO/team";
      await wait(()=>!!$(".plan"),"provider planner");
      await action("planLocal");
      await wait(()=>!!$("#editor pre"),"local contract");
      check($("#editor pre").textContent.includes("atlas-local-plan/1"),"contract");
      await action("close");
    }
    if(phone){
      location.hash="project/P-FIELD/office";
      await wait(()=>P?.p==="P-FIELD"&&!!$(".office-empty"),"second office");
      const packet=await api("officeSample",{p:P.p,index:2});
      await action("officeFile");
      await wait(()=>!!$("#editor [name=file]"),"upload");
      const dt=new DataTransfer();
      dt.items.add(new File([packet.raw],"sample.json",{type:"application/json"}));
      $("#editor [name=file]").files=dt.files;
      $("#editor [name=sha256]").value=packet.sha256;
      await submit();
      await wait(()=>formState.op==="officeApply","file preview");fits();
      await submit();
      await wait(()=>D.office?.source==="office-b"&&!dialog.open,"second source");
      check(D.office.items.length===1,"scope");
    }
    await action("system");
    await wait(()=>!!$(".ops"),"operations");
    if(!phone){
      await action("checkDatabase");
      await wait(()=>!!$(".ops .op-ok"),"integrity");
      await action("backupForm");
      await submit();
    }
    await wait(()=>$(".ops code")?.textContent.includes("SHA-256"),"backup");
    fits();
    check(!performance.getEntriesByType("resource").some(r=>new URL(r.name).origin!==location.origin),"network");
    document.body.dataset.test=phone?"ops-restart-ok":"ops-ok";
  }catch(e){document.body.dataset.test="FAIL "+e.message}
})();
