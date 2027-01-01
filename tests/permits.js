// Disposable browser fixture. Only local, deterministic checks are offered.
(async()=>{
  document.body.dataset.width=innerWidth;
  const check=(v,m)=>{if(!v)throw Error(m)};
  const wait=async(fn,m)=>{
    for(let n=0;n<500;n++){
      if(!busy&&fn())return;
      if($(".error")?.textContent)throw Error($(".error").textContent);
      await new Promise(done=>setTimeout(done,20));
    }
    throw Error(m);
  };
  const press=async s=>{await wait(()=>$(s),s);$(s).click()};
  const click=(a,k)=>press('[data-a="'+a+'"]'+(k?'[data-k="'+k+'"]':''));
  const submit=()=>press('#editor button[type="submit"]');
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth&&(!dialog.open||dialog.scrollWidth<=dialog.clientWidth+1),"overflow");
  try{
    await wait(()=>B?.projects.length===1,"first project");
    const p=B.projects[0],t=p.tasks[0];
    if(innerWidth<680)await click("lang");
    location.hash=taskURL(p,t);
    await wait(()=>T?.t===t.t&&$(".trial-box"),"card");
    if(!P.trial.enabled.length){
      await click("trialSettings");
      await press('[name="enabled"][value="fixture-a"]');await press('[name="enabled"][value="fixture-b"]');
      $('[name="limit"]').value=10;
      await submit();await wait(()=>P.trial.enabled.length===2,"settings");
    }
    fits();
    if(trialStep==="desktop")return;
    await click("trialPreview","fixture-b");
    await wait(()=>$(".trial-review"),"preview");
    check($(".trial-fields").textContent.includes("gallery-2"),"version");fits();
    if(trialStep==="mobile")return;
    await submit();
    await wait(()=>T.job?.state==="running","approval");fits();
    check(P.trial.held===2&&T.job.reserve===0,"units");
    location.hash="queue";
    await wait(()=>$("#trial-queue"),"queue");fits();
    await click("trialCancel");
    await wait(()=>!$("#trial-queue")&&B.projects[0].trial.held===0,"cancel");
    location.hash=taskURL(p,t);
    await wait(()=>T?.job?.state==="settled","settled");
    check(!T.result&&!$('[data-a="trialPreview"]'),"duplicate");
    document.body.dataset.test="trial-ok";
  }catch(e){document.body.dataset.test="failed "+e.message}
})();
