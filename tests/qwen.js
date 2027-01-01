// Appended only to a disposable loopback test build. Preview never grants a permit.
// Cancellation requires the harness to inject qwenMock=true and a fake runtime.
(async()=>{
  document.body.dataset.width=innerWidth;
  const check=(ok,name)=>{if(!ok)throw Error(name)};
  const wait=async(fn,name)=>{
    for(let n=0;n<600;n++){
      if(!busy&&fn())return;
      if($(".error")?.textContent)throw Error(name);
      await new Promise(done=>setTimeout(done,20));
    }
    throw Error(name);
  };
  const press=async s=>{await wait(()=>$(s),s);$(s).click()};
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth&&
    (!dialog.open||dialog.scrollWidth<=dialog.clientWidth+1),"overflow");
  try{
    check(["127.0.0.1","localhost","[::1]"].includes(location.hostname),"local harness only");
    check(phase==="preview"||phase==="cancel","unexpected phase");
    if(phase==="cancel")check(typeof qwenMock!=="undefined"&&qwenMock===true,"mock only");
    await wait(()=>B?.owner&&B.projects.length===1&&B.projects[0].tasks.length,"start");
    const p=B.projects[0],t=p.tasks[0];
    if(innerWidth<680&&language!=="en")await press("[data-a=lang]");
    location.hash=taskURL(p,t);
    await wait(()=>T?.t===t.t&&D?.qwen?.ready&&!T.job,"local capability");
    fits();
    await press("#qwen-panel [data-a=qwenSetup]");
    await wait(()=>formState?.op==="qwenPreview","context");
    check(!$("#editor [name=selection]:checked"),"private default");
    await press("#editor [name=selection][value=goal]");
    fits();
    await press("#editor button[type=submit]");
    await wait(()=>$("#qwen-prompt"),"preview");
    const prompt=$("#qwen-prompt").textContent;
    const input=prompt.match(/<\|im_start\|>user\n([\s\S]+?)<\|im_end\|>\n<\|im_start\|>assistant\n$/);
    check(prompt.startsWith("<|im_start|>system\n")&&input&&input[1]===JSON.stringify({goal:T.goal}),"goal only");
    const allow=$("#editor [data-a=qwenAllow]");
    check(!T.job&&allow?.type==="button"&&!allow.disabled&&!$("#editor [type=submit]")&&
      document.querySelectorAll("[data-a=qwenAllow]").length===1,"explicit permit only");
    fits();
    if(phase==="cancel"){
      check(!allow.dispatchEvent(new KeyboardEvent("keydown",{key:"Enter",bubbles:true,cancelable:true})),"implicit Enter");
      check(!$("#editor").dispatchEvent(new Event("submit",{bubbles:true,cancelable:true}))&&!busy&&!allow.disabled,"implicit submit");
      allow.click();
      check(allow.disabled,"second click blocked");
      await wait(()=>T?.job?.kind==="qwen"&&T.job.state==="running"&&T.job.phase==="queued","queued");
      const id=T.job.id;
      await press("#qwen-panel [data-a=qwenCancel]");
      await wait(()=>T?.job?.id===id&&T.job.state==="settled","stopped");
      const events=D.events.filter(e=>e.meta?.id===id);
      check(events.filter(e=>e.kind==="execute").length===1&&
        events.some(e=>e.kind==="settle"&&e.meta.reason==="cancelled")&&
        !events.some(e=>e.kind==="jobResult")&&!$("[data-a=qwenSetup]")&&
        $("#qwen-panel [role=status]")?.textContent===qwenStopped("cancelled"),"cancelled once");
      fits();
    }
    document.body.dataset.test="qwen-ok";
  }catch(err){document.body.dataset.test="failed "+err.message}
})();
