// Runs only inside the isolated application created by check_browser.py.
(async()=>{
  document.body.dataset.width=innerWidth;
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const wait=async(f,label)=>{
    for(let i=0;i<450;i++){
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
  const pick=(key,choice)=>press('[name="pick-'+key+'"][value="'+choice+'"]');
  const submit=()=>press('#editor button[type="submit"]');
  try{
    const narrow=innerWidth<600;
    await wait(()=>!!$(".tiles"),"home");
    if(!narrow||mergeFixture.preview){
      location.hash="task/P-STUDIO/T-101";
      await wait(()=>T?.t==="T-101","task");
      await press('[data-a="previewReply"]');
      const json=JSON.stringify(mergeFixture.reply).replace('"floor":"2"','"floor":12.0');
      const files=new DataTransfer();
      files.items.add(new File([json],"reply.json",{type:"application/json"}));
      $("#editor input[type=file]").files=files.files;
      await submit();
      await wait(()=>!!$(".merge-head"),"preview");fits();
      check(document.querySelectorAll(".merge-row.conflict").length===2,"two conflicts");
      check(!!$(".merge-row.unknown")&&!$(".merge-row.protected input")&&!!$(".merge-row.owner"),"types");
      await pick("title","keep");
      await pick("due","defer");
      if(mergeFixture.preview){dialog.scrollTop=0;return}
      await pick("next","accept");await pick("result","accept");
      $('[name="comment"]').value="Уточнить дату";
      await submit();
      await wait(()=>!dialog.open&&!!$('[data-a="resumeMerge"]'),"deferred");fits();
      check(T.title.includes("северную")&&T.due==="2030-05-12"&&T.version==="plan-2"&&T.result_version==="plan-1"&&T.next==="Вычитать подписи","accepted");
      check(D.decisions[0].state==="cancelled","old decision");
      await press('nav [href="#plan"]');
      await press('[data-a="horizon"][data-k="owner"]');
      await wait(()=>!!$('.rq-plan [href*="/review-"]'),"map");fits();
      document.body.dataset.test="merge-ok";
    }else{
      await press('[data-a="lang"]');
      await press('nav [href="#requests"]');
      await press(".mq-row");
      await wait(()=>!!$(".rq-selected"),"selection");fits();
      await press('[data-a="resumeMerge"]');
      await wait(()=>!!$(".merge-head"),"reopened");fits();
      check(document.querySelectorAll(".merge-pick").length===1,"resolved rows reopened");
      await pick("due","accept");
      const override=$(".merge-permit input");
      check(override.required&&!$("#editor").checkValidity(),"override required");
      override.click();await submit();
      await wait(()=>!dialog.open&&T.due==="2030-05-15","conflict resolved");fits();
      const length=D.events.length;
      const replay=await api("previewMerge",{p:P.p,t:T.t,raw:JSON.stringify(mergeFixture.reply).replace('"floor":"2"','"floor":12.0')});
      check(replay.state==="duplicate"&&D.events.length===length,"repeat");
      await press('[data-a="undoMerge"]');await submit();
      await wait(()=>!dialog.open&&T.due==="2030-05-12","undo");fits();
      check(!$('[data-a="resumeMerge"]')&&T.next==="Вычитать подписи"&&T.decision==="Северный вход","undo scope");
      await press('nav [href="#changes"]');
      await press('[href="#changes/P-STUDIO"]');
      await wait(()=>$('[data-kind="replyMerge"]')&&$('[data-kind="replyUndo"]'),"feed");fits();
      document.body.dataset.test="merge-restart-ok";
    }
  }catch(e){document.body.dataset.test="failed "+e.message}
})();
