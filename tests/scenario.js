
// Only appended to the temporary test build. Uses the actual forms, buttons and router.
(async()=>{
  document.body.dataset.width=window.innerWidth;
  const wait=async (predicate,reason)=>{
    for(let i=0;i<450;i++){
      if(predicate())return;
      await new Promise(resolve=>setTimeout(resolve,18));
    }
    throw Error("timeout "+reason+" "+document.querySelector(".error")?.textContent+" "+$("#toast").textContent);
  };
  const assert=(x,label)=>{if(!x)throw Error(label)};
  const clickOn=async sel=>{
    await wait(()=>$(sel)&&!busy,sel);
    $(sel).click();
  };
  const fill=(key,value)=>{
    const el=$("#editor [name="+key+"]");if(!el)throw Error(key);el.value=value;
  };
  const submit=async ()=>{
    const old=T?.rev;
    await clickOn("#editor [type=submit]");
    await wait(()=>!dialog.open&&!busy&&T?.rev!==old,"submit "+old);
  };
  try{
    await wait(()=>!!$(".tiles"),"tiles");
    const phone=window.innerWidth<600;
    assert(document.documentElement.scrollWidth<=window.innerWidth,"home overflow");
    assert($(".tiles").children.length===2,"two projects");
    await clickOn('[data-a="lang"]');await wait(()=>document.documentElement.lang==="en","English");
    assert($("#view").textContent.includes("Projects"),"English overview");
    await clickOn('[data-a="lang"]');await wait(()=>document.documentElement.lang==="ru","Русский");
    await clickOn('a[href="#task/P-STUDIO/T-101"]');
    await wait(()=>T?.t==="T-101","T-101");
    assert(document.documentElement.scrollWidth<=window.innerWidth,"card overflow");
    if(!phone){
      assert(T.profile==="Astra"&&T.run===1,"initial");
      await clickOn('[data-a="decision"]');
      fill("text","Ключ DEMO-42 не меняем");fill("version","demo-a19c72");await submit();
      await clickOn('[data-a="handoff"]');
      fill("profile","Claude");fill("role","Рецензент");fill("next","Проверить сохранность ключа");await submit();
      assert(T.profile==="Claude"&&T.run===2,"to Claude");
      let received;
      const originalSave=saveBlob;
      saveBlob=blob=>{received=blob};
      await clickOn('[data-a="makePacket"]');await submit();
      saveBlob=originalSave;
      assert(received?.size>300&&$(".receipt"),"packet");
      const packetId=D.events.find(e=>e.kind==="packet").meta.packetId;
      await clickOn('[data-a="previewReply"]');
      fill("json",JSON.stringify({format:"qury-atlas/reply-1",packetId,...ident(),role:T.role,version:T.version,
        source:"QA",text:"Проверено вручную"}));
      await clickOn("#editor [type=submit]");
      await wait(()=>formState.op==="acceptReply"&&!busy,"preview");
      assert($("#editor pre").textContent==="Проверено вручную","review");
      await submit();assert(T.result==="Проверено вручную","reply");
      await clickOn('[data-a="import"]');
      fill("source","Claude · учебная отметка");fill("text","Замечание о версии принято");await submit();
      await clickOn('[data-a="handoff"]');
      fill("profile","Astra");fill("role","Аналитик");fill("next","Проверить итог и согласовать");await submit();
      const rev=T.rev;
      await clickOn('[data-a="snapshot"]');await wait(()=>T.rev!==rev,"save");
    }
    assert(T.t==="T-101"&&T.run===3&&T.profile==="Astra"&&T.snapshot===4,"return");
    assert($("#timeline").textContent.includes("Ключ DEMO-42 не меняем")&&$("#timeline").textContent.includes("Замечание о версии принято"),"history");
    assert($(".context").textContent.includes("demo-a19c72")&&T.decision==="Ключ DEMO-42 не меняем","version");
    assert(D.runs.filter(r=>!r.ended).length===1,"lock");
    location.hash="project/P-FIELD/tasks";
    await wait(()=>P?.p==="P-FIELD"&&!!$(".tabs"),"separate");
    assert(!$("#view").textContent.includes("DEMO-42")&&!$("#view").textContent.includes("T-101"),"project");
    if(phone){
      await clickOn('a[href="#home"]');await wait(()=>!!$(".tiles"),"home");
      await clickOn('[data-a="newProject"]');
      fill("name","Проект для проверки");await clickOn("#editor [type=submit]");
      await wait(()=>P?.name==="Проект для проверки","new project");
      await clickOn('[data-a="newTask"]');fill("title","Контрольная задача");await submit();
      await wait(()=>T?.title==="Контрольная задача","new task");
      await clickOn('[data-a="edit"]');fill("title","Обновлённая задача");await submit();
      assert(T.title==="Обновлённая задача","edit");
      await clickOn('[data-a="edit"]');fill("title","<span id=atlasProbe>text</span>");await submit();
      assert(!document.querySelector("#atlasProbe"),"literal user content");
    }
    assert(!performance.getEntriesByType("resource").some(r=>new URL(r.name).origin!==location.origin),"external resource");
    document.body.dataset.test=phone?"restart-ok":"handoff-ok";
  }catch(e){document.body.dataset.test="FAIL "+e.message}
})();

