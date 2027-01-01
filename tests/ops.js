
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
    const first=!D.office;
    if(first&&!phone){
      await action("officeDemo");
      await wait(()=>formState?.op==="officeApply"&&!!$("#editor .office-row"),"preview");
      check(P.tasks.length===2,"preview must not write");
      fits();
      await submit();
      await wait(()=>!dialog.open&&D?.office,"applied");
    }
    check(D.office.items.length===2&&P.tasks.length===4&&D.office.source==="office-a","restart state");
    fits();
    const id=D.office.items[0].t,title="Резерв · сверить контрольную сумму";
    if(first){
      await click(".office-row a");
      await wait(()=>T?.t===id&&D?.office?.id==="TASK-101","card");
      await action("edit");
      await wait(()=>!!$('#editor [name=due]'),"due");
      $('#editor [name=title]').value=title;
      $('#editor [name=due]').value=dateKey(new Date());
      await submit();
      await wait(()=>!dialog.open&&T.title===title&&T.due,"local change");
      document.body.dataset.test="prepared";return;
    }
    if(!phone){
      await click('[data-a=officeDemo][data-k="3"]');
      await wait(()=>formState?.op==="officeApply"&&!!$(".conflicted"),"review");
      check(!$(".delta input:checked")&&$(".conflicted").textContent.includes(title),"opt in");fits();
      await action("pickClean");
      await click('[name=accepted][value="TASK-101.evidence"]');
      check(document.querySelectorAll(".delta input:checked").length===3,"selection");
      await submit();
      await wait(()=>!dialog.open&&D.office?.revision===2,"decision");
    }
    const receipt=await api("officeReport",{p:P.p});
    check(receipt.reviews===2&&receipt.accepted===7&&receipt.rejected===2&&receipt.conflicts===1,"receipt");
    check(D.office.items[0].t===id&&D.office.items[0].evidence.startsWith("TEST-101@"),"identity & proof");
    location.hash="plan";
    await wait(()=>!!$(".horizons"),"map");
    await click('[data-a=horizon][data-k=week]');
    const sel=$("#projectFilter");sel.value="P-STUDIO";sel.dispatchEvent(new Event("change",{bubbles:true}));
    check($(".commitment .task-link")?.textContent===title&&$(".commitment").textContent.includes(id),"commitment");
    fits();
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
