// Runs only in the temporary Edge test application.
(async()=>{
  document.body.dataset.width=innerWidth;
  const check=(ok,label)=>{if(!ok)throw Error(label)};
  const wait=async(f,label)=>{
    for(let i=0;i<420;i++){
      if(!busy&&f())return;
      await new Promise(resolve=>setTimeout(resolve,18));
    }
    throw Error(label+" "+($(".error")?.textContent||""));
  };
  const click=async sel=>{await wait(()=>$(sel),sel);$(sel).click()};
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth,"overflow");
  const choose=(id,val)=>{const el=$(id);el.value=val;el.dispatchEvent(new Event("change",{bubbles:true}))};
  try{
    const narrow=innerWidth<600;
    await wait(()=>!!$(".tiles"),"start");
    if(narrow)await click('[data-a="lang"]');
    await click('nav a[href="#changes"]');
    await wait(()=>!!$(".change-project"),"projects");fits();
    const projects=D.projects;
    check(projects.length===2&&!D.selected&&projects[1].count===2,"separate projects");
    await click('[href="#changes/P-STUDIO"]');
    await wait(()=>D?.selected?.p==="P-STUDIO","open");fits();
    if(!narrow){
      check(D.selected.rows.filter(x=>x.kind==="decision").map(x=>x.decisionState).join()==="cancelled,current","decision states");
      check(!$(".change-feed").innerText.includes("private-name"),"attachment");
      choose("#changeType","attachment");
      check(!$(".read-footer button")&&document.querySelectorAll(".change-row").length===1,"partial review");
      await click('[data-a="clearChanges"]');
      // Simulate a second tab while the older batch is still visible.
      const task=(await api("task",{p:"P-STUDIO",t:"T-101"})).task;
      await api("schedule",{p:task.p,t:task.t,rev:task.rev,run:task.run,priority:"high",due:dateKey(weekDay(1))});
      await click('[data-a="readChanges"]');
      await wait(()=>D?.selected?.count===1,"race");
      check(D.selected.rows[0].categories.includes("due")&&D.projects[1].count===2,"unseen change");
    }else{
      check(document.documentElement.lang==="en"&&D.selected.count===1,"restart");
      await click(".change-link");
      await wait(()=>!!$(".picked-event")&&T?.t==="T-101","exact event");
      await click('nav a[href="#plan"]');
      await wait(()=>!!$(".triage"),"focus");fits();
      await click('[data-k="waiting"]');
      check(document.querySelectorAll(".commitment").length===2,"dependencies");
      await click('[data-k="act"]');
      check($(".commitment")?.innerText.includes("T-201"),"attention");
      await click('[data-k="ready"]');
      check($(".commitment")?.innerText.includes("T-101"),"manual");
      await click('nav a[href="#changes"]');await click('[href="#changes/P-STUDIO"]');
      await click('[data-a="readChanges"]');
      await wait(()=>D?.selected?.count===0,"empty");
      check(D.projects[1].count===2,"other project");
    }
    check(!performance.getEntriesByType("resource").some(r=>new URL(r.name).origin!==location.origin),"network");
    document.body.dataset.test=narrow?"changes-restart-ok":"changes-ok";
  }catch(e){document.body.dataset.test="FAIL "+e.message}
})();
