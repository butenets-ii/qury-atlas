
// Executed only inside the synthetic copy served by the Windows launcher test.
(async()=>{
  document.body.dataset.width=innerWidth;
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const wait=async(f,label)=>{
    for(let i=0;i<410;i++){
      if(!busy&&f())return;
      await new Promise(resolve=>setTimeout(resolve,20));
    }
    throw Error(label+" "+($(".error")?.textContent||""));
  };
  const press=async sel=>{await wait(()=>$(sel),sel);$(sel).click()};
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth,"overflow");
  const action=async key=>{
    await press('[data-a="rqAction"][data-k="'+key+'"]');
    await wait(()=>dialog.open,"dialog");fits();
  };
  const submit=async status=>{
    await press('#editor button[type="submit"]');
    await wait(()=>!dialog.open&&D?.requests?.[0]?.status===status,status);
  };
  try{
    const narrow=innerWidth<600;
    await wait(()=>!!$(".tiles"),"home");
    if(narrow)await press('[data-a="lang"]');
    if(!narrow){
      location.hash="task/P-STUDIO/T-101";
      await wait(()=>T?.t==="T-101","card");fits();
      await action("open");
      const packet={format:"atlas-owner-request/1",context:D.requestContext,
        proposal:{question:"Как вести маршрут?",arguments:"Вход в первом зале",alternatives:["Слева","Справа","По кругу"],
        consequences:"Меняется порядок",action:"Наметить путь",scope:"Только схема",evidence:"Схема 3",independent:"Проверить тексты"}};
      const transfer=new DataTransfer();
      transfer.items.add(new File([JSON.stringify(packet)],"question.json",{type:"application/json"}));
      $("#rqFile").files=transfer.files;
      $("#rqFile").dispatchEvent(new Event("change",{bubbles:true}));
      await wait(()=>formState.record.source==="file","preview");
      check(!D.requests.length,"preview wrote");
      await submit("pending");
      await press('nav [href="#plan"]');
      await press('[data-a="horizon"][data-k="owner"]');
      await wait(()=>$(".rq-next"),"independent step");fits();
    }
    await press('nav [href="#requests"]');
    await wait(()=>$(".rq-item"),"queue");fits();
    $("#search").value="маршрут";
    $("#search").dispatchEvent(new Event("input",{bubbles:true}));
    check(document.querySelectorAll(".rq-item").length===1,"search");
    await press(".rq-item");
    await wait(()=>$(".rq-selected")&&T?.t==="T-101","exact request");fits();
    if(!narrow){
      await action("clarify");
      $('[name="comment"]').value="Сколько залов?";
      await submit("clarify");
      await action("revise");
      $('[name="scope"]').value="Только схема трёх залов";
      $('[name="comment"]').value="Три";
      await submit("pending");
      await action("accept");
      $('[name="choice"][value="2"]').click();
      $('[name="comment"]').value="Согласовано";
      await submit("accepted");
      check(D.requests[0].choice===2,"choice");
      document.body.dataset.test="requests-ok";
    }else{
      check(document.documentElement.lang==="en"&&D.requests[0].history.length===4&&D.requests[0].status==="accepted","history");
      $("#note textarea").value="New plan";
      $("#note").requestSubmit();
      await wait(()=>D.requests[0].status==="stale","stale");fits();
      check(!$('[data-k="accept"]')&&!!$('[data-k="revise"]'),"answer disabled");
      await action("cancel");
      await submit("cancelled");
      await press('nav [href="#changes"]');
      await press('[href="#changes/P-STUDIO"]');
      await wait(()=>$('[data-kind="ownerRequest"]'),"feed");fits();
      document.body.dataset.test="requests-restart-ok";
    }
  }catch(e){document.body.dataset.test="failed "+e.message}
})();
