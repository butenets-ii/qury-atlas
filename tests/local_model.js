// Injected only into a disposable Atlas copy by check_browser.py.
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
    await wait(()=>B?.projects.length===1,"project");
    const p=B.projects[0],t=p.tasks[0];
    if(localStep==="office"){
      location.hash=projectURL(p,"office");
      await click("officeDemo","1");
      await wait(()=>$(".diff-caption"),"review 1");fits();
      await click("pickClean");await submit();
      await wait(()=>D.office?.revision===1,"receipt");
      await click("officeDemo","3");
      await wait(()=>$(".diff-caption"),"review 2");fits();
      check($(".diff-caption").textContent.includes(t.t)===false,"unexpected mapping");
      check($(".diff-caption").textContent.includes(D.office.items[0].t),"link");
      document.body.dataset.test="office-ok";return;
    }
    if(innerWidth<680)await click("lang");
    location.hash=taskURL(p,t);
    await wait(()=>T?.t===t.t&&$(".local-box"),"card");
    if(localStep==="desktop"){
      await wait(()=>$(".local-quote"),"result");fits();return;
    }
    if(!P.localModel.limit){
      await click("localSettings");$('[name="limit"]').value=1;
      await submit();await wait(()=>P.localModel.limit===1,"limit");
    }
    await click("localPreview");
    await wait(()=>$(".local-review"),"preview");
    fits();
    check($(".trial-fields").textContent.includes("третьем зале"),"input");
    check(!$("#editor").textContent.includes("мягкий свет"),"private decision");
    if(localStep==="mobile")return;
    await submit();
    await wait(()=>T.job?.kind==="local","approval");fits();
    check(P.localModel.held+P.localModel.spent===1&&T.job.reserve===0,"balance");
    document.body.dataset.test="local-ok";
  }catch(e){document.body.dataset.test="failed "+e.message}
})();
