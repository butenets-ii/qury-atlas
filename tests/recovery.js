// Runs only in disposable browser fixtures with synthetic projects.
(async()=>{
  document.body.dataset.width=innerWidth;
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const wait=async selector=>{
    for(let i=0;i<800;i++){
      if(!busy&&$(selector))return $(selector);
      if($(".error")?.textContent)throw Error($(".error").textContent);
      await new Promise(resolve=>setTimeout(resolve,18));
    }
    throw Error(selector);
  };
  const press=async selector=>(await wait(selector)).click();
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth&&dialog.scrollWidth<=dialog.clientWidth+1,"overflow");
  try{
    await wait(".tiles");
    if(innerWidth<600)await press('[data-a="lang"]');
    await press('[data-a="system"]');
    await press('[data-a="recoveryList"]');
    if(recoveryCase==="restart"){
      await wait(".recovery .move-hash");
      check($(".move-hash code").textContent==="rollback-ready/atlas.sqlite3","stage");
      fits();document.body.dataset.test="restart-ok";return;
    }
    await press('[data-a="testRestore"]');
    await wait('[data-check="verified"]');
    fits();
    const r=formState.record.report;
    check(r.counts.projects===2&&r.counts.files===1&&r.counts.decisions===1&&r.live.tasks===5&&r.counts.tasks===4,"counts");
    if(recoveryCase==="preview")return;
    let download;
    saveBlob=blob=>{download=blob};
    await press('[data-a="saveRecovery"]');
    const contents=JSON.parse(await download.text());
    check(!contents.seal&&contents.sha256===r.sha256&&!JSON.stringify(contents).includes("route.txt"),"report");
    await press('#editor button[type="submit"]');
    await wait('[data-check="prepared"]');
    check(!$("#editor button[type=submit]")&&formState.record.report.ready.ok,"prepared");
    fits();document.body.dataset.test="prepared-ok";
  }catch(e){document.body.dataset.test="failed "+e.message}
})();
