// Browser checks run only inside a disposable copy, with local sample data.
(async()=>{
  const check=(v,m)=>{if(!v)throw Error(m)};
  document.body.dataset.width=innerWidth;
  const wait=async(fn,msg)=>{
    for(let n=0;n<600;n++){
      if(!busy&&fn())return;
      if($(".error")?.textContent)throw Error($(".error").textContent);
      await new Promise(done=>setTimeout(done,20));
    }
    throw Error(msg);
  };
  const press=async s=>{await wait(()=>$(s),s);$(s).click()};
  const click=(a,k)=>press('[data-a="'+a+'"]'+(k?'[data-k="'+k+'"]':''));
  const submit=()=>press('#editor button[type="submit"]');
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth&&(!dialog.open||dialog.scrollWidth<=dialog.clientWidth+1),"overflow");
  const pick=(el,v)=>{el.value=v;el.dispatchEvent(new Event("change",{bubbles:true}))};
  try{
    await wait(()=>B?.projects.length===1,"start");
    const p=B.projects[0],t=p.tasks[0];
    if(phase==="office"){
      location.hash=projectURL(p,"office");
      await click("officeConfigure");
      const raw=JSON.stringify({schema:"atlas-office-read/1",mode:"read-only",project:p.p,source:"office-b",scope:"demo-scope-b"});
      const transfer=new DataTransfer();
      transfer.items.add(new File([raw],"sample.json",{type:"application/json"}));
      $("#editor input[type=file]").files=transfer.files;
      await submit();
      await wait(()=>formState?.op==="officeConfigApply","config preview");fits();
      await submit();
      await wait(()=>D?.officeChannel?.next===1,"config apply");
      await click("officeRead","1");
      await wait(()=>$("#office-filter"),"queue");fits();
      const decisions=[...document.querySelectorAll("[name=officeDecision]")];
      check(decisions.length>1&&decisions.every(x=>x.value==="deferred"),"defer default");
      pick(decisions[0],"accepted");
      pick($("#office-filter"),"accepted");
      check(document.querySelectorAll("[data-office-change]:not([hidden])").length===1,"filter");fits();
      await submit();
      await wait(()=>D.officeChannel?.history[0]?.deferred.length===decisions.length-1,"deferred saved");
      await click("officeRead","1");
      await wait(()=>$("#office-filter"),"resumed");
      check(document.querySelectorAll("[name=officeDecision]").length===decisions.length-1,"remaining");
      document.body.dataset.test="queue-ok";return;
    }
    if(innerWidth<680)await click("lang");
    location.hash=taskURL(p,t);
    await click("generationStatus");
    await wait(()=>$("#gen-raw"),"capabilities");
    const raw=$("#gen-raw");
    const doc=JSON.parse(raw.value);
    check(doc.network===false&&doc.limits.memoryMiB===2048,"offline");
    $(".gen-document").open=true;
    raw.value=JSON.stringify({...doc,network:true});
    await click("generationInspect");
    await wait(()=>$("#gen-report")?.textContent.includes("network"),"network rejected");
    raw.value=JSON.stringify(doc,null,2);
    await click("generationInspect");
    await wait(()=>$("#gen-report").textContent&&!$("#gen-report").textContent.includes("network"),"caps");
    fits();
    if(phase==="capabilities")return;
    $(".gen-document").open=false;
    check(!document.querySelector("[name=selection]:checked"),"default private");
    await press("[name=selection][value=goal]");
    await submit();await wait(()=>$(".gen-text"),"preview");fits();
    check(Object.keys(JSON.parse($(".gen-text").textContent)).join()==="goal","field list");
    if(phase==="preview")return;
    await submit();
    await wait(()=>T?.job?.kind==="contract","one permit");
    location.hash="queue";
    await wait(()=>$("#generation-queue"),"queue");
    await click("generationCancel");
    await wait(()=>!$("#generation-queue"),"stop");
    location.hash=taskURL(p,t);
    await wait(()=>T?.job?.state==="settled","settled");fits();
    document.body.dataset.test="contract-ok";
  }catch(e){document.body.dataset.test="failed "+e.message}
})();
