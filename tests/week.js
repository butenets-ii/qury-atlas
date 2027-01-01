// Injected into a temporary app by check_browser.py --week. No calendar is contacted.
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
  const action=(a,k)=>click('[data-a="'+a+'"]'+(k?'[data-k="'+k+'"]':''));
  const submit=()=>click("#editor [type=submit]:enabled");
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth&&
    (!dialog.open||dialog.scrollWidth<=dialog.clientWidth+2),"horizontal overflow");
  const select=(sel,value)=>{const el=$(sel);el.value=value;el.dispatchEvent(new Event("change",{bubbles:true}))};
  const path="P-STUDIO/T-101",count=s=>document.querySelectorAll(s).length;
  const date=offset=>dateKey(weekDay(offset));
  let capture;
  // Intercept only the save-to-disk boundary in this isolated test profile.
  saveBlob=(blob,name)=>{capture={blob,name}};
  async function change(id,offset,priority){
    await action("schedule",id);
    await wait(()=>dialog.open&&!!$('#editor [name=due]'),"schedule");
    $('#editor [name=due]').value=date(offset);
    select('#editor [name=priority]',priority);
    await submit();
    await wait(()=>!dialog.open&&!!$(".days"),"save");
  }
  async function calendar(){
    await action("calendar","P-STUDIO");
    await wait(()=>!!$(".ics-row"),"calendar");
    check(!$(".ics-row input:checked")&&!$('[name=fields]:checked'),"private initially");
    await click('[name=pick][value="T-101"]');
    await submit();
    await wait(()=>!!$(".ics-preview"),"preview");fits();
    check(!$(".ics-preview").textContent.includes("Northlight")&&count(".ics-preview article")===1,"data scope");
    capture=null;
    await submit();await wait(()=>!dialog.open&&capture,"download");
    check(capture.name==="atlas.ics"&&capture.blob.type.startsWith("text/calendar"),"file");
    const text=await capture.blob.text();
    check(text.startsWith("BEGIN:VCALENDAR\r\n")&&text.endsWith("END:VCALENDAR\r\n")&&
      !/https?:|ATTACH:|Northlight|P-STUDIO|T-101|Field Notes|Astra/i.test(text),"private");
    return text;
  }
  try{
    const phone=innerWidth<600;
    await wait(()=>!!$(".tiles"),"start");
    location.hash="plan";await wait(()=>!!$(".days"),"week");fits();
    if(!phone){
      check(!dueActive(byId("P-STUDIO").tasks[0]),"no default dates");
      await change(path,1,"high");
      await change("P-STUDIO/T-102",4,"normal");
      await change("P-FIELD/T-201",-1,"high");
      await wait(()=>count(".plan-group")===2,"groups");
      await action("horizon","risk");
      check(count(".commitment")===3,"blocked + unmet dependencies");
      await action("horizon","late");
      check(count(".commitment")===1&&$(".commitment").textContent.includes("T-201"),"overdue");
      await action("resetMap");
      await action("calendar","P-STUDIO");
      await wait(()=>count(".ics-row")===2,"two tasks");
      await action("pickDates");
      select('[name=scope]',"P-FIELD");
      check(count(".ics-row")===1&&!$('[name=pick]:checked')&&!$(".ics-list").textContent.includes("T-101"),"project reset");
      await action("close");
      const first=await calendar();
      await change(path,2,"high");
      const second=await calendar(),uid=x=>x.match(/\r\nUID:([^\r]+)/)[1];
      check(uid(first)===uid(second)&&second.includes("SEQUENCE:1\r\n")&&
        second.includes("DTSTART;VALUE=DATE:"+date(2).replaceAll("-","")+"\r\n"),"move");
      check(second===await calendar(),"replay");
    }else{
      check((await calendar()).includes("SEQUENCE:1\r\n"),"restart");
      await action("lang");
      await wait(()=>document.documentElement.lang==="en"&&$(".weekly"),"English");fits();
      await action("schedule",path);await wait(()=>!!$(".date-log"),"date history");
      check($(".date-log").textContent.includes("→")&&$("#editor [name=due]").value===date(2),"date after restart");
      fits();await action("close");
      await action("pageWeek","7");check(!$(".commitment"),"next period");
      await action("pageWeek","0");await action("horizon",date(2));
      select("#priorityFilter","high");check(count(".commitment")===1,"date & priority");
      await action("calendar","P-STUDIO");
      await wait(()=>!!$(".ics-row"),"English selection");fits();
      await action("pickDates");
      await click('[name=fields][value=title]');await submit();
      await wait(()=>!!$(".ics-preview"),"English opt-in");fits();
      check($(".ics-preview").textContent.includes("выставки"),"opt in");
      await action("calendarBack");check(!!$('[name=fields]:checked'),"back");
    }
    check(!performance.getEntriesByType("resource").some(r=>new URL(r.name).origin!==location.origin),"network");
    document.body.dataset.test=phone?"week-restart-ok":"week-ok";
  }catch(e){document.body.dataset.test="FAIL "+e.message}
})();
