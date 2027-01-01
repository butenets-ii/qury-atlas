"use strict";
const $=s=>document.querySelector(s), root=$("#root"), dialog=$("#dialog");
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const paths={
 calendar:"M5 5h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM3 10h18M8 3v4M16 3v4M8 14h1M12 14h1M8 17h1",
 star:"M12 3l3 6 7 1-5 4.7 1.2 6.7L12 18l-6.2 3.4L7 14.7 2 10l7-1z",
 box:"M3 4h18v5H3zM5 9v11h14V9M10 13h4", pause:"M8 4v16M16 4v16",play:"M6 4v16l14-8z",
 attach:"M8 13l7-7a3 3 0 1 1 4 4L10 19a5 5 0 0 1-7-7l9-9M7 15l8-8",
 grid:"M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
 list:"M8 5h13M8 12h13M8 19h13M3 5h.1M3 12h.1M3 19h.1",
 team:"M16 21v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8M17 4a4 4 0 0 1 0 7M22 21v-2a5 5 0 0 0-4-5",
 clock:"M3 11a9 9 0 1 1 3 8M3 4v7h6M12 7v6l4 2",
 arrow:"M5 12h14m-6-6 6 6-6 6", out:"M13 4h7v7 M20 4 9 15 M10 5H4v15h15v-6",
 plus:"M12 5v14M5 12h14", edit:"M4 16 16 4l4 4L8 20H4zM14 6l4 4",
 search:"M18 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0M16 16l5 5",
 check:"M4 12l5 5L20 6", close:"M6 6l12 12M6 18 18 6",
 swap:"M4 7h16l-4-4M20 17H4l4 4", flag:"M5 21V4c5-5 9 5 15 0v10c-6 5-10-5-15 0",
 copy:"M8 8h12v13H8zM4 16V3h11", zip:"M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4",
 book:"M5 4h14v16H5zM9 4v16M12 9h4M12 12h4",
 send:"M3 4l18 8-18 8 3-8zM6 12h14", info:"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 11v5M12 7v.2",
 server:"M3 4h18v6H3zM3 14h18v6H3zM7 7h.2M7 17h.2", map:"M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3zM9 3v15M15 6v15",
 layers:"M3 7l9-4 9 4-9 4zM3 12l9 4 9-4M3 17l9 4 9-4", chat:"M3 4h18v13H9l-6 4z"
};
const icon=(k,n=18)=>`<svg aria-hidden="true" width="${n}" height="${n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[k]}"/></svg>`;
const btn=(a,label,i="",cls="",key="")=>`<button type="button" data-a="${a}" data-k="${esc(key)}" class="${cls}">${i?icon(i):""}${esc(label)}</button>`;
const link=(href,label,cls="",i="")=>`<a href="#${esc(href)}" class="${cls}">${i?icon(i):""}${esc(label)}</a>`;
const ext=(href,label)=>/^https?:\/\/[^\s@/\\]+(?:[/?#]|$)/i.test(href)?`<a href="${esc(href)}" target="_blank" rel="noopener noreferrer" class="link">${esc(label)} ${icon("out",15)}</a>`:"";
const empty=s=>`<p class="empty">${esc(s)}</p>`;

let B,P,T,D,search="",filter="",profileFilter="",projectFilter="",sequence=0,toastTimer,formState,busy=false;
let language="ru",pollTimer;
try {language=localStorage.getItem("atlas.language")==="en"?"en":"ru"} catch {}
document.documentElement.lang=language;
const tr=(ru,en)=>language==="en"?en:ru;
const home=()=>tr("Проекты","Projects"), noItems=()=>tr("Нет подходящих задач","No matching tasks");
const createProject=()=>btn("newProject",tr("Новый проект","New project"),"plus","primary");
const createTask=()=>B.owner?btn("newTask",tr("Новая задача","New task"),"plus","primary"):"";
const locale=()=>`<button type="button" class="language" data-a="lang" title="${tr("Switch to English","Переключить на русский")}" aria-label="${tr("Switch to English","Переключить на русский")}"><span lang="ru">RU</span><span lang="en">EN</span></button>`;
const stamp=s=>new Date(s).toLocaleString(language==="ru"?"ru-RU":"en-GB",{day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",year:"numeric"});
const byId=id=>B.projects.find(p=>p.p===id);
const stateName=s=>tr(s,["Queued","In progress","Blocked","Under review","Confirmed complete"][B.states.indexOf(s)]||s);
const profileName=name=>tr(name,({"Локальная модель":"Local model","Другой профиль":"Other profile"})[name]||name);
const dot=s=>`<span class="pill s${B.states.indexOf(s)}">${esc(stateName(s))}</span>`;
const letter=(p,small=false)=>`<span class="monogram ${esc(p.color)} ${small?"small":""}">${esc(p.name.slice(0,1).toUpperCase())}</span>`;
const person=name=>`<span class="person"><span class="avatar v${B.profiles.indexOf(name)}">${esc(profileName(name).slice(0,1))}</span>${esc(profileName(name))}</span>`;
const taskURL=(p,t)=>"task/"+p.p+"/"+t.t;
const projectURL=(p,v="tasks")=>"project/"+p.p+"/"+v;
const blocked=t=>t.status===B.states[2],closed=t=>t.status===B.states[4];
const active=t=>!t.archived&&!closed(t);
const paused=p=>B.paused||p.paused;
const locked=t=>["running","cancelling","unknown"].includes(t.job?.state);
const roles=p=>new Set(p.tasks.filter(active).map(t=>t.role)).size;
const allowed=p=>p.allowed||B.profiles;
const manual=()=>tr("Вручную","Manual");
const modelName=m=>!m||m==="manual"?manual():m;
const usd=n=>"$"+((Number(n)||0)/1e6).toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:6});
const spare=p=>(p.budget||0)-(p.spent||0)-(p.held||0);
const eventName=k=>({
  transfer:tr("Перенос проекта","Project transfer"),replyMerge:tr("Сверка ответа","Reply review"),replyUndo:tr("Откат правок","Review rollback"),
  ownerRequest:tr("Запрос решения","Decision request"),
  calendar:tr("Файл календаря","Calendar file"),officeRejected:tr("Снимок отклонён","Snapshot declined"),officeBinding:tr("Источник Office","Office source"),officeImport:tr("Снимок Office","Office snapshot"),officeStatus:tr("Статус Office","Office status"),
  packet:tr("Пакет передачи","Handoff packet"),project:tr("Проект","Project"),create:tr("Назначение","Assignment"),handoff:tr("Передача","Handoff"),
  decision:tr("Решение","Decision"),snapshot:tr("Снимок","Snapshot"),note:tr("Сообщение","Message"),
  edit:tr("Правка","Edit"),import:tr("Ручной импорт","Manual import"),confirm:tr("Подтверждение","Confirmation"),
  reopen:tr("Возврат","Reopened"), restore:tr("Восстановление","Restored"),attach:tr("Вложение","Attachment"),
  archive:tr("Архив","Archive"),execute:tr("Запуск","Run"),cancelJob:tr("Отмена","Cancellation"),
  settle:tr("Сверка","Reconciliation"),projectFlags:tr("Настройки","Settings"),pauseAll:tr("Пауза","Pause"),
  attachment:tr("Вложение","Attachment"),jobResult:tr("Ответ","Response"),jobUnknown:tr("Нужна сверка","Review cost"),
  pause:tr("Пауза","Pause"),probe:tr("Проверка подключения","Connection check"),
  result:tr("Ответ","Response"),error:tr("Ошибка","Error")
})[k]||k;
function toast(message){
  $("#toast").textContent=message;$("#toast").hidden=false;
  clearTimeout(toastTimer);toastTimer=setTimeout(()=>$("#toast").hidden=true,4200);
}
async function api(op,params={}){
  const r=await fetch("/api",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({...params,op})});
  if(r.ok&&["projectZip","zip","packetZip","transferZip"].includes(op))return r.blob();
  if(r.status===401)loginScreen();
  const d=await r.json();
  if(!r.ok){
    const detail=d.error||tr("Не удалось завершить действие","Action failed");
    throw Error(language==="en"&&/[а-яё]/i.test(detail)?(r.status===409?"Check for updates or conflicts. ":r.status===403?"Access denied. ":"Action failed. ")+detail:detail);
  }
  return d;
}
let stoppedInstance=false;
function loginScreen(stopped=false){
  stoppedInstance=stopped;
  clearTimeout(pollTimer);sequence++;
  dialog.close();B=P=T=D=null;search=filter=profileFilter=projectFilter="";
  document.title="Qury Atlas";
  root.innerHTML=`<main class="login"><div class="between"><img src="/mark.svg" width="46" alt="">${locale()}</div><h1>Qury Atlas</h1>
    <h2>${stopped?tr("Экземпляр остановлен","Instance stopped"):tr("Вход в картотеку","Sign in to your workspace")}</h2>
    <p>${tr("Для входа на Windows запустите","On Windows run")} <b>Start-Atlas.cmd</b>. ${tr("В Linux выполните","On Linux run")} <code>python3 -B atlas.py --open</code>.</p>
    <p>${tr("Для доступа к серверу используйте новую одноразовую ссылку.","Use a fresh one-time link to access the server.")}</p></main>`;
}
const projects=()=>B.projects.filter(p=>!p.archived).sort((a,b)=>Number(!!b.favorite)-Number(!!a.favorite));
const pauseButton=()=>B.owner?btn("pauseAll",B.paused?tr("Снять паузу","Resume"):tr("Пауза для всех","Pause all"),B.paused?"play":"pause",B.paused?"warning":"plain"):"";
function shell(page){
  const nav=(id,name,i)=>link(id,name,"nav "+(page===id?"active":""),i);
  const activeProjects=projects(), favorites=activeProjects.filter(p=>p.favorite);
  const pin=favorites.length?favorites:activeProjects.slice(0,6);
  return `<aside>
    <a class="brand" href="#home"><img src="/mark.svg" alt="" width="37">Qury Atlas</a>
    <nav aria-label="${tr("Навигация","Navigation")}">${nav("home",home(),"grid")}${nav("plan",tr("Карта задач","Task map"),"layers")}${B.owner?nav("requests",reqNav(),"flag"):""}${nav("changes",inboxTitle(),"clock")}${nav("all",tr("Все задачи","All tasks"),"list")}${nav("queue",tr("Очередь","Queue"),"layers")}${nav("archive",tr("Архив","Archive"),"box")}${nav("map",tr("Справка","Guide"),"book")}</nav>
    ${pin.length?`<section class="sideprojects"><h4>${favorites.length?tr("Избранное","Favorites"):tr("Мои проекты","My projects")}</h4>${pin.map(p=>`<a class="nav ${P?.p===p.p?"active":""}" href="#${projectURL(p)}">${letter(p,true)}<span>${esc(p.name)}</span></a>`).join("")}</section>`:""}
    <div class="foot">${btn("system",B.local?tr("На компьютере","Local"):tr("На сервере","Server"),"server","plain")}<small>Qury Atlas · ${esc(B.version)}</small></div>
  </aside><div class="body">
  <header><label class="search">${icon("search")}<input id="search" type="search" placeholder="${page==="requests"?tr("Вопрос, действие, проект или ID","Question, action, project or ID"):tr("Найти проект или задачу","Find a project or task")}" aria-label="${tr("Поиск","Search")}" value="${esc(search)}"><kbd>/</kbd></label>
    <div class="tools">${pauseButton()}${locale()}<button data-a="system" class="user" title="${tr("Состояние и выход","Status and sign out")}" aria-label="${tr("Состояние и выход","Status and sign out")}">${icon("server")}</button></div>
  </header><main>${B.paused?`<div class="notice paused">${icon("pause")}${tr("Запуски на паузе во всех проектах. Картотека доступна.","Runs are paused across all projects. Your records remain available.")}</div>`:""}<div id="view"></div></main></div>`;
}
function contours(){
  return `<svg aria-hidden="true" viewBox="0 0 210 122" class="contour">${Array.from({length:12},(_,i)=>`<path d="M${20+i*7} -5 C ${12+i*9} ${67+i*3}, ${125+i*4} ${-9+i*5}, ${141+i*7} 50 S 195 ${82+i*3}, 225 ${99+i*5}"/>`).join("")}</svg>`;
}

function star(p){
  const label=p.favorite?tr("Убрать из избранного","Remove from favorites"):tr("В избранное","Add to favorites");
  return B.owner&&!p.archived?`<button type="button" class="star ${p.favorite?"chosen":""}" title="${label}" aria-label="${label} · ${esc(p.name)}" aria-pressed="${!!p.favorite}" data-a="favorite" data-k="${esc(p.p)}">${icon("star",20)}</button>`:"";
}
function tile(p){
  const list=p.tasks.filter(active),issues=list.filter(blocked);
  const current=list.find(t=>t.status===B.states[1])||list[0];
  const badge=p.archived?tr("В архиве","Archived"):p.paused?tr("На паузе","Paused"):issues.length?tr("Есть блокер","Blocked"):current?tr("В работе","Active"):tr("Без активных задач","No open tasks");
  return `<article class="tile ${esc(p.color)}">${contours()}
    <div class="topline">${letter(p)}<span class="pill ${issues.length||p.paused?"s2":current&&!p.archived?"s4":""}">${badge}</span>${star(p)}</div>
    <h2>${link(projectURL(p),p.name)}</h2><p class="muted">${esc(p.summary||p.p)}</p>
    <div class="stats"><span>${icon("list",16)}${tr("Открыто","Open")} <b>${list.length}</b></span><span>${icon("team",16)}${tr("Роли","Roles")} <b>${roles(p)}</b></span><span>${icon("flag",15)}${tr("Блокеры","Blockers")} <b>${issues.length}</b></span></div>
    <div class="current"><small>${tr("Текущая задача","Current task")}</small>${current?link(taskURL(p,current),current.title):tr("Нет открытых задач","No open tasks")}</div>
    <div class="tilefoot"><a href="#${projectURL(p)}">${tr("Открыть проект","Open project")} ${icon("arrow",16)}</a>${p.office?ext(p.office,"Office"):!p.archived&&B.owner?btn("office",tr("Указать Office","Set Office link"),"out","plain",p.p):""}</div>
  </article>`;
}
const all=()=>B.projects.flatMap(p=>p.tasks.map(t=>[p,t]));
const matches=(p,t)=>[p.p,p.name,p.summary,t?.t,t?.title,t?.role,t?.profile,t?.model,t?.version,t?.next,t?.questions,t?.goal,t?.decision,t?.due,t?.office?.source,t?.office?.id].join(" ").toLowerCase().includes(search.trim().toLowerCase());
const passes=(p,t)=>matches(p,t)&&(!filter||t.status===filter)&&(!profileFilter||t.profile===profileFilter)&&(!projectFilter||p.p===projectFilter);
const findProjects=p=>matches(p)||p.tasks.some(t=>matches(p,t));
function row(p,t,sub=false,tree=false){
  const badge=locked(t)?`<small class="jobmark">${esc(jobName(t.job))}</small>`:reqWaiting(t)?reqBadge(reqCurrent(t).status):"";
  return `<a class="taskrow ${sub?"child":""}" href="#${taskURL(p,t)}">
    <div><small>${esc(t.t)} ${tree?"":" · "+esc(p.name)}</small><strong>${sub?"↳ ":""}${esc(t.title)}</strong>${badge}
    ${tree&&t.deps.length?`<small>${tr("Зависит от","Depends on")} ${esc(t.deps.join(", "))}</small>`:""}</div>
    ${person(t.profile)}${dot(t.status)}${icon("arrow",16)}</a>`;
}
const rows=items=>items.map(([p,t])=>row(p,t)).join("")||empty(noItems());
function options(list,value,none="",label=x=>x){
  return list.map(x=>`<option value="${esc(x)}" ${x===value?"selected":""}>${esc(x?label(x):none)}</option>`).join("");
}
function filters(full=false,queue=false){
  const select=(id,list,value,label,fn)=>`<select id="${id}" aria-label="${label}">${options(["",...list],value,label,fn)}</select>`;
  return `<div class="filters">${full?select("projectFilter",projects().map(p=>p.p),projectFilter,tr("Все проекты","All projects"),id=>byId(id).name)+select("profileFilter",B.profiles,profileFilter,tr("Все профили","All profiles"),profileName):""}
    ${queue?"":select("filter",B.states,filter,tr("Все статусы","All statuses"),stateName)}</div>`;
}
const openLabel=()=>tr("Открыть задание","Open assignment");
const quickLabel=()=>tr("Создать проект и задачу","Create project and task");
function welcomeArt(){
  return `<svg class="atlas-art" viewBox="0 0 380 260" aria-hidden="true" fill="none">
    <g stroke="#8fc5b5" opacity=".45">${Array.from({length:14},(_,i)=>`<path d="M${165+i*10} -20 C ${108+i*12} 102 421 20 289 ${147+i*8} S 84 ${121+i*11} ${26+i*8} 285"/>`).join("")}</g>
    <g transform="rotate(11 210 120)"><rect x="122" y="30" width="184" height="164" rx="19" fill="#e7c886"/>
    <rect x="123" y="26" width="184" height="164" rx="19" fill="#fff2ce" stroke="#ecc675"/></g>
    <g transform="rotate(-8 151 117)"><rect x="52" y="53" width="214" height="163" rx="19" fill="#194c47" opacity=".12"/>
    <rect x="51" y="45" width="214" height="163" rx="19" fill="#fff" stroke="#b0d3ca"/>
    <rect x="69" y="65" width="42" height="40" rx="12" fill="#14665a"/>
    <path d="m78 94 12-22 12 22-12-8-6 4" stroke="#fff" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
    <path d="M127 76h94M127 92h53" stroke="#a6bebd" stroke-width="7" stroke-linecap="round"/>
    <path d="M70 122h174" stroke="#dbe9e5"/>
    <g stroke-linecap="round" stroke-linejoin="round"><path d="m73 144 4 4 8-9m-12 32 4 4 8-9" stroke="#12806f" stroke-width="3"/>
    <path d="M99 144h126M99 171h74" stroke="#d3e4e0" stroke-width="7"/></g></g>
    <path d="M234 175c56-48 112-33 103 10-4 22-30 38-72 38" stroke="#196b60" stroke-width="2" stroke-dasharray="5 6"/>
    <circle cx="231" cy="185" r="37" fill="#14665a" stroke="#d9f0e9" stroke-width="6"/>
    <path d="M216 179h29l-8-8m8 20h-29l8 8" stroke="#fff" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="59" cy="32" r="5" fill="#e0ab45"/><circle cx="319" cy="108" r="5" fill="#76bba1"/>
  </svg>`;
}
function welcome(){
  if(!B.owner)return empty(tr("Владелец пока не открыл вам проекты.","No projects have been shared with you yet."));
  return `<section class="launch panel">
    <div><div class="overline">Qury Atlas · ${tr("Первый шаг","Getting started")}</div>
    <h1>${tr("Начните с одной задачи","Start with one task")}</h1>
    <p>${tr("Запишите цель и выберите исполнителя. История, решения и ответы останутся в одной карточке, даже если исполнители сменятся.",
    "Set a goal and choose a profile. Keep decisions, replies and history together, even when the assignee changes.")}</p>
    <div class="actions">${btn("firstProject",quickLabel(),"plus","primary")}${btn("newProject",tr("Только проект","Project only"))}</div>
    <small>${icon("check",16)} ${tr("Ручной режим. Подключение к модели не требуется.","Manual mode. No model connection required.")}</small></div>
    ${welcomeArt()}</section>
    <div class="starter-paths">
    ${[["readPacket","send",openLabel(),tr("Прочитайте ZIP одного задания и подготовьте ответ без копирования проекта.","Read a task ZIP and write a reply without copying the project.")],
    ["inspectTransfer","box",importProjectTitle(),tr("Перенесите целый проект из другого Atlas. Работайте в одном основном экземпляре.","Move a full project from another Atlas. Keep one primary workspace.")],
    ["loadExample","layers",tr("Открыть пример","Load example"),tr("Добавьте два учебных проекта с задачами и зависимостями в пустую картотеку.","Add two sample projects with tasks and dependencies to this empty workspace.")]]
    .map(([op,i,name,note])=>`<button data-a="${op}"><span>${icon(i,21)}</span><b>${name} ${icon("arrow",17)}</b><small>${note}</small></button>`).join("")}</div>
    <div class="launch-foot">${icon("info",17)}<span>${tr("Не публикуйте частные ZIP и ссылки для входа.","Keep private ZIPs and sign-in links out of public places.")}</span>${link("map",tr("Справка","Guide"),"link","book")}</div>`;
}
function firstProject(){
  return present("firstProject",quickLabel(),`<div class="first-form">
    ${field("name",tr("Проект","Project"),"","input",65,true)}
    ${field("title",tr("Первая задача","First task"),"","input",140,true)}
    ${field("goal",tr("Что нужно получить?","What should the outcome be?"),"","area")}
    ${two(choice("profile",tr("Исполнитель","Assignee"),B.profiles,B.profiles[0],profileName),
      field("role",tr("Роль","Role"),tr("Аналитик","Analyst"),"input",65,true))}
    <small>${tr("Это ручное назначение. Atlas не отправляет задание модели и не списывает деньги.","This assigns a profile manually. No model request or charge is made.")}</small>
    <details><summary>${tr("Добавить следующий шаг и срок","Add a next step and deadline")}</summary>
      ${field("next",tr("Следующий шаг","Next step"))}
      <label class="field">${tr("Срок","Due date")}<input type="date" name="due"></label></details></div>`,
    tr("Открыть карточку","Open task"));
}
let horizon="";
function dateKey(date){
  return [date.getFullYear(),String(date.getMonth()+1).padStart(2,"0"),String(date.getDate()).padStart(2,"0")].join("-");
}
function shortDate(day){
  return day?new Date(day+"T12:00:00").toLocaleDateString(language==="ru"?"ru-RU":"en-GB",{day:"numeric",month:"short",year:"numeric"}):tr("Без срока","No deadline");
}
function decisionNeedsReview(t){
  return t.decisionRef?.version&&t.decisionRef.version!==t.version;
}
const priorities=["high","normal","low"];
const priorityName=id=>({high:tr("Высокий","High"),normal:tr("Обычный","Normal"),low:tr("Низкий","Low")})[id]||"";
let priorityFilter="",weekOffset=0;
const dueActive=t=>active(t)&&!!t.due;
const weekDay=(offset=0)=>{
  const d=new Date();
  return new Date(d.getFullYear(),d.getMonth(),d.getDate()+offset,12);
};
const weekday=d=>d.toLocaleDateString(language==="ru"?"ru-RU":"en-GB",{weekday:"short"});
const waiting=(p,t)=>active(t)&&t.deps.some(id=>!p.tasks.some(x=>x.t===id&&closed(x)));
const risk=(p,t)=>active(t)&&(blocked(t)||waiting(p,t)||reqWaiting(t)||hasMerge(t));
const review=t=>active(t)&&(t.status===B.states[3]||decisionNeedsReview(t));
// Readiness is a view of the current cards. It never schedules work.
function focusReason(p,t,today){
  if(!active(t))return "";
  if(t.job?.state==="unknown")return tr("Сверить итог запуска","Check the run outcome");
  if(hasMerge(t))return mergePending();
  if(reqWaiting(t))return requestNames()[reqCurrent(t).status];
  if(decisionNeedsReview(t))return tr("Сверить решение с текущей версией","Review the decision against this version");
  if(t.status===B.states[3])return tr("Проверить результат","Review the result");
  if(blocked(t))return tr("Разобрать блокер","Review the blocker");
  if(t.due&&t.due<=today)return t.due===today?tr("Срок сегодня","Due today"):tr("Срок прошёл","Past due");
  if(t.questions?.trim())return tr("Разобрать открытый вопрос","Review an open question");
  return "";
}
function ownerFocus(today){
  return [
    ...(B.owner?[["owner",tr("Только владелец","Owner only"),tr("Ждут решения","Awaiting a decision"),ownerTurn]]:[]),
    ["act",tr("Требуют внимания","Need attention"),tr("Сроки, вопросы, решения","Dates, questions, decisions"),(t,p)=>!!focusReason(p,t,today)],
    ["waiting",tr("Ждут зависимостей","Waiting on tasks"),tr("Открытые условия","Unfinished prerequisites"),(t,p)=>waiting(p,t)],
    ["ready",tr("Можно продолжать","Ready to continue"),tr("Есть доступный шаг","Independent work"),(t,p)=>canContinue(p,t)||active(t)&&!locked(t)&&!waiting(p,t)&&!focusReason(p,t,today)]
  ];
}
function focusView(today,count){
  return `<section class="panel daily"><div class="between"><h2>${tr("Фокус на сегодня","Today's focus")}</h2>
    <small>${esc(shortDate(today))}</small></div>
    <div class="triage">${ownerFocus(today).map(([id,name,hint,pick])=>`<button data-a="horizon" data-k="${id}" aria-pressed="${horizon===id}">
    <b>${count(pick)}</b><span>${name}<small>${hint}</small></span></button>`).join("")}</div>
    <small>${tr("Оценка по текущим карточкам. Группы могут пересекаться. Выбор не запускает ИИ.","Based on current cards. Groups may overlap. Selecting a group never starts an agent.")}</small></section>`;
}

function planState(){
  const today=dateKey(weekDay()),days=Array.from({length:7},(_,i)=>weekDay(weekOffset+i));
  const start=dateKey(days[0]),end=dateKey(days[6]);
  const entries=all().filter(([p,t])=>!p.archived&&!t.archived&&passes(p,t)&&(!priorityFilter||t.priority===priorityFilter));
  const choices=[
    ["",tr("Все","All"),()=>true],
    ["week",weekOffset?tr("Эта неделя","Shown week"):tr("Ближайшие 7 дней","Next 7 days"),t=>dueActive(t)&&t.due>=start&&t.due<=end],
    ["late",tr("Просрочены","Overdue"),t=>dueActive(t)&&t.due<today],
    ["risk",tr("Блокеры","Blockers"),(t,p)=>risk(p,t)],
    ["check",tr("К проверке","For review"),review],
    ["open",tr("Без срока","Undated"),t=>active(t)&&!t.due]
  ];
  const pick=choices.find(([id])=>id===horizon)?.[2]||ownerFocus(today).find(([id])=>id===horizon)?.[3]||((t)=>dueActive(t)&&t.due===horizon);
  const items=entries.filter(([p,t])=>pick(t,p)).sort(([,a],[,b])=>Number(closed(a))-Number(closed(b))||
    (a.due||"9999-12-31").localeCompare(b.due||"9999-12-31")||priorities.indexOf(a.priority)-priorities.indexOf(b.priority)||a.t.localeCompare(b.t));
  return {today,days,start,end,entries,choices,items};
}
function commitment(p,t,today){
  const late=dueActive(t)&&t.due<today,ref=t.office;
  const dep=[...new Set([t.parent,...t.deps].filter(Boolean))];
  const needs=t.status===B.states[3]||decisionNeedsReview(t);
  return `<article class="commitment"><div class="when ${late?"late":""}">
    <b>${esc(shortDate(t.due))}</b><small>${late?tr("Просрочено","Overdue"):t.due===today&&active(t)?tr("Сегодня","Today"):closed(t)?tr("Завершено","Completed"):""}</small>
    ${btn("schedule",B.owner&&active(t)&&!locked(t)?tr("Срок и история","Date & history"):tr("История","History"),"clock","plain",p.p+"/"+t.t)}</div>
    <div class="assignment"><div class="actions">${dot(t.status)}<span class="level ${esc(t.priority)}">${tr("Приоритет","Priority")} · ${priorityName(t.priority)}</span><small>${esc(t.t)}</small></div>
    ${link(taskURL(p,t),["act","waiting","ready","owner"].includes(horizon)?changeLabel(t):t.title,"task-link")}
    ${horizon==="act"?`<div class="focus-reason">${esc(focusReason(p,t,today))}</div>`:""}
    ${(t.merges||[]).map(r=>`<div class="rq-plan">${link(reviewHref(p,t,r),mergeName()+" · "+r.packetId+" / "+r.count,"link","layers")}</div>`).join("")}
    ${reqCurrent(t)?`<div class="rq-plan">${reqBadge(reqCurrent(t).status)} ${link(taskURL(p,t)+"/request-"+reqCurrent(t).id,tr("Запрос","Request")+" #"+reqCurrent(t).id,"link")}</div>`:""}
    ${canContinue(p,t)?`<div class="rq-next">${tr("Независимый шаг","Independent step")} · ${esc(reqCurrent(t).independent)} <small>· ${reqSource(reqCurrent(t))}</small></div>`:""}
    ${horizon==="waiting"?`<div class="focus-reason">${tr("Не завершены","Not complete")} · ${t.deps.filter(id=>!p.tasks.some(x=>x.t===id&&closed(x))).map(esc).join(", ")}</div>`:""}
    ${(blocked(t)||waiting(p,t))?`<div class="attention">${blocked(t)?esc((!["act","waiting","ready","owner"].includes(horizon)&&t.questions)||tr("Задача заблокирована","Task blocked")):tr("Зависимости ещё открыты","Waiting on dependencies")}</div>`:""}
    ${!["act","waiting","ready","owner"].includes(horizon)&&t.next?`<div class="line-next">${esc(t.next)}</div>`:""}
    <div class="relations">${ref?link(projectURL(p,"office"),ref.source+" / "+ref.id+" · r"+ref.revision,"link","book"):""}
    ${dep.map(id=>{
      const other=p.tasks.find(x=>x.t===id);
      const prefix=(t.parent===id?tr("Родитель","Parent"):"")+(t.parent===id&&t.deps.includes(id)?" · ":"")+(t.deps.includes(id)?tr("Зависит от","Depends on"):"");
      return other?link(taskURL(p,other),prefix+" "+id+" · "+stateName(other.status),"link"):"";
    }).join("")}</div>
    ${!["act","waiting","ready","owner"].includes(horizon)&&t.decision?`<details class="${needs?"attention":""}"><summary>${decisionNeedsReview(t)?tr("Сверить решение с версией","Check decision version"):tr("Решение","Decision")} #${esc(t.decisionRef?.id||"—")}</summary>
     <p>${esc(t.decision)}</p>${link(projectURL(p,"decisions"),tr("История решений","Decision history"),"link")}</details>`:""}</div>
    <div class="assignee">${person(t.profile)}<small>${esc(t.role)}</small></div></article>`;
}
function taskMap(){
  const {today,days,start,end,entries,choices,items}=planState();
  const count=fn=>entries.filter(([p,t])=>fn(t,p)).length;
  const cards=days.map(d=>{
    const id=dateKey(d),n=count(t=>dueActive(t)&&t.due===id),blockedN=count((t,p)=>t.due===id&&risk(p,t));
    const label=shortDate(id)+" · "+tr("Сроков","Due")+" "+n+" · "+tr("Блокеров","Blocked")+" "+blockedN;
    return `<button data-a="horizon" data-k="${id}" aria-pressed="${horizon===id}" aria-label="${esc(label)}" title="${esc(label)}" class="${id===today?"today":""}">
      <small>${esc(weekday(d))}</small><strong>${d.getDate()}</strong><span class="day-count ${blockedN?"has-risk":n?"has-due":""}">${n||"–"}</span></button>`;
  }).join("");
  const grouped=projects().map(p=>{
    const list=items.filter(([x])=>x.p===p.p);
    if(!list.length)return "";
    return `<section class="panel plan-group"><div class="group-title">${letter(p,true)}<h2>${link(projectURL(p),p.name)}</h2><span>${list.length}</span>
      ${B.owner&&list.some(([,t])=>dueActive(t))?btn("calendar",tr("В календарь","Calendar"),"calendar","plain",p.p):""}</div>
      ${list.map(([,t])=>commitment(p,t,today)).join("")}</section>`;
  }).join("");
  return `<div class="title"><div><h1>${tr("Карта задач","Task map")}</h1>
    <p>${tr("Обязательства по проектам · календарь устройства","Commitments by project · device calendar")}</p></div>
    <div class="actions">${B.owner&&projects().length?btn("calendar",tr("Экспорт ICS","Export ICS"),"calendar"):""}${projects().length?createTask():""}</div></div>
    ${focusView(today,count)}
    <section class="panel weekly">
    <div class="week-top"><div><b>${tr("Обзор недели","Weekly overview")}</b><small>${esc(shortDate(start))} – ${esc(shortDate(end))}</small></div>
    <div class="actions"><button data-a="pageWeek" data-k="-7" aria-label="${tr("Предыдущие 7 дней","Previous 7 days")}" ${weekOffset<=-3640?"disabled":""}>‹</button>
    ${btn("pageWeek",tr("Сегодня","Today"),"","","0")}
    <button data-a="pageWeek" data-k="7" aria-label="${tr("Следующие 7 дней","Next 7 days")}" ${weekOffset>=3640?"disabled":""}>›</button></div></div>
    <div class="days">${cards}</div>
    <div class="week-legend"><span>${tr("Открытые задачи со сроком","Open tasks due")}</span><span>${tr("Есть блокер","Includes a blocker")}</span></div></section>
    <div class="horizons">${choices.map(([id,label,pick])=>`<button data-a="horizon" data-k="${id}" aria-pressed="${horizon===id}">${label}<b>${count(pick)}</b></button>`).join("")}</div>
    <div class="map-results"><div class="plan-options">${filters(true)}<select id="priorityFilter" aria-label="${tr("Приоритет","Priority")}">${options(["",...priorities],priorityFilter,tr("Все приоритеты","All priorities"),priorityName)}</select>
    ${btn("resetMap",tr("Сбросить","Reset"),"close","plain")}</div><div class="plan-count" role="status">${tr("Задачи","Tasks")} · ${items.length}${horizon.includes("-")?" · "+esc(shortDate(horizon)):""}</div>
    ${grouped||`<div class="panel pad">${empty(noItems())}${tr("Измените период или сбросьте фильтры.","Change the date range or clear the filters.")}</div>`}</div>`;
}

function planFields(t){
  return two(`<label class="field"><span>${tr("Срок · необязательно","Due date · optional")}</span><input type="date" name="due" value="${esc(t.due||"")}" min="0001-01-01" max="9999-12-31"></label>`,
    choice("priority",tr("Приоритет","Priority"),priorities,t.priority||"normal",priorityName));
}
function planHistory(events){
  let due="",level="normal";
  const changes=[];
  for(const e of events){
    const m=e.meta||{},fields=e.kind==="create"?m:["edit","replyMerge","replyUndo"].includes(e.kind)?m.changes||{}:{},rows=[];
    if(e.kind==="create")rows.push(profileName(m.profile)+" · "+m.role);
    if(e.kind==="handoff")rows.push(profileName(m.profile)+" · "+m.role+" → "+profileName(m.to)+" · "+m.newRole);
    if("due" in fields||e.kind==="create"){
      const next=fields.due||"";
      rows.push(tr("Срок","Due")+" · "+(e.kind==="create"?"":shortDate(m.previous?.due??due)+" → ")+shortDate(next));due=next;
    }
    if("priority" in fields&&fields.priority!==level){
      rows.push(tr("Приоритет","Priority")+" · "+priorityName(m.previous?.priority??level)+" → "+priorityName(fields.priority));level=fields.priority;
    }
    if(rows.length)changes.push(`<li><small>${esc(stamp(e.at))} · ${esc(e.author)}</small>${rows.map(line=>`<div>${esc(line)}</div>`).join("")}</li>`);
  }
  return `<ol class="date-log">${changes.reverse().join("")}</ol>`;
}
async function scheduleDialog(key){
  const [p,t]=key.split("/"),source=byId(p);
  const data=await api("task",{p,t}),task=data.task;
  if(task.p!==p||task.t!==t||!source||!byId(p))return;
  const editable=B.owner&&active(task)&&!source.archived&&!locked(task);
  present("schedule",tr("Срок и назначение","Due date and assignment"),
    `<div><small>${esc(source.name)} · ${esc(t)}</small><h3>${esc(task.title)}</h3></div>`+
    (editable?planFields(task):`<p>${esc(shortDate(task.due))} · ${priorityName(task.priority)}</p>`)+
    `<div><b>${tr("История изменений","Change history")}</b>${planHistory(data.events)}</div>`,
    editable?tr("Сохранить","Save"):"",{p,t,rev:task.rev,run:task.run});
}
const calendarFields=()=>({title:tr("Название задачи","Task title"),project:tr("Название проекта","Project name"),profile:tr("Профиль","Profile"),priority:tr("Приоритет","Priority")});
function calendarForm(key="",draft=null){
  const {items}=planState(),scope=projects().filter(p=>items.some(([x])=>x.p===p.p));
  const project=scope.find(p=>p.p===key)||scope.find(p=>items.some(([x,t])=>x.p===p.p&&dueActive(t)))||scope[0];
  if(!project)return present("",tr("Экспорт ICS","Export ICS"),empty(tr("По текущим фильтрам нет задач. Сбросьте фильтры.","No tasks in this view. Clear filters to continue.")),"");
  const tasks=items.filter(([p])=>p.p===project.p).map(([,t])=>t),dated=tasks.filter(dueActive);
  const rows=dated.map(t=>`<label class="ics-row"><input type="checkbox" name="pick" value="${esc(t.t)}" ${draft?.items.some(x=>x.t===t.t)?"checked":""}><span>${esc(t.title)}<small>${esc(shortDate(t.due))} · ${esc(t.t)}</small></span></label>`).join("");
  const missing=tasks.filter(t=>active(t)&&!t.due).length;
  present("calendarPreview",tr("Экспорт ICS","Export ICS"),
    choice("scope",tr("Один проект · по текущим фильтрам","One project · current filters"),scope.map(p=>p.p),project.p,id=>byId(id).name)+
    `<div><small>${tr("Открытые задачи без срока пропущены","Skipped open tasks without a date")} · ${missing}</small>
    ${dated.length?`<div class="between"><b id="ics-count" role="status"></b>${btn("pickDates",tr("Выбрать все","Select all"),"check","plain")}</div><div class="ics-list">${rows}</div>`:
    empty(tr("Нет открытых задач со сроком. Добавьте дату на карте или смените фильтры.","No open tasks with due dates. Add a date on the map or change filters."))}</div>`+
    (dated.length?`<fieldset><legend>${tr("Добавить в заголовок события","Add to event summary")}</legend>
      <div class="checks">${Object.entries(calendarFields()).map(([id,label])=>tick("fields",label,id,draft?.fields.includes(id))).join("")}</div></fieldset>
      <small>${tr("По умолчанию заголовок «Срок задачи». Выбранные поля могут содержать частный текст. Файл создаётся локально.","The default title is “Task due”. Selected fields may contain private text. The file is created locally.")}</small>`:""),
    dated.length?tr("Предпросмотр","Preview"):"",{p:project.p,candidates:dated.map(({t,rev})=>({t,rev}))});
  updatePick();
}
function updatePick(){
  const counter=$("#ics-count");
  if(!counter)return;
  const n=dialog.querySelectorAll("[name=pick]:checked").length;
  counter.textContent=tr("Выбрано","Selected")+" · "+n+" / 100";
  $("#editor [type=submit]").disabled=!n||n>100;
  const b=$('[data-a="pickDates"]');
  b.textContent=n?tr("Снять выбор","Clear"):tr("Выбрать до 100","Select up to 100");
}
function calendarReview(data,res){
  const fieldList=data.fields.map(x=>calendarFields()[x]).join(", ");
  present("calendarExport",tr("События в файле","Events in the file"),
    `<div class="between"><b>${res.events.length} · ${tr("Весь день","All day")}</b>${btn("calendarBack",tr("Изменить выбор","Edit selection"),"edit","plain")}</div>
    <small>${esc(fieldList||tr("Без названий, профилей и приоритетов","No names, profiles or priorities"))}</small>
    <div class="ics-preview">${res.events.map(e=>`<article><small>${esc(shortDate(e.due))} · SEQUENCE ${esc(e.sequence)}</small><strong>${esc(e.summary)}</strong></article>`).join("")}</div>
    <p>${tr("Даты сохраняются без времени. Вложения, решения и отдельные ссылки не передаются. Проверьте текст выше перед сохранением.","Dates have no time of day. Attachments, decisions and link fields are excluded. Check the displayed text before saving.")}</p>
    <small>${tr("UID остаётся тем же при переносе. Некоторые календари создают копии при повторном импорте. Автосинхронизации нет.","Moving a date keeps its UID. Some calendars create duplicates on reimport. There is no automatic sync.")}</small>`,
    tr("Скачать ICS","Download ICS"),{...data,confirmed:true,preview:res.preview});
}

let changeFilter="",sourceFilter="";
const inboxTitle=()=>tr("Что изменилось","What's changed");
const kinds=()=>({
 merge:mergeName(),request:requestTitle(),
 blocker:tr("Блокеры","Blockers"),due:tr("Сроки","Due dates"),assignment:tr("Назначения","Assignments"),
 status:tr("Статусы","Statuses"),decision:tr("Решения","Decisions"),attachment:tr("Вложения","Attachments"),
 office:"Office",priority:tr("Приоритеты","Priorities"),dependency:tr("Зависимости","Dependencies"),task:tr("Карточки","Cards")
});
const origins=()=>({
 owner:tr("Владелец","Owner"),demo:tr("Учебный пример","Demo"),office:tr("Снимок Office","Office snapshot"),
 system:tr("Система","System"),manual:tr("Ручная запись","Manual entry"),agent:tr("Результат запуска","Run result")
});
const changeTitles=()=>({
 create:tr("Создана задача","Task created"),edit:tr("Карточка изменена","Card updated"),
 handoff:tr("Смена исполнителя","Assignment changed"),confirm:tr("Завершение подтверждено","Completion confirmed"),
 reopen:tr("Возврат в очередь","Reopened"),archive:tr("В архив","Archived"),
 import:tr("Результат добавлен вручную","Result added manually"),jobResult:tr("Записан итог запуска","Run outcome recorded"),
 jobUnknown:tr("Нужна сверка запуска","Run needs review"),decision:tr("Решение","Decision"),
 attachment:tr("Добавлено вложение","Attachment added"),officeImport:tr("Снимок принят","Snapshot accepted"),
 officeRejected:tr("Снимок отклонён","Snapshot declined"),officeStatus:tr("Данные Office","Office details")
});
// Show only the public label of a linked card. Never display activity payloads here.
function changeLabel(t){
  const text=t.title||"";
  return /(?:[a-z]:[\\/]|https?:|www\.|[\\/]{2}|@|[A-Za-z0-9_-]{28,}|(?:secret|token|password|пароль|токен|ключ)\s*[:=])/i.test(text)?t.t:text;
}
function changeRow(p,r){
  const t=p.tasks.find(x=>x.t===r.t),notes=[];
  const heading=r.kind==="archive"&&!r.archived?tr("Возвращено из архива","Restored from archive"):changeTitles()[r.kind]||eventName(r.kind);
  const pair=(current,previous,name,fmt)=>{
    if(current!==undefined)notes.push(name+" · "+(previous!==undefined?fmt(previous)+" → ":"")+fmt(current));
  };
  if(r.kind==="replyMerge")notes.push(tr("Принято","Accepted")+" "+r.applied+" · "+tr("Оставлено","Kept")+" "+r.kept+" · "+tr("Отложено","Deferred")+" "+r.deferred);
  if(r.requestState)notes.push(tr("На момент записи","At the time")+" · "+requestNames()[r.requestState]);
  pair(r.due,r.previousDue,tr("Срок","Due"),shortDate);
  pair(r.priority,r.previousPriority,tr("Приоритет","Priority"),priorityName);
  if(r.profile!==r.previousProfile)pair(r.profile,r.previousProfile,tr("Профиль","Profile"),profileName);
  pair(r.status,r.previousStatus,tr("Статус","Status"),stateName);
  if(r.roleChanged)notes.push(tr("Роль изменена","Role changed"));
  if(r.modelChanged)notes.push(tr("Модель изменена","Model changed"));
  if(r.questionsChanged)notes.push(tr("Вопросы обновлены","Questions updated"));
  if(r.dependencyCount!=null)notes.push(tr("Зависимостей","Dependencies")+" · "+r.dependencyCount);
  if(r.revision!=null)notes.push("Office · r"+r.revision);
  if(r.officeStatus)notes.push(officeLabel(r.officeStatus));
  if(r.accepted!=null)notes.push(tr("Принято ","Accepted ")+r.accepted+tr(" · отклонено "," · declined ")+r.rejected+tr(" · конфликты "," · conflicts ")+r.conflicts);
  if(r.supersedes)notes.push(tr("Заменяет #","Replaces #")+r.supersedes);
  const verdict=({
    current:tr("Актуальное","Current"),earlier:tr("Предыдущее","Earlier"),
    stale:tr("Другая версия","Different version"),cancelled:tr("Отменено","Cancelled")+(r.cancelledBy?" · #"+r.cancelledBy:"")
  })[r.decisionState];
  const obstacle=({opened:tr("Новый блокер","New blocker"),changed:tr("Блокер изменён","Blocker changed"),resolved:tr("Блокер снят","Blocker resolved")})[r.blockerState];
  const href=t?taskURL(p,t)+(["ownerRequest","replyMerge","replyUndo"].includes(r.kind)&&!B.owner?"":"/"+r.id):projectURL(p,r.categories.includes("office")?"office":"log");
  const label=t?changeLabel(t):tr("Открыть источник","Open source");
  const glyph=r.categories.includes("office")?"book":r.kind==="decision"?"check":r.blockerState?"flag":r.kind==="attachment"?"attach":r.kind==="handoff"?"swap":r.categories.includes("due")?"clock":"list";
  return `<article class="change-row" data-kind="${esc(r.kind)}">
    <span class="change-symbol">${icon(glyph,18)}</span>
    <div><div class="change-heading"><b>${esc(heading)}${r.kind==="decision"?" #"+r.id:""}</b>
      ${verdict?`<span data-state="${esc(r.decisionState)}" class="change-tag ${r.decisionState==="current"?"ok":"prior"}">${esc(verdict)}</span>`:""}
      ${obstacle?`<span class="change-tag ${r.blockerState==="resolved"?"ok":"alert"}">${esc(obstacle)}</span>`:""}</div>
      ${link(href,label,"change-link","arrow")}
      ${notes.length?`<div class="change-notes">${notes.map(esc).join(" · ")}</div>`:""}
      <small>${esc(origins()[r.source]||"Atlas")}${t?" · "+esc(t.t):""}</small></div>
    <time datetime="${esc(r.at)}">${esc(new Date(r.at).toLocaleTimeString(language==="ru"?"ru-RU":"en-GB",{hour:"2-digit",minute:"2-digit"}))}</time>
    </article>`;
}
function reviewedAt(x){
  return x.seenAt?tr("Отмечено","Marked read")+" · "+stamp(x.seenAt):tr("Ещё не отмечали","No previous review");
}
function changesView(){
  const view=D?.selected,groups=(D?.projects||[]).filter(x=>byId(x.p));
  const title=inboxTitle(),refresh=btn("refreshChanges",tr("Обновить","Refresh"),"clock");
  const total=groups.reduce((n,x)=>n+x.count,0);
  if(!view){
    const show=groups.filter(x=>byId(x.p).name.toLowerCase().includes(search.trim().toLowerCase())||x.p.toLowerCase().includes(search.trim().toLowerCase()))
      .sort((a,b)=>b.count-a.count);
    return `<div class="title"><div><h1>${title}</h1><p>${tr("Непрочитанные события по проектам","Unread changes by project")} · ${total}</p></div>${refresh}</div>
      <section class="panel changes-index"><div class="panelhead"><h2>${tr("Выберите проект","Choose a project")}</h2>
      <small>${tr("Просмотр не меняет отметку","Opening a project does not mark it as read")}</small></div>
      ${show.map(x=>{
        const p=byId(x.p);
        return `<a class="change-project" href="#changes/${esc(x.p)}">${letter(p)}
          <div><b>${esc(p.name)}${p.archived?" · "+tr("Архив","Archived"):""}</b><small>${esc(reviewedAt(x))}</small></div>
          <span class="unread ${x.count?"":"clear"}">${x.count||"✓"}</span>${icon("arrow",18)}</a>`;
      }).join("")||empty(tr("Нет доступных проектов по запросу","No matching projects available"))}</section>`;
  }
  const p=byId(view.p),query=search.trim().toLowerCase(),filtered=!!(changeFilter||sourceFilter||query);
  const rows=view.rows.filter(r=>{
    const task=p.tasks.find(t=>t.t===r.t);
    const searchable=[task?changeLabel(task):"",r.t,r.id,changeTitles()[r.kind],origins()[r.source],r.due,...r.categories.map(c=>kinds()[c])];
    return (!changeFilter||r.categories.includes(changeFilter))&&(!sourceFilter||r.source===sourceFilter)&&searchable.join(" ").toLowerCase().includes(query);
  });
  const selector=(id,label,value,labels)=>`<select id="${id}" aria-label="${label}">${options(["",...Object.keys(labels)],value,label,key=>labels[key])}</select>`;
  let day="";
  const list=rows.map(r=>{
    const date=dateKey(new Date(r.at));
    const group=day===date?"":`<h3 class="day-heading">${esc(shortDate(date))}</h3>`;
    day=date;
    return group+changeRow(p,r);
  }).join("");
  return `<div class="crumb">${link("changes",title)} / ${esc(p.p)}</div><div class="title"><div><h1>${esc(p.name)}</h1>
    <p>${esc(reviewedAt(view))}</p></div><div class="actions">${refresh}${link(projectURL(p,"log"),tr("Весь журнал","Full history"),"link","book")}</div></div>
    <section class="panel change-feed"><div class="panelhead"><h2>${tr("Не прочитано","Unread")} · ${view.count}</h2>
    <div class="filters">${selector("changeType",tr("Все изменения","All changes"),changeFilter,kinds())}${selector("changeSource",tr("Все источники","All sources"),sourceFilter,origins())}</div></div>
    ${view.rows.length?`<div class="batch-line"><small role="status">${tr("Показано ","Showing ")}${rows.length}${tr(" из "," of ")}${view.rows.length}${view.count>view.rows.length?tr(" · сначала самые ранние 50"," · oldest 50 first"):""}</small>
    ${filtered?btn("clearChanges",tr("Сбросить фильтры","Clear filters"),"close","plain"):""}</div>`:""}
    ${list||empty(view.count?tr("В этой подборке нет совпадений","No matches in this batch"):tr("Всё прочитано. История сохранена.","All caught up. History is preserved."))}
    ${view.receipt?`<div class="read-footer"><small>${filtered?tr("Сбросьте фильтры, чтобы отметить всю показанную группу.","Clear filters to mark the complete batch."):tr("Только показанные события этого проекта. Новые останутся непрочитанными.","Only the events displayed for this project. Later arrivals stay unread.")}</small>
    ${filtered?"":btn("readChanges",tr("Отметить прочитанным","Mark as read")+" · "+view.rows.length,"check","primary",view.p)}</div>`:""}</section>`;
}

function overview(page){
  if(page==="requests")return requestList();
  if(page==="changes")return changesView();
  if(page==="plan")return taskMap();
  if(page==="archive"){
    const archived=B.projects.filter(p=>p.archived&&findProjects(p));
    const tasks=all().filter(([p,t])=>!p.archived&&t.archived&&matches(p,t));
    return `<div class="title"><div><h1>${tr("Архив","Archive")}</h1><p>${tr("Откройте карточку, чтобы вернуть её в работу. Задачи архивных проектов остаются внутри них.","Open an item to restore it. Tasks in archived projects stay inside their projects.")}</p></div></div>
      ${archived.length?`<div class="tiles">${archived.map(tile).join("")}</div>`:""}
      <section class="panel archivedtasks"><div class="panelhead"><h2>${tr("Архивные задачи","Archived tasks")}</h2></div>${tasks.length?rows(tasks):empty(tr("Нет отдельных задач в архиве","No individually archived tasks"))}</section>`;
  }
  const items=all().filter(([p,t])=>!p.archived&&!t.archived&&passes(p,t));
  if(page==="queue"||page==="all"){
    const queue=page==="queue";
    return `<div class="title"><div><h1>${queue?tr("Очередь","Queue"):tr("Все задачи","All tasks")}</h1>
      ${queue?`<p>${tr("Сначала показаны задачи с выполненными зависимостями. Автозапуск выключен.","Tasks with completed dependencies appear first. Automatic runs are off.")}</p>`:""}</div>
      ${projects().length?createTask():B.owner?createProject():""}</div>
      ${queue?qwenQueue(items)+genQueue(items)+localQueue(items)+trialQueue(items):""}<section class="panel"><div class="panelhead"><h2>${queue?tr("Готовы к работе","Ready to start"):tr("Задачи проектов","Project tasks")}</h2>${filters(true,queue)}</div>
      ${queue?queueRows(items):rows(items)}</section>`;
  }
  if(!B.projects.length&&!search)return welcome();
  const issues=items.filter(([,t])=>blocked(t)),list=projects().filter(findProjects);
  const caption=search?tr("Результаты поиска","Search results"):tr("Картотека задач, решений и материалов","Tasks, decisions and reference files");
  return `<div class="title"><div><h1>${home()}</h1><p>${caption}</p></div><div class="actions">${B.owner?btn("readPacket",openLabel(),"send")+importButton()+createProject():""}</div></div>
    <div class="tiles">${list.map(tile).join("")||empty(tr("Нет активных проектов по этим условиям","No matching active projects"))}</div>
    <div class="overview"><section class="panel"><div class="panelhead"><h2>${tr("Задачи","Tasks")} ${link("all",tr("Все →","All →"),"link")}</h2>${filters()}</div>
      ${rows(search?items:items.slice(0,6))}</section>
    <section class="panel issues"><div class="panelhead"><h2>${tr("Блокеры","Blockers")} <em>${issues.length}</em></h2></div>
    ${issues.map(([p,t])=>`<a href="#${taskURL(p,t)}"><small>${esc(p.name)} · ${esc(t.t)}</small><strong>${esc(t.questions||t.title)}</strong><span>${esc(t.next)}</span></a>`).join("")||empty(tr("Открытых блокеров нет","No open blockers"))}</section></div>`;
}
function queueRows(items){
  const q=items.filter(([,t])=>t.status===B.states[0]&&!locked(t));
  const ready=([p,t])=>t.deps.every(id=>p.tasks.some(x=>x.t===id&&closed(x)));
  return rows(q.filter(ready))+`<div class="panelhead"><h2>${tr("Ожидают зависимости","Waiting for dependencies")}</h2></div>`+rows(q.filter(x=>!ready(x)));
}
function evidenceLink(ref,task){
  const file=task?.files?.find(f=>f.id===ref);
  const resolved=file&&T?btn("download",file.name,"zip","plain",file.id):ext(ref,ref)||esc(file?.name||ref);
  return `<div class="evidence">${icon("attach",15)}${tr("Основание","Evidence")} · ${resolved}</div>`;
}

// Translate only system labels. Free-form messages and user-provided values stay verbatim.
function eventBody(e){
  if(e.meta?.kind==="qwen"){
    if(e.kind==="settle")return "Qwen · "+qwenStopped(e.meta.reason);
    if(e.kind==="execute")return tr("Разовое разрешение для Qwen","Qwen authorized once");
  }
  if(language!=="en")return e.body;
  const m=e.meta||{};
  switch(e.kind){
    case "transfer":return "Project imported · runs paused";
    case "replyMerge":return "Reply reviewed";
    case "replyUndo":return "Reply changes undone";
    case "calendar":return "Calendar event prepared";
    case "packet":return "Handoff packet created";
    case "create":return "Task created · "+profileName(m.profile)+" / "+m.role;
    case "project":return e.body.startsWith("Создан проект")?"Project created · "+m.name:"Project settings updated";
    case "snapshot":return "Snapshot #"+m.snapshot+" · "+profileName(m.profile);
    case "archive":return m.archived?"Archived":"Restored from archive";
    case "confirm":return "Confirmed complete";
    case "edit":return "Task updated";
    case "reopen":return "Returned to queue";
    case "execute":return m.kind==="contract"?"Synthetic contract check":m.kind==="local"?"Local request queued":m.kind==="fixture"?"Test queued":"One run authorized";
    case "cancelJob":return "Cancellation requested";
    case "jobUnknown":return "Review the result and cost before continuing.";
    case "pause":return e.body==="Общая пауза"?"All runs paused":"Global pause lifted";
    case "probe":return m.ok?"Connection checked":e.body;
    case "settle":return m.kind==="contract"?"Contract check stopped":m.kind==="local"?"Local run stopped":m.fixture?"Test cancelled":"Owner verified the cost · "+usd(m.cost);
    default:return e.body;
  }
}
function timeline(items){
  const replaced=new Map((D.events||[]).filter(e=>e.kind==="decision"&&e.meta.supersedes).map(e=>[e.meta.supersedes,e.id]));
  return items.map(e=>{
    const m=e.meta||{},task=T||P.tasks.find(t=>t.t===e.t);
    let details="";
    if(e.kind==="decision"){
      const by=replaced.get(e.id);
      const state=by?tr("Отменено решением #","Cancelled by #")+by:m.supersedes?tr("Заменяет #","Replaces #")+m.supersedes:"";
      const older=!by&&m.version&&task?.version!==m.version;
      details=`<div class="verdict ${by||older?"void":""}">#${esc(e.id)} ${esc(state)} ${older?tr("Другая версия · нужна сверка","Different version · review"):by?"":tr("Действует","In force")}</div>`;
    }
    if(e.kind==="ownerRequest")details=`<small>${tr("На момент записи","At the time")} · ${esc(requestNames()[m.status])} · #${esc(m.id||e.id)} · ${esc(reqVersion(m.context))}</small>
      ${m.choice>=0?`<p>${esc(m.alternatives[m.choice])}</p>`:""}${m.comment?`<p>${esc(m.comment)}</p>`:""}`;
    if(m.packetId)details=`<small>${esc(m.packetId)}</small>`;
    if(["replyMerge","replyUndo"].includes(e.kind))details=mergeEntry(e);
    if(T&&m.snapshot&&["snapshot","handoff"].includes(e.kind))details=btn("readSnapshot",tr("Открыть снимок","View snapshot"),"book","plain",m.snapshot);
    if(e.kind==="edit")details=`<details><summary>${tr("Изменённые поля","Changed fields")}</summary><pre>${esc(JSON.stringify(m.changes,null,2))}</pre></details>`;
    if(e.kind==="calendar")details=`<small>${esc(shortDate(m.due))} · SEQUENCE ${esc(m.sequence)}</small>`;
    if(["edit","replyMerge","replyUndo"].includes(e.kind)&&m.previous){
      if("due" in m.previous)details=`<div class="schedule-change">${esc(shortDate(m.previous.due))} → ${esc(shortDate(m.changes.due))}</div>`+details;
      if("priority" in m.previous)details=`<div class="schedule-change">${priorityName(m.previous.priority)} → ${priorityName(m.changes.priority)}</div>`+details;
    }
    if(!T&&e.t)details+=link(taskURL(P,e),e.t+" →","link");
    if(e.kind==="project"||e.kind==="create")details+=`<details><summary>${tr("При сохранении","Saved values")}</summary><pre>${esc(JSON.stringify(m,null,2))}</pre></details>`;
    if(e.kind==="jobResult"&&m.kind==="qwen")details+=qwenUsage(m);
    const name=m.kind==="qwen"&&["jobResult","settle"].includes(e.kind)?qwenTitle():e.kind==="jobResult"&&m.kind==="contract"?tr("Синтетический ответ","Synthetic reply"):e.kind==="jobResult"&&m.kind==="local"?tr("Локальная модель · CPU","Local model · CPU"):e.kind==="jobResult"&&m.kind==="fixture"?tr("Тест · без модели","Test · no AI"):e.kind==="jobResult"&&m.kind==="test"?tr("Проверка адаптера · без модели","Adapter test · no model"):eventName(e.kind);
    const run=D.runs?.find(r=>r.n===m.run);
    const info=[m.run?"№"+m.run:"",m.profile||run?.profile,m.role||run?.role,m.model||run?modelName(m.model||runModel(run)):"",m.version,m.usedUnits!=null?m.usedUnits+" "+trialUnit():m.cost!=null?usd(m.cost):""].filter(Boolean).join(" · ");
    return `<div id="event-${esc(e.id)}" class="entry ${esc(e.kind)}"><div class="meta"><b>${esc(e.author)}</b><span>${e.kind==="handoff"?icon("swap",16):""} ${esc(name)}</span><time datetime="${esc(e.at)}">${stamp(e.at)}</time></div>
      <div class="text">${esc(eventBody(e))}</div>${m.newRun&&e.kind==="handoff"?`<div class="transfer">${icon("arrow",16)} ${esc(["№"+m.newRun,modelName(m.newModel)].join(" · "))}</div>`:""}<small>${esc(info)}</small>${m.evidence&&e.kind!=="ownerRequest"?evidenceLink(m.evidence,task):""}${details}</div>`;
  }).join("")||empty(tr("Пока нет записей","No entries yet"));
}
const mode=p=>p.connection?.enabled?(p.connection.kind==="test"?tr("Тест подключения · без ИИ","Connection test · no AI"):p.connection.model):tr("Провайдер не настроен","Provider not configured");
const officeLabel=code=>({
  ready:tr("В норме","Ready"),degraded:tr("Есть замечания","Degraded"),unavailable:tr("Недоступно","Unavailable"),
  queued:tr("В очереди","Queued"),active:tr("В работе","Active"),blocked:tr("Блокер","Blocked"),
  review:tr("На проверке","Review"),done:tr("Закрыто в источнике","Done at source"),
  create:tr("Создать","Create"),update:tr("Обновить сведения","Update reference"),unchanged:tr("Без изменений","Unchanged")
})[code]||code;
function officeReference(x){
  return `<div class="office-ref"><b>${esc(x.source)} · ${esc(x.id)} · r${esc(x.revision)}</b>
    <small>${esc(x.scope)} · ${esc(x.build)} · ${esc(officeLabel(x.status))}</small>
    <span>${esc(x.title)}</span><code>${esc(x.evidence)}</code></div>`;
}
function officeView(x,preview=false){
  return `<div class="office-intro"><span class="pill ${x.health==="ready"?"green":""}">${esc(officeLabel(x.health)||"—")}</span>
    <h3>${esc(x.source)} / ${esc(x.scope)}</h3>
    <small>${tr("Сборка","Build")} ${esc(x.build||"—")} · r${x.revision} · ${tr("На момент","As of")} ${stamp(x.checkedAt)}</small>
    <details><summary>${esc(x.schema)} · SHA-256</summary><code>${esc(x.sha256)}</code></details></div>
    <div class="office-list">${x.items.map(i=>`<div class="office-row"><div><small>${esc(i.id)} · ${esc(officeLabel(i.status))}</small>
    <strong>${esc(i.title)}</strong><details><summary>${tr("Основание","Evidence")} · ${esc(i.evidence.split("@")[0])}</summary><code>${esc(i.evidence)}</code></details></div>
    ${preview?`<b>${esc(officeLabel(i.action))}${i.t?" · "+esc(i.t):""}</b>`:link(taskURL(P,i),i.t+" →","link")}</div>`).join("")||empty(tr("Только технический статус","Health information only"))}</div>`;
}
const changeName=key=>({
  health:tr("Состояние источника","Source health"),build:tr("Сборка","Build"),
  title:tr("Название в Office","Office title"),evidence:tr("Основание","Evidence"),
  status:tr("Статус в Office","Office status"),create:tr("Новая карточка","New task"),
  missing:tr("Нет в новом снимке","Absent from snapshot")
})[key]||key;
function changeView(c,first){
  const fmt=x=>!x?"—":["status","health"].includes(c.field)?officeLabel(x):x;
  const local=c.local?`<small>${tr("У вас","Local")} · ${esc(c.field==="status"?stateName(c.local):c.local)}</small>`:"";
  const warn=c.conflict?`<span class="conflict">${c.selectable?tr("Конфликт · локальное значение сохранится","Conflict · local value will be kept"):tr("Удаление исключено","Deletion blocked")}</span>`:"";
  return `<label class="office-row delta ${c.conflict?"conflicted":""}"><input type="checkbox" name="accepted" value="${esc(c.key)}"
     ${c.selectable?"":"disabled"} ${first&&c.selectable&&!c.conflict?"checked":""}>
    <span><b>${esc([c.id,changeName(c.field)].filter(Boolean).join(" · "))}</b>${warn}
    <span class="delta-values"><span>${esc(fmt(c.before))}</span><i aria-label="${tr("на","to")}">→</i><strong>${esc(fmt(c.after))}</strong></span>${local}</span></label>`;
}
function reviewCount(){
  const form=$("#editor"),output=$("#review-count");
  if(!output)return;
  const total=form.querySelectorAll("[name=accepted]").length,n=form.querySelectorAll("[name=accepted]:checked").length;
  output.textContent=tr("Принять ","Accept ")+n+tr(" · отклонить "," · decline ")+(total-n);
  form.querySelector("[type=submit]").textContent=n?tr("Принять выбранное","Accept selection"):tr("Зафиксировать отказ","Record rejection");
}
function totalsView(){
  const rows=D.reviews||[];
  if(!B.owner||!rows.length)return "";
  const n=k=>rows.reduce((acc,r)=>acc+r[k],0);
  return `<div class="totals"><div><strong>${tr("Итоги сверки","Review totals")} · ${rows.length}</strong>
    <div class="receipt-counts"><span>${tr("Принято","Accepted")} <b>${n("accepted")}</b></span><span>${tr("Отклонено","Declined")} <b>${n("rejected")}</b></span><span>${tr("Конфликты","Conflicts")} <b>${n("conflicts")}</b></span></div>
    <small>${tr("Конфликты уже учтены в решениях. В отчёте только счётчики.","Conflicts overlap the two outcomes. The receipt contains counts only.")}</small></div>
    ${btn("officeReport",tr("Скачать отчёт","Download receipt"),"zip")}</div>`;
}
function reviewHistory(){
  const events=(D.events||[]).filter(e=>["officeImport","officeRejected"].includes(e.kind)).reverse();
  if(!events.length)return "";
  const current=events.find(e=>e.kind==="officeImport");
  return `<details class="office-history"><summary>${tr("Предыдущие снимки и решения","Snapshot history")} · ${events.length}</summary>
  ${events.map(e=>{
    const x=e.meta,a=x.audit,label=e.kind==="officeRejected"?tr("Отклонено","Declined"):e===current?tr("Текущее","Current"):tr("Предыдущее","Superseded");
    return `<details><summary>${esc(x.source)} · r${x.revision} · ${label} · ${stamp(e.at)}</summary>
      ${a?["accepted","rejected","conflicts"].map((k,i)=>`<p>${[tr("Принято","Accepted"),tr("Отклонено","Declined"),tr("Конфликты","Conflicts")][i]} · ${esc(a[k].join(", ")||"—")}</p>`).join(""):""}
      <small>${tr("Хеш входного файла","Input digest")} · ${esc(x.sha256)}</small>
      ${e.kind==="officeImport"?x.items.map(item=>`<p>${esc(item.id+" · "+item.title+" · "+officeLabel(item.status))}<code>${esc(item.evidence)}</code></p>`).join(""):""}</details>`;
  }).join("")}</details>`;
}

const officeOutcome=k=>({
  accepted:tr("Принято","Accepted"), rejected:tr("Отклонено","Declined"), deferred:tr("Отложено","Deferred")
})[k];
function officeChannelView(ch,write){
  const {config:c,history,next,total}=ch,last=history[history.length-1],pending=last?.deferred.length;
  const action=pending?tr("Продолжить сверку","Resume review"):tr("Получить снимок","Fetch snapshot");
  const group=(h,k)=>`<p><b>${officeOutcome(k)} · ${h[k].length}</b>
    ${h[k].map(key=>{
      const [id,field]=key.split(".");
      return `<small>${esc(field?id+" · "+changeName(field):changeName(id))}</small>`;
    }).join(" / ")}</p>`;
  return `<section class="office-channel office-intro">
    <small>${tr("Учебный канал · только чтение · без сети","Sample channel · read only · offline")}</small>
    <h3>${esc(c.source+" / "+c.scope)}</h3>
    <p>${pending?tr("Осталось строк: ","Rows left: ")+pending+tr(". Завершите их до следующей версии.",". Finish these before the next revision."):
      next?tr("Доступна версия ","Available revision ")+next+" / "+total:tr("Все версии рассмотрены","All revisions reviewed")}</p>
    <div class="office-actions actions">
      ${write&&next?btn("officeRead",action+" · r"+next,"layers","primary",String(next)):""}
      ${write&&last&&!pending?btn("officeRead",tr("Повторить чтение","Read again")+" · r"+last.revision,"book","",String(last.revision)):""}
    </div>
    ${[...history].reverse().map(h=>`<details class="office-history" ${h===last?"open":""}>
      <summary>r${h.revision} · ${stamp(h.at)} · ${tr("Решения владельца","Owner choices")}</summary>
      ${["accepted","rejected","deferred"].map(k=>group(h,k)).join("")}
    </details>`).join("")}
  </section>`;
}
function officeTab(){
  const x=D.office,write=B.owner&&!P.archived,ch=D.officeChannel;
  function channel(suffix,name,slots){
    const belongs=m=>m?.source==="office-"+suffix&&m.scope==="demo-scope-"+suffix;
    if(x&&!belongs(x))return "";
    // A rejection advances the review cursor without changing the accepted snapshot.
    const last=[...(D.events||[])].reverse().find(e=>["officeImport","officeRejected"].includes(e.kind)&&belongs(e.meta));
    const rev=last?.meta.revision??x?.revision??0;
    if(rev>slots.length||(!rev&&(last||x)))return "";
    const next=slots[rev],again=slots[rev-1],label=rev===0?tr("Получить снимок · Пример ","Fetch snapshot · Sample ")+name+" · r1":
      rev===1&&suffix==="a"?tr("Сравнить с примером А · r2","Compare sample A · r2"):
      tr("Получить обновление ","Fetch update ")+name+" · r"+(rev+1);
    return `<div class="actions">
      ${next?btn("officeDemo",label,rev?"layers":"book","",String(next)):`<b>${tr("Все версии рассмотрены","All revisions reviewed")}</b>`}
      ${again?btn("officeDemo",tr("Повторить чтение ","Read again ")+name+" · r"+rev,"book","plain",String(again)):""}
      ${last?.kind==="officeRejected"?`<small>r${rev} · ${tr("Отклонено","Declined")}</small>`:""}
    </div>`;
  }
  const reads=write&&!ch?channel("a",tr("А","A"),[1,3,5])+channel("b",tr("Б","B"),[2,4]):"";
  const links=(x?.items||[]).map(item=>{
    const t=(P.tasks||[]).find(t=>t.t===item.t);
    if(!t)return "";
    const local=[item.id,stateName(t.status),t.due].filter(Boolean).join(" · ");
    return `<div class="office-row"><div><small>${esc(local)}</small><strong>${esc(t.title)}</strong></div>
      ${link(taskURL(P,t),t.t+" →","link")}</div>`;
  }).join("");
  return `<div class="panelhead"><h2>Office · ${tr("Снимки","Snapshots")}</h2>
    ${write&&!ch?`<div class="office-actions actions">
      ${!x&&!D.reviews?.length?btn("officeConfigure",tr("Импорт настроек","Import settings"),"layers","primary"):""}
      ${btn("officeFile",tr("Выбрать пакет","Select packet"),"attach",x?"primary":"")}</div>`:""}</div>
    <div class="pad">
    ${ch?officeChannelView(ch,write):""}
    ${reads?`<section class="office-intro"><h3>${tr("Учебное чтение · без сети","Read a sample · offline")}</h3>
      <p>${x?tr("Повторное чтение не меняет карточки. Новая версия требует подтверждения.",
        "Reading again leaves cards unchanged. New versions need confirmation."):
        tr("Для каждого примера выберите отдельный учебный проект. Получите снимок и проверьте его до привязки.",
        "Use a separate sandbox project per sample. Fetch a snapshot and review it before linking.")}</p>${reads}</section>`:""}
    <p>${tr("Нет подключения к Office. Статус источника и статус карточки Atlas учитываются отдельно.",
      "No live Office connection. Source status and Atlas task status are separate.")}</p>
    ${links?`<details class="office-history"><summary>${tr("Карточки в Atlas","Cards in Atlas")} · ${x.items.length}</summary>${links}</details>`:""}
    ${totalsView()}${x?officeView(x):ch?`<p>${tr("Принятых данных пока нет. Откройте очередь выше.","No accepted data yet. Review the queue above.")}</p>`:`<div class="office-empty"><h3>${tr("Источник пока не привязан","No source linked yet")}</h3>
    <p>${tr("Для импорта файла нужны JSON и отдельно полученный SHA-256.",
    "File import needs JSON and an independently supplied SHA-256.")}</p></div>`}
    ${ch&&!x?"":reviewHistory()}</div>`;
}
function officeConfigPicker(){
  const template=s=>btn("officeConfigFile",tr("Пример ","Sample ")+(s==="a"?tr("А","A"):tr("Б","B"))+" · JSON","zip","",s);
  present("officeConfigPreview",tr("Импорт настроек","Import settings"),
    `<section class="office-channel"><b>${esc(P.name+" · "+P.p)}</b>
      <p>${tr("Скачайте настройки А или Б для этого проекта и выберите сохранённый JSON. Оба источника встроены в Atlas. Никаких адресов, путей или ключей.",
        "Download settings A or B for this project and select the saved JSON. Both sources are built into Atlas. No addresses, paths or keys.")}</p>
      <div class="office-actions actions">${template("a")}${template("b")}</div>
      <label class="field">${tr("Файл настроек","Settings file")} · JSON · 2 KiB<input type="file" name="file" accept=".json,application/json" required></label>
    </section>`,tr("Предпросмотр","Preview"),{p:P.p});
}
function officeConfigReview(data,x){
  if(P?.p!==data.p||!dialog.open)return;
  if(x.state==="duplicate"){dialog.close();return toast(tr("Настройки уже приняты","Already configured"))}
  const c=x.config;
  present("officeConfigApply",tr("Проверить настройки","Review settings"),
    `<section class="office-channel"><small>${esc(c.schema)}</small><h3>${esc(P.name+" · "+c.project)}</h3>
      <p>${esc(c.source+" / "+c.scope)} · ${tr("Версий","Revisions")} · ${x.total}</p>
      <p>${tr("Только чтение встроенных примеров без сети. Подтверждение закрепит источник за этим проектом. Сменить его или подменить очередь файлом нельзя.",
        "Read-only built-in samples, no network. Confirming permanently binds this source to the project. You cannot switch it or bypass the queue with a file.")}</p>
      <small>${tr("Карточки создаются только при отдельной сверке.","Cards require a separate review.")}</small>
      <details><summary>SHA-256</summary><code>${esc(x.sha256)}</code></details></section>`,
    tr("Подключить учебный канал","Enable sample channel"),{...data,preview:x.preview,confirmed:true});
}
function officeQueueCount(){
  const form=$("#editor"),filter=form.querySelector("#office-filter").value;
  let shown=0;
  const counts={accepted:0,rejected:0,deferred:0};
  for(const row of form.querySelectorAll("[data-office-change]")){
    const decision=row.querySelector("select").value;
    counts[decision]++;
    const show=filter==="all"||filter===decision||(filter==="conflict"&&row.dataset.officeChange==="conflict");
    row.hidden=!show;
    if(show)shown++;
  }
  form.querySelector("#office-no-matches").hidden=!!shown;
  form.querySelector("#office-count").textContent=Object.keys(counts).map(k=>officeOutcome(k)+" "+counts[k]).join(" · ");
}
function officeQueue(p,x){
  if(P?.p!==p)return;
  if(x.state==="duplicate")return toast(tr("Уже рассмотрено. Повтора записи нет.","Already reviewed. No duplicate saved."));
  const revision=x.revision;
  const filterName=k=>({all:tr("Все строки","All rows"),conflict:tr("Конфликты","Conflicts")})[k]||officeOutcome(k);
  const row=c=>{
    const title=[c.id,changeName(c.field)].filter(Boolean).join(" · ");
    const options=c.selectable?["deferred","accepted","rejected"]:["deferred","rejected"];
    const option=k=>({accepted:tr("Принять","Accept"),rejected:tr("Отклонить","Decline"),deferred:tr("Отложить","Defer")})[k];
    const fmt=v=>!v?"—":["health","status"].includes(c.field)?officeLabel(v):v;
    const card=D.office?.items?.find(i=>i.id===c.id);
    return `<div data-office-change="${c.conflict?"conflict":"regular"}">
      <section class="office-choice${c.conflict?" conflicted":""}">
        <b>${esc(title)}</b>${card?`<small>Atlas · ${esc(card.t)}</small>`:""}
        <div class="delta-values"><span>${esc(fmt(c.before))}</span><i>→</i><strong>${esc(fmt(c.after))}</strong></div>
        ${c.local?`<small>${tr("В Atlas","In Atlas")} · ${esc(c.field==="status"?stateName(c.local):c.local)}</small>`:""}
        ${c.conflict?`<p class="conflict">${c.selectable?tr("Конфликт. Локальное название сохранится.","Conflict. Your local title stays."):tr("Нет в источнике. Карточка останется.","Absent at source. Your card stays.")}</p>`:""}
        ${choice("officeDecision",tr("Решение","Choice")+" · "+title,options,"deferred",option)}
      </section></div>`;
  };
  present("officeDecide",tr("Очередь изменений","Change queue")+" · r"+revision,
    `<div class="diff-caption"><b>${esc(P.name+" · "+p)}</b><p>${esc(x.source+" / "+x.scope)} · ${stamp(x.checkedAt)}</p>
      <small>${tr("Было → пришло. Меняются только сведения Office. Подтверждённые решения окончательны для этой версии.",
        "Previous → incoming. Only Office details change. Confirmed choices are final for this revision.")}</small>
      <details><summary>SHA-256</summary><code>${esc(x.sha256)}</code></details></div>
    <label class="field">${tr("Фильтр","Filter")}
      <select class="office-filter" id="office-filter">${["all","conflict","accepted","rejected","deferred"].map(k=>`<option value="${k}">${filterName(k)}</option>`).join("")}</select>
    </label>
    <div class="office-queue">${x.changes.map(row).join("")}</div>
    <small id="office-no-matches" hidden>${tr("Подходящих строк нет","No matching rows")}</small>
    <b id="office-count" role="status"></b>
    <small>${tr("Сохраняются все строки, включая скрытые фильтром. Отложенные останутся в очереди. Для следующей версии завершите их сверку.",
      "Saving includes rows hidden by filters. Deferred rows stay in the queue. Finish them before the next revision.")}</small>`,
    tr("Сохранить решения","Save choices"),{p,revision,preview:x.preview,keys:x.changes.map(c=>c.key)});
  officeQueueCount();
}
function officeUpload(){
  return present("officePreview",tr("Проверить пакет Office","Check Office packet"),
    `<p>${tr("Выберите технический пакет atlas-office-meta/2 в UTF-8. Сверьте хэш по отдельному доверенному каналу. Не загружайте базы, личные сведения, пароли или документы.",
    "Select an atlas-office-meta/2 technical packet in UTF-8. Verify its digest independently. Never upload databases, personal records, passwords or documents.")}</p>
    <label class="field">JSON · 32 KiB<input required type="file" accept=".json,application/json" name="file"></label>`+
    field("sha256",tr("Ожидаемый SHA-256","Expected SHA-256"),"","input",64,true),tr("Предпросмотр","Preview"),{p:P.p});
}
function officeReview(data,x,demo=false){
  if(P?.p!==data.p)return;
  if(x.state==="duplicate"){
    dialog.close();toast(tr("Этот пакет уже рассмотрен. Повторной записи нет.","Already reviewed. No changes.")+" · "+x.source+" · r"+x.revision);return;
  }
  const first=!D.office;
  const affected=new Set(x.changes.map(c=>c.id).filter(Boolean));
  const local=(D.office?.items||[]).filter(i=>affected.has(i.id)).map(i=>i.id+" → "+i.t);
  const mapping=local.length?`<small>${tr("Связанные карточки Atlas","Linked Atlas cards")} · ${esc(local.join(" · "))}</small>`:"";
  const label=first?tr("Принятие закрепит этот источник за проектом. Для примера нужен учебный проект.","Accepting binds this source to the project. Use samples in a sandbox project."):
    tr("Выберите изменения источника. Ваши правки и сроки сохранятся.","Choose source changes. Local edits and dates stay intact.");
  present("officeApply",tr("Сверка Office","Review Office changes"),
    `<div class="diff-caption"><small>${demo?tr("Учебный пример","Demo sample"):"JSON"} · ${esc(P.name)} · ${esc(P.p)}</small>
      <h3>${esc(x.source+" / "+x.scope)} · r${x.revision}</h3>
      <small>${stamp(x.checkedAt)}</small><p>${label}</p>${mapping}
      ${demo?`<p>${tr("Учебный снимок из Atlas. Закрытие задачи в источнике не закрывает карточку. Пропущенные карточки сохраняются.",
        "Built-in sample. Closing a task at the source leaves the Atlas card open. Missing cards are kept.")}</p>`:""}
      <details><summary>SHA-256</summary><code>${esc(x.sha256)}</code></details></div>
    <div class="between"><b>${tr("Было → Пришло","Previous → Incoming")}</b>
    <div class="actions">${btn("pickClean",tr("Без конфликтов","Non-conflicting"),"check","plain")}${btn("pickNone",tr("Снять выбор","Clear"),"close","plain")}</div></div>
    <div class="deltas">${x.changes.map(c=>changeView(c,first)).join("")}</div>
    <small>${tr("Подтверждение записывает выбор и отклоняет остальные поля этой ревизии. «Отмена» оставляет всё без изменений.",
      "Confirming records your selection and declines the remaining fields for this revision. Cancel makes no changes.")}</small>
    <b id="review-count" role="status"></b>`,tr("Принять выбранное","Accept selection"),{...data,preview:x.preview,confirmed:true});
  reviewCount();
}

function runtimeName(){
  return B.local?tr("На компьютере","Local computer"):B.runtime==="pilot"?tr("Закрытый пилот","Private pilot"):tr("Контейнер Linux","Linux container");
}
const operationLabel=id=>({
  testRestore:tr("Пробное восстановление","Test restore"),prepareRollback:tr("Подготовка отката","Rollback preparation"),
  changed:tr("Повторите проверку","Check again"),restore:tr("Сбой восстановления","Restore failed"),
  capacity:tr("Превышен размер","Size limit"),missing:tr("Копия недоступна","Unavailable backup"),
  records:tr("Ошибка сверки записей","Record check failed"),checksum:tr("Ошибка SHA-256","SHA-256 mismatch"),timeout:tr("Истекло время проверки","Timeout"),
  startup:tr("Запуск Atlas","Atlas started"),check:tr("Проверка БД","Database check"),backup:tr("Резервная копия","Backup"),cliBackup:tr("Копия через CLI","CLI backup"),
  copy:tr("Ошибка копирования или проверки","Copy or validation failed"),limit:tr("Перенесите копию в другое хранилище","Move a backup to separate storage"),
  space:tr("Мало места на диске","Insufficient disk space"),directory:tr("Проверьте каталог копий","Check backup directory"),
  database:tr("Нужна проверка базы","Review database integrity"),interrupted:tr("Операция прервана","Operation interrupted"),
  ok:tr("Успешно","OK"),error:tr("Ошибка","Error"),pending:tr("Выполняется","Pending")
})[id]||id;
function operationLine(r){
  return r?`<div class="op-line"><div>${esc(operationLabel(r.action))}<small>${stamp(r.at)}</small></div>
    <b class="op-${esc(r.outcome)}">${esc(operationLabel(r.reason||r.outcome))}</b></div>`:"—";
}
async function systemStatus(){
  const x=B.owner?await api("operations"):null;
  const back=x?.backup;
  const main=`<div class="health-card"><div><small>Qury Atlas · ${esc(B.version)}</small>
    <strong>${runtimeName()}</strong></div><b>${B.owner?tr("Владелец","Owner"):tr("Чтение","Read only")}</b></div>
    <small>${B.runtime==="pilot"?tr("Только ручная работа. Вызовы моделей запрещены.","Manual only. Provider calls are blocked."):
    B.paused||x?.fault?tr("Запуски на паузе","Runs paused"):B.projects.some(p=>p.connection.enabled)?
    tr("Доступны настроенные профили. Запуск требует подтверждения.","Configured profiles available. Each run needs approval."):
    tr("Внешние провайдеры не настроены","No external providers configured")}</small>`;
  const localStatus=B.runtime==="pilot"||!B.projects.length?"":`<small>${localTitle()} · ${B.projects.some(p=>p.localModel?.enabled)?
    tr("Проверена · проекты с лимитом","Verified · projects with a limit")+" "+B.projects.filter(p=>p.localModel?.limit>0).length:
    tr("Отключена или недоступна","Disabled or unavailable")}</small>`;
  const details=x?`<div class="ops">${localStatus}<h3>${tr("Хранилище","Storage")}</h3>
    <small>${tr("С момента","Started")} ${stamp(x.started)} · SQLite ${(x.dbBytes/1048576).toFixed(2)} MiB · ${tr("свободно","free")} ${x.freeMiB} MiB</small>
    ${x.check?operationLine(x.check):""}
    <div class="actions">${btn("checkDatabase",tr("Проверить БД","Check database"),"check")}
    ${btn("backupForm",tr("Создать копию","Create backup"),"box","primary")}
    ${btn("recoveryList",recoveryTitle(),"clock")}</div>
    <h3>${tr("Последняя проверенная копия","Last validated backup")}</h3>
    ${back?`<div class="office-ref"><b>${stamp(back.at)} · ${back.size} B</b>
      <small>${back.name?esc(back.name)+(back.present?"":" · "+tr("перемещена или изменена","moved or changed")):tr("Путь хранится у оператора","Location known to the operator")}</small>
      <code>SHA-256 ${esc(back.sha256)}</code></div>`:`<p>${tr("В этом журнале копий пока нет.","No backups recorded here yet.")}</p>`}
    <small>${tr("В папке backups","In backups")} · ${x.count}/${x.limit} · ${tr("Скопируйте на отдельный защищённый носитель.","Keep an independent protected copy.")}</small>
    <div><small>${tr("Последний успех операции","Last successful operation")}</small>${operationLine(x.success)}</div>
    <div><small>${tr("Последняя ошибка","Last error")}</small>${x.error?operationLine(x.error):tr("Ошибок не зарегистрировано","No errors recorded")}</div>
    <details><summary>${tr("История обслуживания","Operations log")}</summary>${x.history.map(operationLine).join("")}</details></div>`:"";
  return present("",tr("Состояние Atlas","Atlas status"),main+details+
    `<div class="actions">${btn("logout",tr("Выйти","Sign out"))}${B.local&&B.owner?btn("stop",tr("Остановить Atlas","Stop Atlas"),"close","plain"):""}</div>`,"");
}

const recoveryTitle=()=>tr("Пробное восстановление","Test restore");
const recoveryErrors=()=>({
  checksum:tr("SHA-256 не совпал. Сохраните файл для разбора и выберите другую копию.","SHA-256 mismatch. Keep this file for review and select another backup."),
  missing:tr("Файл недоступен. Обновите список копий.","Backup unavailable. Refresh the list."),
  capacity:tr("Превышен предел размера или числа записей. См. docs/RECOVERY.md.","Size or record limit exceeded. See docs/RECOVERY.md."),
  space:operationLabel("space"),database:tr("Проверьте схему SQLite, связи и контрольные суммы вложений.","Check SQLite schema, references and attachment hashes."),
  restore:tr("Не удалось запустить временный экземпляр. Проверьте диск и права.","Could not restore the temporary instance. Check disk and permissions."),
  records:tr("Не прошла сверка записей или превышены лимиты. Сохраните оригинал и проверьте другую копию.","Record checks failed or limits were reached. Preserve the original and check a different backup."),
  timeout:tr("Проверка превысила 45 секунд. Попробуйте автономную проверку.","The 45 second check timed out. Try an offline review.")
});
function readyNotice(r){
  return `<div class="move-hash"><b>${tr("Папка отката занята","Rollback folder in use")}</b>
    <code>rollback-ready/atlas.sqlite3</code>
    ${r.ok?`<small>${tr("Проверенная копия на паузе. SHA-256 подготовленного файла","Paused copy. Prepared file SHA-256")}</small><code>${esc(r.sha256)}</code>`:
    `<p>${tr("Целостность не подтверждена. Не используйте эту папку.","Integrity unverified. Do not use this folder.")}</p>`}
    <small>${tr("Автоматической замены нет. Перед следующей подготовкой оператору нужно сохранить папку отдельно.","No automatic replacement. Have the operator preserve this folder separately before preparing another.")}</small></div>`;
}
async function recoveryList(){
  const r=await api("recoveryList");
  return present("",recoveryTitle(),`<div class="recovery">
    <div class="move-intro"><b>${tr("Выберите резервную копию","Choose a backup")}</b>
    <p>${tr("Atlas проверит SHA-256 и откроет копию во временном экземпляре без сети. Рабочая база останется на месте.",
            "Atlas checks SHA-256 and opens a temporary instance offline. Your working database stays in place.")}</p></div>
    ${r.ready?readyNotice(r.ready):""}
    ${r.copies.length?r.copies.map(x=>`<article class="copy-row"><div class="between"><strong>${stamp(x.at)}</strong>
      ${btn("testRestore",tr("Проверить","Test"),"check","",x.name)}</div>
      <small>${esc(x.name)} · ${Math.ceil(x.size/1024)} KiB</small><code>${esc(x.sha256)}</code></article>`).join(""):
      `<p>${tr("В этом хранилище пока нет копий, созданных из панели.","This workspace has no backups created from the dashboard yet.")}</p>${btn("backupForm",tr("Создать копию","Create backup"),"box","primary")}`}
    <small>${tr("Для отдельного файла используйте команду из docs/RECOVERY.md. Загрузка баз через браузер отключена.",
      "For an independent file see docs/RECOVERY.md. Database uploads are disabled.")}</small>
    <div>${btn("system",tr("Состояние Atlas","Atlas status"),"box","plain")}</div></div>`,"");
}
function recoveryReport(r,prepared=false){
  const back=btn("recoveryList",tr("К списку копий","Back to backups"),"clock","plain");
  if(!r.ok)return present("",recoveryTitle(),`<div class="recovery" data-check="failed"><h3>${tr("Восстановление не подтверждено","Restore not verified")}</h3>
    <p class="recover-warn">${esc(recoveryErrors()[r.reason]||operationLabel(r.reason))}</p><div>${back}</div></div>`,"");
  const can=!r.ready&&!r.live.unknown;
  const stats=[["projects","Проекты","Projects"],["tasks","Задачи","Tasks"],["events","События","Events"],["decisions","Решения","Decisions"],
    ["files","Вложения","Attachments"],["snapshots","Снимки","Snapshots"],["runs","Назначения","Assignments"],["requests","Записи запросов","Request events"]];
  const headline=prepared?tr("Копия для отката готова","Rollback copy prepared"):tr("Копия восстановлена","Backup restored");
  const text=prepared?tr("Рабочая база не менялась. Для перехода потребуется остановка и отдельный запуск оператором.",
        "The working database is unchanged. Switching requires a manual stop and separate start by the operator."):
    tr("Временный экземпляр проверен и удалён. Рабочая база не менялась.","Temporary instance checked and removed. Working database unchanged.");
  return present(can?"prepareRollback":"",recoveryTitle(),`<div class="recovery" data-check="${prepared?"prepared":"verified"}">
    <div class="recover-pass" role="status">${icon("check",22)}<div><h3>${headline}</h3><p>${text}</p></div></div>
    ${r.ready?readyNotice(r.ready):""}
    <div class="between"><strong>${stamp(r.at)}</strong><small>SQLite · ${Math.ceil(r.size/1024)} KiB</small></div>
    <table><thead><tr><th>${tr("Состав","Contents")}</th><th>${tr("В копии","Backup")}</th><th>${tr("Сейчас","Live")}</th></tr></thead>
    <tbody>${stats.map(([key,ru,en])=>`<tr><th scope="row">${tr(ru,en)}</th><td>${r.counts[key]}</td><td class="${r.counts[key]!==r.live[key]?"changed":""}">${r.live[key]}</td></tr>`).join("")}</tbody></table>
    <small>${tr("Проверены связи задач, журнал, решения и байты вложений. Счётчики относятся к моменту копирования. Равные числа не гарантируют одинаковый текст.",
      "Checked task links, history, decisions and attachment bytes. Backup counts precede restore events. Equal counts can hide edits.")}</small>
    ${r.counts.unknown||r.live.unknown?`<p class="recover-warn">${tr("Запуски для сверки в копии и сейчас","Runs to reconcile, backup and live")} · ${r.counts.unknown} / ${r.live.unknown}</p>`:""}
    <div class="move-hash"><small>${tr("Исходная копия","Source backup")} · SHA-256 ✓</small><code>${esc(r.sha256)}</code></div>
    ${can?`<p class="recover-impact">${tr("Подготовка заново проверит резерв и сохранит отдельную базу всех проектов на паузе. В ней не будет более поздних правок. Переключения не произойдёт.",
      "Preparing repeats the check and saves a separate paused copy of all projects. Later edits stay in the live database. Atlas will not switch automatically.")}</p>`:""}
    <div class="actions">${back}${btn("saveRecovery",tr("Скачать отчёт","Save report"),"box","plain")}</div></div>`,
    can?tr("Подготовить откат","Prepare rollback"):"",{name:r.name,seal:r.seal,report:r});
}
function recoveryDownload(){
  const {seal,...report}=formState.record.report;
  saveBlob(new Blob([JSON.stringify({format:"qury-atlas/recovery-1",...report},null,2)],{type:"application/json"}),"atlas-recovery.json");
}

function backupForm(){
  return present("createBackup",tr("Создать резервную копию?","Create backup?"),
    `<p>${tr("В копию попадут все проекты и загруженные материалы. Atlas проверит целостность и сохранит файл в backups на том же диске. Сеансы и ключи не входят.",
    "Includes every project and uploaded file. Atlas validates the copy and saves it in backups on this disk. Sessions and credentials are excluded.")}</p>
    <small>${tr("Автоматического удаления нет. Восстановление выполняется оператором в отдельную папку.",
    "No automatic deletion. Restore into a separate directory through the operator.")}</small>`,
    tr("Создать и проверить","Create and verify"),{confirmed:true,requestId:crypto.randomUUID().replaceAll("-","")});
}
function adapterPanel(){
  return `<div class="pad plan"><h3>${tr("План подключения","Provider planning")}</h3>
    <p>${tr("Проверка без сети, сохранения ключа или запуска. Бюджет","Offline only. No key or model request. Budget")} · ${usd(P.budget)} · ${esc(mode(P))}</p>
    <div class="actions">${btn("planOpenAI",tr("Рассчитать резерв","Estimate reserve"),"layers")}
    ${btn("planLocal",tr("Локальный интерфейс","Local interface"),"server")}</div></div>`;
}
function planForm(){
  return present("providerPlan",tr("Резерв OpenAI Responses API","OpenAI Responses API reserve"),
    `<p>${tr("Введите проверенные цены в USD за миллион токенов. Расчёт не меняет бюджет и не подключает модель.",
    "Enter verified USD prices per million tokens. This calculation cannot change your budget or enable a model.")}</p>`+
    field("input_limit",tr("Лимит входа · от 32 768 токенов","Input cap · 32,768 tokens minimum"),"32768","input",8,true)+
    two(moneyField("input_rate",tr("Вход · USD","Input · USD")),moneyField("output_rate",tr("Выход · USD","Output · USD"))),
    tr("Рассчитать","Calculate"),{p:P.p,kind:"openai"});
}
function showPlan(x){
  const local=x.kind==="local";
  return present("",local?tr("Локальный интерфейс","Local interface"):tr("Оценка резерва","Reserve estimate"),
    `<div class="notice"><b>${local?tr("План · транспорт отключён","Plan · transport unavailable"):tr("Черновик · сеть выключена","Draft · network disabled")}</b></div>
    ${local?`<p>${tr("Потребуются изолированный процесс для одного проекта, приватный сокет и отдельное разрешение. Поиск моделей и подключение к общим службам отключены.",
      "Requires a dedicated process for one project, private socket and separate authorization. No model discovery or shared services.")}</p>`:
      `<h3>${usd(x.reserve)} · ${tr("на одно назначение","per assignment")}</h3><p>${tr("Остаток","Available")} ${usd(x.available)} · ${x.available<x.reserve?tr("Бюджета не хватает","Insufficient budget"):tr("Покрывает оценку","Covers estimate")}</p>
      <small>${tr("Лимит выхода 1 024 токена. Это оценка, не гарантия счёта. Нужны отдельные права, настройки оператора и подтверждение каждого запуска.",
        "Output cap 1,024 tokens. Actual charges can differ. Requires separate access, operator setup and confirmation per run.")}</small>`}
    ${B.runtime==="pilot"?`<small>${tr("Пилот запрещает внешние запуски.","Pilot mode blocks all provider calls.")}</small>`:""}
    <details><summary>${tr("Шаблон без секретов","Secret-free template")}</summary><pre>${esc(JSON.stringify(x.contract,null,2))}</pre></details>`,"" );
}

function project(tab){
  const items=P.tasks.filter(t=>(P.archived||!t.archived)&&passes(P,t));
  const flat=filter||search;
  const children=new Map();
  const ids=new Set(items.map(t=>t.t));
  for(const t of items){
    const key=!flat&&ids.has(t.parent)?t.parent:"";
    if(!children.has(key))children.set(key,[]);
    children.get(key).push(t);
  }
  function tree(id=""){
    return (children.get(id)||[]).map(t=>row(P,t,!!id,true)+(children.has(t.t)?`<div class="branch">${tree(t.t)}</div>`:"")).join("");
  }
  let content;
  if(tab==="office")content=officeTab();
  else if(tab==="team"){
    content=`<div class="panelhead"><h2>${tr("Разрешённые профили","Allowed profiles")}</h2><small>${esc(mode(P))}</small></div>`+
    [...new Set([...allowed(P),...P.tasks.filter(active).map(t=>t.profile)])].map(name=>{
      const tasks=P.tasks.filter(t=>t.profile===name&&active(t));
      return `<div class="member">${person(name)}<div>${tasks.map(t=>link(taskURL(P,t),t.role+" · "+t.t,"link")).join(" ")||tr("Без назначений","Unassigned")}</div><small>${allowed(P).includes(name)?[...new Set(tasks.map(t=>esc(modelName(t.model))))].join(", ")||manual():tr("Назначение отключено","Assignments disabled")}</small></div>`;
    }).join("")+(B.owner?adapterPanel():"");
  }else if(tab==="tasks"){
    const blank=!P.tasks.length?tr("Проект создан. Добавьте первую задачу и выберите исполнителя.","Project ready. Add your first task and choose a profile."):noItems();
    content=`<div class="panelhead"><h2>${tr("Дерево задач","Task tree")}</h2>${filters()}</div>${tree()||empty(blank)}`;
  }else content=timeline(D.events.filter(e=>tab==="log"||e.kind==="decision").reverse());
  return `<div class="crumb">${link("home",home())} / ${esc(P.p)}</div>
    ${P.tasks.length>=450?`<div class="notice">${tr("Задач с архивом","Tasks including archived")} · ${P.tasks.length}. ${tr("Перенос и пробное восстановление рассчитаны на 500 задач в проекте. Для новой работы создайте отдельный проект.","Transfer and test restore support 500 tasks per project. Start another project for new work.")}</div>`:""}
    <div class="title"><div><div class="actions"><h1>${esc(P.name)}</h1>${star(P)}</div><p>${esc(P.summary)}</p></div>
      <div class="actions">${link("changes/"+P.p,inboxTitle(),"link","clock")}${P.office?ext(P.office,"Office"):""}${B.owner?btn("transferPreview",transferTitle(),"swap")+btn("projectZip",tr("Отчёт ZIP","Report ZIP"),"zip","plain"):""}
      ${B.owner?P.archived?btn("archiveProject",tr("Восстановить проект","Restore project"),"box"):btn("editProject",tr("Настройки","Settings"),"edit"):""}
      ${P.archived?"":createTask()}</div></div>
    ${P.archived||P.paused?`<div class="notice">${P.archived?tr("Проект в архиве","Project archived"):tr("Запуски проекта приостановлены","Project runs paused")}</div>`:""}
    <div class="tabs">${[["tasks",tr("Задачи","Tasks")],["office","Office"],["decisions",tr("Решения","Decisions")],["team",tr("Команда","Team")],["log",tr("Журнал","Activity")]].map(([k,label])=>link(projectURL(P,k),label,tab===k?"currenttab":"")).join("")}</div>
    <section class="panel">${content}</section>`;
}

// Qwen is a local, one-shot generation route. Contract checks never start it.
const qwenTitle=()=>tr("Генерация · Qwen","Qwen generation");
const qwenStopped=reason=>({
  cancelled:tr("Отменено","Cancelled"),interrupted:tr("Прервано","Interrupted"),
  timeout:tr("Время истекло","Timed out"),unavailable:tr("Модель недоступна","Model unavailable"),
  invalid:tr("Ответ не прошёл проверку","Response rejected")
})[reason]||tr("Запуск остановлен","Run stopped");
function qwenState(job){
  if(job.state==="running")return job.phase==="executing"?tr("Генерация","Generating"):
    job.phase==="queued"?tr("В очереди","Queued"):tr("Запуск","Starting");
  return {completed:tr("Ответ получен","Reply saved"),settled:tr("Остановлено","Stopped"),
    cancelling:tr("Отмена запрошена","Cancellation requested")}[job.state]||tr("Проверьте журнал","Check history");
}
function qwenBlock(){
  const q=D.qwen;
  if(B.runtime==="pilot"||!q?.ready){
    const parts=q?.reason?.split(" / ");
    return parts?.[language==="en"?1:0]||q?.reason||tr("Локальный запуск отключён","Local launch is off");
  }
  if(paused(P))return tr("Запуски приостановлены","Runs paused");
  if(!allowed(P).includes(T.profile))return tr("Профиль отключён","Profile disabled");
  if(blocked(T)||T.deps.some(id=>!P.tasks.some(t=>t.t===id&&closed(t))))return tr("Сначала устраните блокер и закройте зависимости.","Clear blockers and finish dependencies first.");
  if(P.tasks.some(t=>t.job?.state==="unknown"))return tr("Сначала сверьте расходы.","Reconcile costs first.");
  return "";
}
function qwenUsage(m){
  const u=m.usage;
  if(!u)return "";
  return `<small class="qwen-usage">${tr("Токены · вход / выход","Tokens · in / out")} ${esc(u.inputTokens)} / ${esc(u.outputTokens)}
    · ${esc(u.totalMs)} ${tr("мс","ms")} · ${tr("Пик RAM","Peak RAM")} ${(u.peakBytes/1048576).toFixed(1)} MiB${m.finish==="unknown"?" · "+tr("Проверьте полноту ответа","Check for truncation"):""}</small>`;
}
const qwenStop=(p,t)=>t.job.state==="running"?btn("qwenCancel",tr("Отменить запуск","Cancel run"),"close","",p.p+"/"+t.t+"/"+t.job.id):"";
function qwenQueue(items){
  const jobs=items.filter(([,t])=>t.job?.kind==="qwen"&&locked(t));
  if(!B.owner||!jobs.length)return "";
  return `<section class="trial-box qwen-box" id="qwen-queue"><strong>${qwenTitle()} · ${jobs.length}</strong>
    ${jobs.map(([p,t])=>`<div class="trial-line"><div>${link(taskURL(p,t),t.title,"link")}
      <small>${esc(p.name)} · №${esc(t.run)} · ${qwenState(t.job)}</small></div>${qwenStop(p,t)}</div>`).join("")}</section>`;
}
function qwenPanel(){
  const q=D.qwen,j=T.job;
  if(!B.owner||(j?j.kind!=="qwen":P.archived||!active(T)||T.model!=="manual"))return "";
  const reason=j?"":qwenBlock();
  const entry=j&&D.events.find(e=>e.meta?.id===j.id&&e.meta.kind==="qwen"&&["jobResult","settle"].includes(e.kind));
  const state=j?(entry?.kind==="settle"?qwenStopped(entry.meta.reason):qwenState(j)):
    reason?tr("Недоступно","Unavailable"):tr("Готово к предпросмотру","Ready to preview");
  let action="",body="";
  if(!j){
    if(!reason)action=btn("qwenSetup",tr("Выбрать контекст","Choose context"),"arrow","primary");
    body=`<small>${reason?esc(reason):tr("Одна короткая фраза на русском. Выберите поля или используйте встроенный пример.","One short reply in Russian. Choose fields or use the built-in sample.")}</small>`;
  }else if(locked(T)){
    action=`<div class="actions">${qwenStop(P,T)}${!P.paused?btn("pauseProject",tr("Пауза проекта","Pause project"),"pause","plain",P.p):""}</div>`;
    body=`<small>${tr("Отмена доступна в очереди и во время обработки.","Cancel while queued or generating.")} · ${link("queue",tr("Очередь","Queue"),"link")}</small>`;
  }else{
    if(entry)action=link(taskURL(P,T)+"/"+entry.id,tr("К записи","View event"),"link");
    if(entry?.kind==="jobResult")body=`<blockquote class="qwen-answer">${esc(entry.body)}</blockquote>${qwenUsage(entry.meta)}`;
    body+=`<small>${tr("Рабочий результат не изменён. Для нового запуска передайте задачу.","Working result unchanged. Hand off for another run.")}</small>`;
  }
  const model=j?.model||q?.model;
  return `<section class="trial-box qwen-box" id="qwen-panel"><div class="trial-line"><div>
    <div class="actions"><strong>${qwenTitle()}</strong><span role="status" class="${reason||j?.state==="settled"?"gen-off":"trial-tag"}">${esc(state)}</span></div>
    <small>${model?esc(model)+" · ":""}CPU · ${tr("без сети","offline")} · $0 · №${esc(T.run)}</small></div>${action}</div>${body}</section>`;
}
const qwenChanged=()=>tr("Карточка или разрешение изменились. Откройте новый предпросмотр.","Task or permission changed. Open a new preview.");
function qwenCurrent(r){
  return B.owner&&P?.p===r.p&&T?.p===r.p&&T.t===r.t&&T.rev===r.rev&&T.run===r.run
    &&location.hash.slice(1).split("/").slice(0,3).join("/")===taskURL(P,T)
    &&!T.job&&!P.archived&&active(T)&&T.model==="manual"&&!qwenBlock();
}
function qwenLimits(route){
  const l=route.limits;
  return `<div class="qwen-spec">
    <div class="trial-line"><strong>${esc(route.model)}</strong><span class="trial-tag">${tr("Локально","Local")} · $0</span></div>
    <div class="gen-meters"><span>RAM<b>≤ ${esc(l.memoryMiB)} MiB</b></span>
    <span>CPU<b>${esc(l.threads)} × ${esc(l.seconds)} ${tr("с","s")}</b></span>
    <span>${tr("Контекст","Context")}<b>${esc(l.contextTokens)} ${tr("токенов","tokens")}</b></span>
    <span>${tr("Ответ","Output")}<b>≤ ${esc(l.outputTokens)} ${tr("токенов","tokens")}</b></span></div></div>`;
}
function qwenSetup(){
  const r=ident(),fields=Object.entries(genFields()).filter(([k])=>T[k]?.trim());
  if(!qwenCurrent(r))throw Error(qwenChanged());
  present("qwenPreview",qwenTitle(),qwenLimits(D.qwen)+
    `<fieldset class="gen-pick"><legend>${tr("Поля для Qwen","Fields for Qwen")}</legend>
      <small>${tr("Без отметок модель получит только пример. Выбор поля заменит пример.","Leave all unchecked for the sample alone. Selected fields replace the sample.")}</small>
      <div class="actions">${fields.map(([k,n])=>tick("selection",n,k)).join("")}</div>
      <blockquote class="qwen-answer">${esc(D.qwen.sample)}</blockquote>
      <small class="qwen-picked">${tr("Вход заменён выбранными полями. До 1024 байт вместе с ключами JSON.","The selected fields replace the sample. Up to 1,024 bytes including JSON keys.")}</small></fieldset>
     <small>${tr("До подтверждения модель не запускается. Проверьте точный текст на следующем экране.","The model waits for approval. Review the exact input on the next screen.")}</small>`,
    tr("Предпросмотр","Preview"),r);
}
function qwenReview(data,v){
  const s=v.scope,r=s?.route;
  if(!qwenCurrent(data)||!s||s.p!==data.p||s.t!==data.t||s.rev!==data.rev||s.run!==data.run
    ||s.profile!==T.profile||s.role!==T.role||s.version!==T.version||r?.model!==D.qwen.model
    ||!Object.keys(D.qwen.limits).every(k=>D.qwen.limits[k]===r?.limits?.[k])
    ||JSON.stringify(r?.selection)!==JSON.stringify(data.selection)
    ||typeof v.prompt!=="string"||!v.prompt||typeof v.ticket!=="string"||!v.ticket
    ||v.expiresIn!==90||v.delay!==5)throw Error(qwenChanged());
  const deadline=Date.now()+v.expiresIn*1000;
  present("qwenReview",tr("Перед запуском Qwen","Review Qwen input"),qwenLimits(r)+
    `<div class="qwen-scope"><strong>${esc(P.name)} · ${esc(T.title)}</strong>
      <small>${esc(s.t)} · r${esc(s.rev)} · №${esc(s.run)} · ${esc(s.profile)} · ${esc(s.role)} · ${esc(s.version||"—")}</small></div>
     <div class="qwen-input"><b>${tr("Точный вход","Exact input")}</b> · ${r.selection.map(k=>genFields()[k]).join(" · ")||tr("Встроенный пример","Built-in sample")}
       <pre id="qwen-prompt" dir="ltr" tabindex="0"></pre></div>
     <small>${tr("Модель работает локально без сети и отвечает на русском. В Atlas останутся снимок карточки и запись в истории. Проверьте ответ перед использованием.",
       "The model runs offline and replies in Russian. Atlas saves a task snapshot and a history entry. Verify the reply before using it.")}</small>
     <div class="qwen-confirm"><b>${tr("Один запуск на назначение","One run per assignment")}</b>
       <small role="status" id="qwen-expiry">${tr("Подтвердите за 90 с. После 5 с в очереди начнётся обработка. Отменить можно на обоих этапах.",
         "Approve within 90 s. Processing starts after 5 s in the queue. Cancel at either stage.")}</small>
       <div class="actions">${btn("close",tr("Закрыть","Close"))}${btn("qwenAllow",tr("Разрешить один раз","Allow once"),"play","primary")}</div></div>`,"");
  const editor=$("#editor"),prompt=$("#qwen-prompt"),allow=editor.querySelector("[data-a=qwenAllow]");
  prompt.textContent=v.prompt;
  prompt.focus({preventScroll:true});
  // The ticket only lives in this dialog. No submit path, implicit Enter or retry.
  const expire=setTimeout(()=>{
    if(editor.isConnected&&dialog.open){
      allow.disabled=true;
      $("#qwen-expiry").textContent=tr("Срок истёк. Повторите предпросмотр.","Expired. Open a new preview.");
    }
  },v.expiresIn*1000);
  dialog.addEventListener("close",()=>clearTimeout(expire),{once:true});
  editor.addEventListener("keydown",e=>{if(e.key==="Enter"&&e.target.dataset.a!=="close")e.preventDefault()});
  allow.addEventListener("click",async e=>{
    e.stopPropagation();
    if(busy||allow.disabled||e.detail>1||!dialog.open||!editor.isConnected||formState?.op!=="qwenReview")return;
    busy=true;
    allow.disabled=true;
    clearTimeout(expire);
    try{
      if(!qwenCurrent(data)||Date.now()>=deadline||prompt.textContent!==v.prompt)throw Error(qwenChanged());
      await api("qwenAllow",{ticket:v.ticket,confirmed:true});
      if(editor.isConnected)dialog.close();
      await render();
      toast(tr("Запуск Qwen разрешён","Qwen run authorized"));
    }catch(err){
      fail(err);
    }finally{busy=false}
  });
}
const genTitle=()=>tr("Тест контракта","Contract test");
const disconnected=()=>tr("Без модели","No model");
const genStop=(p,t)=>btn("generationCancel",tr("Отменить проверку","Cancel check"),"close","",p.p+"/"+t.t+"/"+t.job.id);
function genQueue(items){
  const running=items.filter(([,t])=>t.job?.kind==="contract"&&locked(t));
  if(!B.owner||!running.length)return "";
  return `<section class="trial-box" id="generation-queue"><strong>${tr("Синтетическая проверка контракта","Synthetic contract check")}</strong>
    ${running.map(([p,t])=>`<div class="trial-line"><div>${link(taskURL(p,t),t.title,"link")}
      <small>${esc(p.name)} · №${t.run} · $0</small></div>${genStop(p,t)}</div>`).join("")}</section>`;
}
function genPanel(){
  const j=T.job;
  if(!B.owner||B.runtime==="pilot"||T.archived||P.archived||T.model!=="manual"||j&&j.kind!=="contract"||!j&&closed(T))return "";
  const busyNow=j&&locked(T);
  const entry=j&&D.events.find(e=>e.meta?.id===j.id&&e.meta?.kind==="contract"&&["jobResult","settle"].includes(e.kind));
  return `<section class="gen-panel"><div class="trial-line"><div class="actions"><strong>${genTitle()}</strong>
    <span class="gen-off">${disconnected()}</span></div>
    ${busyNow?genStop(P,T):btn("generationStatus",j?tr("Возможности","Capabilities"):tr("Проверить контракт","Check contract"),"server")}</div>
    ${busyNow?`<small>${tr("Синтетическая проверка в очереди. 5 секунд на отмену.","Synthetic check queued. Cancel within 5 seconds.")} · ${link("queue",tr("Очередь","Queue"),"link")}</small>`:entry?
    `<div class="gen-result"><b>${esc(jobName(j))} · №${T.run}</b><p>${esc(entry.body)}</p>
    <small>${tr("Рабочий результат сохранён без изменений","Working result unchanged")} · ${link(taskURL(P,T)+"/"+entry.id,tr("К записи","View event"),"link")}</small></div>`:
    `<small>${tr("Проверьте описание возможностей на синтетическом ответе.","Review capabilities using a synthetic reply.")}</small>`}</section>`;
}
const genFields=()=>({goal:tr("Цель","Goal"),criteria:tr("Критерии","Criteria"),summary:tr("Сводка","Summary"),next:tr("Дальше","Next step")});
function genSetup(r){
  const lim=r.limits,options=Object.entries(genFields()).filter(([k])=>T[k]?.trim());
  const checkable=!r.disabled&&!T.job&&!paused(P)&&!blocked(T)&&allowed(P).includes(T.profile)
    &&T.deps.every(id=>P.tasks.some(t=>t.t===id&&closed(t)))&&!P.tasks.some(t=>t.job?.state==="unknown");
  present("generationPreview",genTitle(),
    `<div class="gen-cap"><div class="trial-line"><b>atlas-local-text/1</b><span class="gen-off">${disconnected()}</span></div>
     <div class="gen-meters"><span>${tr("Загрузка","Download")}<b>≤ ${lim.downloadMiB} MiB</b></span>
     <span>RAM<b>≤ ${lim.memoryMiB} MiB</b></span><span>CPU<b>1 × ${lim.seconds} ${tr("с","s")}</b></span>
     <span>${tr("Токены","Tokens")}<b>${lim.contextTokens} / ${lim.outputTokens}</b></span></div>
     <small>${tr("Лимиты тестового контракта. Модель не запускается, память не измеряется.",
        "Test contract limits. No inference or memory measurement.")}</small></div>
     <details class="gen-document"><summary>${tr("Проверить JSON возможностей","Check capabilities JSON")}</summary>
      <p>${tr("Только описание. Проверка не устанавливает подключение и не доказывает изоляцию. Не добавляйте адреса и ключи.",
        "Declaration only. Validation cannot connect or verify isolation. Do not include URLs or keys.")}</p>
      <textarea id="gen-raw" rows="7" maxlength="4096" aria-label="JSON" spellcheck="false" autocomplete="off">${esc(JSON.stringify(r.example,null,2))}</textarea>
      ${btn("generationInspect",tr("Сверить с лимитами","Check limits"),"check")}<p id="gen-report" role="status"></p>
     </details>
     ${checkable?`<fieldset class="gen-pick"><legend>${tr("Вход для теста","Test input")}</legend>
       <small>${tr("По умолчанию используем встроенный пример. Отметьте только поля, которые хотите проверить на этом компьютере.","A built-in sample is used by default. Select only fields to check on this computer.")}</small>
       <div class="actions">${options.map(([k,n])=>tick("selection",n,k)).join("")}</div></fieldset>
       <small>${tr("Одна проверка на назначение. Создаст снимок и запись в журнале. Рабочий результат останется прежним.",
          "One check per assignment. Saves a snapshot and timeline entry. Leaves the working result intact.")}</small>`:
       `<p>${r.disabled?tr("Проверка отключена.","Check disabled."):T.job?tr("Для новой проверки передайте задачу.","Hand off to run another check."):tr("Сверьте профиль, паузу и блокеры.","Check the profile, pause state and blockers.")}</p>`}`,
     checkable?tr("Предпросмотр теста","Preview test"):"",ident());
}
function genPreview(v){
  const s=v.scope;
  present("generationAllow",tr("Проверка без модели","Check without a model"),
    `<div class="gen-cap"><b>${tr("Синтетический ответ","Synthetic response")} · $0</b>
     <small>${esc(P.name)} · ${esc(s.t)} · r${s.rev} · №${s.run}</small>
     <p>${tr("Исполнитель вернёт только квитанцию. Текст не передаётся за пределы Atlas.","The adapter returns only a test receipt. The input stays in Atlas.")}</p></div>
     <small>${s.route.selection.map(k=>genFields()[k]).join(" · ")||tr("Встроенный пример","Built-in sample")}</small>
     <pre class="gen-text">${esc(v.prompt)}</pre>
     <p>${tr("Подтвердите за 90 секунд. После подтверждения у вас будет 5 секунд на отмену. Снимок внутри Atlas содержит и остальные поля карточки.",
     "Approve within 90 seconds. You have 5 seconds to cancel. The private snapshot also retains the other task fields.")}</p>`,
     tr("Разрешить один раз","Allow once"),{ticket:v.ticket,confirmed:true});
}
const localTitle=()=>tr("Извлечение шага","Step extraction");
const localField=k=>({facts:tr("Факты","Facts"),summary:tr("Сводка","Summary"),next:tr("Следующий шаг","Next step")})[k]||"";
const localStop=(p,t)=>btn("localCancel",tr("Отменить запуск","Cancel run"),"close","",p.p+"/"+t.t+"/"+t.job.id);
function localQueue(items){
  const jobs=items.filter(([,t])=>t.job?.kind==="local"&&locked(t));
  if(!B.owner||!jobs.length)return "";
  return `<section class="trial-box" id="local-queue"><h2>${localTitle()} · ${jobs.length}</h2>
    ${jobs.map(([p,t])=>`<div class="trial-line"><div>${link(taskURL(p,t),t.title,"link")}
      <small>${esc(p.name)} · ${esc(t.job.model)} · №${t.run}</small></div>${localStop(p,t)}</div>`).join("")}</section>`;
}
function localPanel(){
  const s=P.localModel,j=T.job;
  if(!B.owner||B.runtime==="pilot"||!s||T.archived||P.archived||T.model!=="manual"||j&&j.kind!=="local"||!j&&closed(T))return "";
  const free=Math.max(0,s.limit-s.spent-s.held);
  const reason=!s.enabled?tr("Модель отключена или не прошла проверку. Доступен ручной режим.","Model disabled or failed verification. Manual work remains available."):
    paused(P)?tr("Запуски приостановлены.","Runs paused."):
    !allowed(P).includes(T.profile)?tr("Профиль отключён.","Profile disabled."):
    blocked(T)||T.deps.some(id=>!P.tasks.some(t=>t.t===id&&closed(t)))?tr("Устраните блокер и закройте зависимости.","Clear blockers and dependencies."):
    P.tasks.some(t=>t.job?.state==="unknown")?tr("Сначала сверьте расходы.","Reconcile costs first."):
    !s.limit?tr("Для этого проекта установите лимит от 1 до 1000.","Set a project limit from 1 to 1,000."):
    !free?tr("Лимит проекта исчерпан.","Project limit reached."):
    ![T.facts,T.summary,T.next].some(x=>x?.trim())?tr("Добавьте факты, сводку или следующий шаг. Каждое действие пишите с новой строки.","Add facts, a summary or a next step. Use a new line per action."):"";
  const info=(D.events||[]).find(e=>e.meta?.id===j?.id&&["jobResult","settle"].includes(e.kind)&&e.meta?.kind==="local");
  const usage=info?.meta.usage;
  const cap=btn("localSettings",tr("Лимит","Limit"),"edit","plain");
  let content="";
  if(j&&locked(T)){
    content=`<div class="trial-line"><div><b>${jobName(j)}</b><small>${tr("5 секунд на отмену","5 seconds to cancel")} · ${stamp(j.created)}</small></div>
      <div class="actions">${link("queue",tr("Очередь","Queue"),"link")}${localStop(P,T)}</div></div>`;
  }else if(j){
    const outcome=usage?.label==="action"?tr("Предложенный шаг","Suggested action")+" · "+localField(usage.field):
      usage?tr("Уверенного выбора нет","No confident match"):jobName(j);
    content=`<div class="trial-line"><div><b>${outcome}</b><small>${esc(j.model)} · №${T.run}${usage?" · "+tr("Снимок","Snapshot")+" "+info.meta.snapshot:""}</small></div>
      ${info?link(taskURL(P,T)+"/"+info.id,tr("К записи","View event"),"link"):""}</div>
      ${usage?.label==="action"?`<blockquote class="local-quote">${esc(info.body)}</blockquote>`:""}
      ${info?.meta.reason&&info.meta.reason!=="cancelled"?`<p>${tr("Обработка прервана. Проверьте контекст и доступность модели.","Processing stopped. Check the brief and model availability.")}</p>`:""}
      <small>${tr("Для нового запроса передайте задачу. Решения и план не менялись.","Hand off to run again. Decisions and plan remain unchanged.")}</small>`;
  }else{
    content=`<div class="trial-line"><div><b>${tr("Какой шаг ещё предстоит?","Which step is still pending?")}</b>
      <small>${tr("Выбирает одну строку из фактов, сводки и плана. Может ошибиться или не выбрать ни одной.","Selects one line from facts, summary and next step. May miss context or abstain.")}</small></div>
      ${reason?"":btn("localPreview",tr("Предпросмотр","Preview"),"arrow","primary")}</div>${reason?`<p>${reason}</p>`:""}`;
  }
  return `<section class="trial-box local-box"><div class="trial-line"><div class="actions">
    <strong>${localTitle()}</strong><span class="trial-tag">CPU · ${tr("без сети","offline")} · $0</span></div>${cap}</div>
    ${content}<div class="local-meta"><small>${esc(s.model)}</small>
    <small>${tr("Выполнено","Completed")} ${s.spent} · ${tr("В очереди","Held")} ${s.held} · ${tr("Доступно","Available")} ${free}</small></div></section>`;
}
function localSettings(){
  const s=P.localModel;
  return present("localSettings",localTitle()+" · "+tr("Лимит","Limit"),
    `<div class="trial-review"><b>${esc(P.name)}</b><small>${esc(s.model)} · CPU · $0</small>
     <p>${tr("Выполнено запросов","Completed in this project")} · ${s.spent}</p></div>
     <label class="field">${tr("Общий лимит проекта · 0 выключает модель","Project lifetime limit · 0 disables the model")}
     <input name="limit" type="number" required min="0" max="1000" step="1" value="${s.limit}"></label>
     <p>${tr("Каждый завершённый запрос занимает одну единицу, даже если модель воздержалась. Сохранение отменит ожидающие локальные запуски проекта.","Each completed request counts once, including abstentions. Saving cancels queued offline runs in this project.")}</p>
     <small>${tr("Обучение только на встроенных примерах. Вложения и переписка не читаются.","Trained on bundled examples only. No attachments or chat history.")}</small>`,
     tr("Сохранить лимит","Save limit"),{p:P.p,rev:P.rev});
}
function localReview(v){
  const s=v.scope,data=JSON.parse(v.prompt);
  present("localAllow",tr("Проверить следующий шаг","Review next action"),
    `<div class="trial-review local-review"><div class="actions"><b>${esc(s.route.model)}</b><span class="trial-tag">CPU · $0</span></div>
    <small>${esc(P.name)} · ${esc(s.t)} · r${s.rev} · №${s.run} · ${esc(s.profile)}</small>
    <b>${tr("Один запрос из доступных","One request from balance")} · ${v.stats.limit-v.stats.held-v.stats.spent}</b></div>
    <div class="trial-fields">${Object.entries(data).map(([k,val])=>val?`<div><small>${localField(k)}</small><p>${esc(val)}</p></div>`:"").join("")}</div>
    <details><summary>${tr("Точный вход и версия","Exact input and version")}</summary><pre>${esc(v.prompt)}</pre><code>${esc(s.route.fingerprint)}</code></details>
    <p>${tr("Подтвердите за 90 секунд. На отмену будет 5 секунд. Результат останется в карточке. Модель не выполняет предложенное действие.","Approve within 90 seconds. Cancel within 5 seconds. The result stays on the card. The model cannot perform the proposed action.")}</p>
    ${T.result?`<small>${tr("Прежний результат сохранится в снимке.","The previous result stays in the snapshot.")}</small>`:""}`,
    tr("Разрешить один раз","Allow once"),{ticket:v.ticket,confirmed:true});
}
const trialTitle=()=>tr("Тестовые исполнители","Test runners");
const trialName=m=>m==="fixture-a"?tr("Проверка контекста","Context check"):tr("Проверка передачи","Handoff check");
const trialCost=m=>m==="fixture-a"?1:2;
const trialWhy=m=>m==="fixture-a"?tr("Цель, критерии и следующий шаг","Goal, criteria and next step"):tr("Решение, версия и прошлый результат","Decision, version and previous result");
const trialUnit=()=>tr("уч. ед.","test units");
const trialActive=t=>t.job?.kind==="fixture"&&locked(t);
function trialBalance(s){
  return `<div class="trial-budget"><b>${s.spent} / ${s.limit} ${trialUnit()}</b>
    <meter min="0" max="${Math.max(s.limit,1)}" value="${s.spent+s.held}"></meter>
    <small>${tr("В резерве","Held")} ${s.held} · ${tr("Осталось","Available")} ${Math.max(0,s.limit-s.spent-s.held)}</small></div>`;
}
function cancelTrial(p,t){
  return btn("trialCancel",tr("Отменить тест","Cancel test"),"close","",p.p+"/"+t.t+"/"+t.job.id);
}
function trialQueue(items){
  const active=items.filter(([,t])=>trialActive(t));
  if(!B.owner||!active.length)return "";
  return `<section class="trial-box" id="trial-queue"><h2>${trialTitle()} · ${active.length}</h2>
    ${active.map(([p,t])=>`<div class="trial-line"><div>${link(taskURL(p,t),t.title,"link")}
      <small>${esc(p.name)} · ${esc(t.t)} · №${t.run} · ${trialName(t.job.model)} · ${trialCost(t.job.model)} ${trialUnit()}</small></div>
      ${cancelTrial(p,t)}</div>`).join("")}</section>`;
}
function trialPanel(){
  const s=P.trial,j=T.job;
  if(!B.owner||B.runtime==="pilot"||!s||T.archived||P.archived||closed(T)||T.model!=="manual"||j&&j.kind!=="fixture")return "";
  const reason=paused(P)?tr("Запуски приостановлены.","Runs are paused."):
    !allowed(P).includes(T.profile)?tr("Профиль отключён в проекте.","Profile disabled in this project."):
    blocked(T)||T.deps.some(id=>!P.tasks.some(t=>t.t===id&&closed(t)))?tr("Закройте зависимости и устраните блокер.","Resolve the blocker and dependencies."):
    P.tasks.some(t=>t.job?.state==="unknown")?tr("Сначала сверьте расходы.","Reconcile costs first."):
    !s.enabled.length?tr("Выберите исполнителей и лимит для этого проекта.","Choose runners and set a project limit."):"";
  const config=btn("trialSettings",tr("Настроить","Configure"),"edit","plain");
  const intro=`<div class="trial-line"><div class="actions"><strong>${trialTitle()}</strong><span class="trial-tag">${tr("Без модели и сети","No AI or network")} · $0</span></div>${config}</div>`;
  let content;
  if(j){
    content=`<div class="trial-line"><div><b>${jobName(j)} · ${trialName(j.model)}</b><small>${esc(j.id)} · ${esc(T.t)} · №${T.run}</small>
      ${trialActive(T)?`<small>${tr("Выполнение через 20 с после постановки","Runs 20 s after queuing")} · ${stamp(j.created)}</small>`:
      `<small>${tr("Для новой проверки используйте «Передать другому ИИ».","Use Hand off to another AI for a new check.")}</small>`}</div>
      ${trialActive(T)?`<div class="actions">${link("queue",tr("Очередь","Queue"),"link")}${cancelTrial(P,T)}</div>`:""}</div>
      ${j.state==="completed"&&T.result_run===T.run&&T.result_source?.startsWith("TEST · ")?`<div class="trial-out">${esc(T.result)}</div>`:""}`;
  }else if(reason){
    content=`<p>${reason}</p>`;
  }else{
    content=`<div class="trial-list">${s.enabled.map(m=>`<div class="trial-option">
      <div><b>${icon(m==="fixture-a"?"list":"swap",17)} ${trialName(m)}</b>
      <small>${trialWhy(m)} · ${trialCost(m)} ${trialUnit()}</small></div>
      ${s.limit-s.spent-s.held>=trialCost(m)?btn("trialPreview",tr("Предпросмотр","Preview"),"arrow","",m):
       `<small>${tr("Не хватает единиц","Insufficient units")}</small>`}</div>`).join("")}</div>`;
  }
  return `<section class="trial-box">${intro}${content}${s.enabled.length||s.spent||s.held?trialBalance(s):""}</section>`;
}
function trialSettings(){
  const s=P.trial;
  return present("trialSettings",trialTitle(),
    `<strong>${esc(P.name)} · ${esc(P.p)}</strong>
    <p>${tr("Проверки работают внутри Atlas. Данные не покидают экземпляр. Учебные единицы не связаны с денежным бюджетом.","Checks run inside Atlas. No data leaves this instance. Test units are separate from monetary budgets.")}</p>
    <div class="trial-select">${["fixture-a","fixture-b"].map(m=>`<div>${tick("enabled",trialName(m)+" · "+trialCost(m)+" "+trialUnit(),m,s.enabled.includes(m))}<small>${trialWhy(m)}</small></div>`).join("")}</div>
    <label class="field">${tr("Лимит на весь проект, включая уже потраченные единицы","Project limit including previous usage")}
    <input type="number" name="limit" min="${s.spent}" max="10000" step="1" required value="${s.limit}" inputmode="numeric"></label>
    <small>${tr("Снимите обе отметки, чтобы выключить проверки. Нулевой лимит не допускает запуска.","Clear both options to disable checks. A zero limit blocks all runs.")}</small>
    ${s.held?`<div class="notice paused">${tr("Сохранение отменит ожидающие тесты проекта.","Saving cancels pending tests in this project.")}</div>`:""}`,
    tr("Сохранить","Save"),{p:P.p,rev:P.rev});
}
function trialReview(view){
  const s=view.scope,r=s.route;
  const data=JSON.parse(view.prompt.slice(view.prompt.indexOf("\n")+1));
  const names=tr(["Задача","Роль","Цель","Критерии","Сводка","Факты","Ограничения","Решение","Версия","Результат","Вопросы","Следующий шаг"],
                 ["Task","Role","Goal","Criteria","Summary","Facts","Limits","Decision","Version","Result","Questions","Next step"]);
  const fields=["title","role","goal","criteria","summary","facts","limits","decision","version","result","questions","next"];
  present("trialAllow",tr("Предпросмотр","Preview"),
    `<div class="trial-review"><span class="trial-tag">${tr("Только тест","Test only")} · $0</span>
     <h3>${trialName(r.model)}</h3><small>${esc(P.name)} · ${esc(s.t)} · r${s.rev} · №${s.run} · ${esc(s.profile)}</small>
     <strong>${tr("Резерв","Reserve")} · ${r.reserve} ${trialUnit()}</strong>${trialBalance(view.stats)}</div>
     <div class="trial-fields">${fields.map((key,i)=>data[key]?`<div><small>${names[i]}</small><p>${esc(data[key])}</p></div>`:"").join("")}</div>
     <details><summary>${tr("Точный текст задания","Exact input")}</summary><pre>${esc(view.prompt)}</pre></details>
     <p>${tr("На подтверждение есть 90 секунд. После подтверждения у вас будет 20 секунд на отмену. Тест займёт текущее назначение и запишет результат в эту карточку.","Approve within 90 seconds. Cancel within 20 seconds of approval. The test uses this assignment and records its result in this card.")}</p>
     ${data.result?`<small>${tr("Прежний результат останется в журнале.","The previous result stays in the timeline.")}</small>`:""}`,
    tr("Разрешить один раз","Allow once"),{ticket:view.ticket,confirmed:true});
}
function jobName(j){
  if(j.kind==="qwen")return "Qwen · "+qwenState(j);
  if(j.kind==="contract")return j.state==="completed"?tr("Контракт проверен","Contract checked"):j.state==="settled"?tr("Проверка остановлена","Check stopped"):tr("Тест контракта в очереди","Contract check queued");
  if(j.kind==="local")return j.state==="completed"?tr("Локальный ответ","Local result"):j.state==="settled"?tr("Локальный запуск остановлен","Local run stopped"):tr("Локальный запрос в очереди","Local request queued");
  if(j.kind==="fixture")return j.state==="completed"?tr("Тест завершён","Test complete"):j.state==="settled"?tr("Тест отменён","Test cancelled"):tr("Тест в очереди","Test queued");
  return {
    running:j.kind==="test"?tr("Проверка адаптера","Testing adapter"):tr("Модель выполняет задание","Model running"),
    cancelling:tr("Запрошена отмена","Cancellation requested"),
    unknown:tr("Нужна сверка расходов","Cost review required"),
    completed:j.kind==="test"?tr("Проверка завершена","Test complete"):tr("Запуск завершён","Run complete"),
    settled:tr("Расходы сверены","Cost reconciled")
  }[j.state]||j.state;
}
function jobPanel(){
  const j=T.job,c=P.connection;
  if(["fixture","local","contract","qwen"].includes(j?.kind))return "";
  if(!j&&(!T.model||T.model==="manual"||closed(T)||P.archived||T.archived))return "";
  const reason=!c?.enabled||T.model!==c.model?tr("Модель недоступна. Проверьте настройки проекта.","Model unavailable. Check project settings."):
    !allowed(P).includes(T.profile)?tr("Профиль отключён в проекте.","Profile disabled in this project."):
    blocked(T)||T.deps.some(id=>!P.tasks.some(t=>t.t===id&&closed(t)))?tr("Сначала снимите блокер и закройте зависимости.","Resolve blockers and dependencies first."):
    P.tasks.some(t=>t.job?.state==="unknown")?tr("Сначала сверьте расходы проекта.","Reconcile project costs first."):
    paused(P)?tr("Запуски на паузе","Runs paused"):c.reserve>spare(P)?tr("Свободного бюджета не хватает на резерв.","Available budget is below the required reserve."):"";
  const test=(j?.kind||c?.kind)==="test";
  let action="",caption="";
  if(!j){
    caption=reason||[test?tr("Без обращения к ИИ","No AI model"):tr("Резерв","Reserve")+" "+usd(c.reserve),tr("Только по подтверждению","Confirmation required")].join(" · ");
    if(!reason&&B.owner)action=btn("execute",test?tr("Проверить адаптер","Test adapter"):tr("Запустить модель","Run model"),"play");
  }else{
    caption=[["running","cancelling","unknown"].includes(j.state)?tr("Резерв","Reserved")+" "+usd(j.reserve):tr("Стоимость","Cost")+" "+usd(j.cost),j.error].filter(Boolean).join(" · ");
    if(B.owner&&j.state==="running")action=btn("cancelJob",tr("Отменить запуск","Cancel run"),"close");
    if(B.owner&&j.state==="unknown")action=btn("settle",tr("Сверить расход","Reconcile cost"),"check");
    if(!locked(T)&&!closed(T))caption+=" · "+tr("Для нового запуска создайте передачу.","Hand off to start another run.");
  }
  return `<div class="notice execution"><div><b>${esc(j?jobName(j):test?tr("Тест адаптера","Adapter test"):tr("Модель выбрана","Model selected"))} · ${esc(j?.model||T.model)}</b><small>${esc(caption)}</small></div>${action}</div>`;
}
function runModel(r){
  if(r.model)return r.model;
  if(r.n===T.run)return T.model;
  const e=D.events.find(x=>x.kind==="handoff"&&x.meta?.newRun===r.n||x.kind==="create"&&r.n===1);
  return e?.meta?.newModel||e?.meta?.model;
}
// Owner-only three-way review of a manually supplied handoff response.
const mergeName=()=>tr("Сверка ответа","Reply review");
const hasMerge=t=>!!t.merges?.length;
const ownerTurn=t=>active(t)&&(hasMerge(t)||reqCurrent(t)?.status==="pending");
function mergeDifference(value,base){
  if(!base||base===value)return esc(value);
  const a=Array.from(base),b=Array.from(value);
  let prefix=0,end=0;
  while(prefix<Math.min(a.length,b.length)&&a[prefix]===b[prefix])prefix++;
  while(end<Math.min(a.length,b.length)-prefix&&a[a.length-1-end]===b[b.length-1-end])end++;
  if(!(prefix||end)||prefix+end===b.length)return esc(value);
  const part=(i,j)=>esc(b.slice(i,j).join(""));
  return part(0,prefix)+"<mark>"+part(prefix,b.length-end)+"</mark>"+part(b.length-end);
}
const mergeKeys=()=>({
  title:tr("Название","Title"),due:tr("Срок","Due date"),priority:tr("Приоритет","Priority"),
  summary:tr("Сводка","Summary"),goal:tr("Цель","Goal"),criteria:tr("Критерии","Criteria"),
  questions:tr("Открытые вопросы","Questions"),next:tr("Следующий шаг","Next step"),
  result:tr("Результат","Result"),decision:tr("Решение","Decision"),version:tr("Версия","Version")
});
const mergeKind=()=>({
  conflict:tr("Конфликт","Conflict"),owner:tr("Только в карточке","Card only"),
  incoming:tr("От исполнителя","Assignee only"),same:tr("Совпадает","Matches"),
  unknown:tr("Неизвестное поле","Unknown field"),protected:tr("Защищено","Protected")
});
const mergeChoice=()=>({accept:tr("Принять","Accept"),keep:tr("Оставить своё","Keep current"),defer:tr("Отложить","Defer")});
const mergePending=()=>tr("Отложенные ответы","Deferred replies");
const mergeLabel=x=>[x.packetId,profileName(x.profile),x.version,"№"+x.run].filter(Boolean).join(" · ");
const reviewHref=(p,t,x)=>taskURL(p,t)+"/review-"+x.eventId;
function pendingReplies(needle){
  return all().flatMap(([p,t])=>(t.merges||[]).map(x=>({p,t,x})))
    .filter(({p,t,x})=>!p.archived&&active(t)&&(!projectFilter||projectFilter===p.p)&&
      [p.name,p.p,t.title,t.t,mergeLabel(x)].join(" ").toLowerCase().includes(needle))
    .sort((a,b)=>b.x.eventId-a.x.eventId);
}
function pendingQueue(rows){
  if(!rows.length||filter&&filter!=="pending")return "";
  return `<div class="merge-queue"><h3>${mergePending()} · ${rows.length}</h3>
    ${rows.map(({p,t,x})=>`<a href="#${esc(reviewHref(p,t,x))}" class="mq-row">
       <div><small>${esc(p.name)} · ${esc(mergeLabel(x))}</small><b>${esc(t.title)}</b></div>
       <span>${tr("Полей","Fields")} · ${x.count}${x.conflicts?" · "+tr("При сверке было конфликтов","Conflicts at review")+" "+x.conflicts:""} ${icon("arrow",16)}</span></a>`).join("")}</div>`;
}
function mergePanel(editable){
  if(!B.owner)return "";
  const log=D.events.filter(e=>["replyMerge","replyUndo"].includes(e.kind)).reverse();
  if(!log.length)return "";
  const current=[...new Map([...log].reverse().map(e=>[e.meta.packetId,e])).values()].filter(e=>e.meta.pending.length);
  return `<section class="panel merge-card">
    ${current.map(({id,meta:m})=>`<article id="review-${id}"><div><small>${esc(mergeLabel(m))}</small>
      <h3>${tr("Ждут сверки","Pending review")} · ${m.pending.map(k=>esc(mergeKeys()[k])).join(", ")}</h3>
      ${m.comment?`<p>${esc(m.comment)}</p>`:""}</div>
      ${editable?btn("resumeMerge",tr("Продолжить сверку","Resume review"),"layers","primary",m.packetId):""}</article>`).join("")}
    <div class="between"><details class="merge-log"><summary>${tr("История сверок","Review history")} · ${log.length}</summary>
      ${log.map(e=>`<div><small>${esc(stamp(e.at))} · #${e.id}</small>${mergeEntry(e)}</div>`).join("")}</details>
      ${editable&&D.undoMerge?btn("undoMerge",tr("Отменить правки","Undo changes"),"clock","",D.undoMerge):""}</div></section>`;
}
function mergeEntry(e){
  const m=e.meta;
  if(e.kind==="replyUndo")return `<p>${tr("Правки отменены","Changes undone")} · #${m.target} · ${esc(m.packetId)}</p>`;
  return `<b>${esc(mergeLabel(m))}</b> <small>${esc(m.reply.source)} · ${tr("Автор не проверен","Unverified author")}</small>
    <div class="merge-history">${m.rows.map(row=>`<details><summary>${esc(Object.hasOwn(mergeKeys(),row.key)?mergeKeys()[row.key]:row.key)} · ${esc(mergeKind()[row.kind])}${chooseMerge(row)&&Object.hasOwn(m.choices,row.key)?" → "+esc(mergeChoice()[m.choices[row.key]]):""}</summary>
      ${mergeValues(row)}</details>`).join("")}</div>${m.comment?`<p>${esc(m.comment)}</p>`:""}`;
}
function mergeValues(row){
  return `<div class="merge-values">${[["base",tr("В снимке","Snapshot")],["incoming",tr("В ответе","Reply")],["current",tr("Сейчас в карточке","Card at review")]].map(([k,label])=>{
    const value=row[k];
    const empty=value===null?tr("Нет поля","Not supplied"):tr("Пусто","Empty");
    return `<div class="mv-${k}"><small>${label}</small><div>${value==null||value===""?`<em>${empty}</em>`:mergeDifference(value,row.base)}</div></div>`;
  }).join("")}</div>`;
}
const chooseMerge=row=>["conflict","incoming"].includes(row.kind);
function mergeRow(row){
  const k=esc(row.key);
  const label=esc(Object.hasOwn(mergeKeys(),row.key)?mergeKeys()[row.key]:row.key);
  return `<article data-field="${k}" class="merge-row ${esc(row.kind)}">
    <div class="mr-caption"><h3>${label}</h3><span>${esc(mergeKind()[row.kind])}</span></div>
    ${mergeValues(row)}
    ${chooseMerge(row)?`<fieldset aria-label="${label}" class="merge-pick">
      ${Object.entries(mergeChoice()).map(([v,title])=>`<label><input type="radio" name="pick-${k}" value="${v}" required><span>${title}</span></label>`).join("")}
      </fieldset>${row.kind==="conflict"?`<label class="merge-permit" hidden><input type="checkbox" name="override" value="${k}">${tr("Заменить моё значение в поле","Replace my current value for")} «${label}»</label>`:""}`:
        `<small>${["unknown","protected"].includes(row.kind)?tr("Не применяется","Excluded from merge"):tr("Сохранится текущее значение","Current value stays")}</small>`}
    </article>`;
}
function mergeDialog(r,raw){
  if(r.state==="duplicate")return toast(tr("Ответ уже разобран","Reply already reviewed"));
  const rows=r.rows,editable=rows.filter(chooseMerge);
  const count=rows.filter(v=>v.kind==="conflict").length;
  const old=[r.profile,"№"+r.run,r.version,"r"+r.sourceRev].filter(Boolean).join(" · ");
  const live=[r.currentProfile,"№"+r.currentRun,r.currentVersion,"r"+r.currentRev].filter(Boolean).join(" · ");
  present("mergeReply",mergeName(),`<div class="merge-head">
    <div class="between"><b>${esc(r.currentTitle)}</b><small>${esc(r.packetId)} · ${tr("Снимок","Snapshot")} ${r.snapshot}</small></div>
    <div class="merge-track"><span>${esc(old)}</span>${icon("arrow",16)}<span>${esc(live)}</span></div>
    <small>${esc(r.source)} · ${tr("Автор файла не проверен","Unverified file author")}</small>
    ${r.stale?`<p>${tr("Карточка изменилась. Результат останется привязан к исходному назначению и версии. Прежнее согласие не переносится.","The card changed. The result keeps its original assignment and version. Prior approval does not carry over.")}</p>`:""}
    ${r.comment?`<p>${esc(r.comment)}</p>`:""}</div>
    <div class="between merge-count"><b>${tr("Нужно решить","To review")} · ${editable.length}   ${tr("Конфликты","Conflicts")} · ${count}</b>
      ${editable.length>1?btn("deferRest",tr("Отложить остальные","Defer remaining"),"clock","plain"):""}</div>
    ${rows.map(mergeRow).join("")}
    ${field("comment",tr("Комментарий или вопрос исполнителю","Note or clarification for assignee"),"","area",1000)}
    <small>${tr("Комментарий сохраняется локально. Ничего не отправляется. Неизвестные и защищённые поля не изменят карточку.","Notes stay local. Nothing is sent. Unknown and protected fields cannot change the card.")}</small>`,
    tr("Сохранить выбор","Save choices"),{p:r.reply.p,t:r.reply.t,...(r.resumed?{packetId:r.packetId}:{raw}),seal:r.seal,confirmed:true});
}
function mergePayload(record,f){
  const choices=Object.fromEntries([...f].filter(([key])=>key.startsWith("pick-")).map(([key,v])=>[key.slice(5),v]));
  return {...record,choices,override:f.getAll("override"),comment:f.get("comment")};
}

function packetSummary(m){
  const accepted=D.events.find(e=>e.kind==="import"&&e.meta.packetId===m.packetId);
  const pending=P.rev===m.projectRev&&T.rev===m.replyRev&&T.run===m.run;
  const review=[...D.events].reverse().find(e=>["replyMerge","replyUndo"].includes(e.kind)&&e.meta.packetId===m.packetId);
  const state=review?(review.meta.pending.length?tr("Отложено","Deferred"):review.kind==="replyUndo"?tr("Правки отменены","Changes undone"):tr("Ответ разобран","Reviewed")):accepted?tr("Ответ принят","Reply accepted"):pending?tr("Ожидает ответа","Awaiting reply"):tr("Карточка изменилась","Card changed");
  const title=[state,m.packetId,"№"+m.run,profileName(m.profile),tr("Снимок ","Snapshot ")+m.snapshot].join(" · ");
  return `<details class="receipt"><summary>${esc(title)}</summary>
    <small>${stamp(m.created)} · ${tr("Редакция","Revision")} ${m.sourceRev} → ${m.replyRev} · ${esc(m.version||"—")}</small>
    ${m.decisions.map(d=>`<div class="datum"><b>#${d.id} · ${decisionState(d.state)}</b><div class="text">${esc(d.text)}</div><small>${esc(d.evidence)}</small></div>`).join("")}
    ${m.office?officeReference(m.office):""}
    ${m.files.map(f=>`<small>${esc(f.id+" · "+f.name)}<br>SHA-256 ${esc(f.sha256)}</small>`).join("")}
    ${accepted?`<small>${esc(accepted.author)} · ${stamp(accepted.at)}</small>`:""}
    ${B.owner?btn("packetZip",tr("Скачать ещё раз","Download again"),"zip","plain",m.packetId):""}</details>`;
}
function decisionState(state){
  return state==="cancelled"?tr("Отменено","Cancelled"):state==="current"?tr("Актуально","Current"):tr("Действует","In force");
}
function handoffPanel(editable){
  const packets=D.events.filter(e=>e.kind==="packet").reverse();
  const where=B.local?tr("На этом компьютере","Local computer"):B.runtime==="pilot"?tr("Сервер · пилот","Server · pilot"):tr("Сервер · контейнер","Server · container");
  const state=T.job?jobName(T.job):T.model==="manual"?tr("Вручную · без вызова ИИ","Manual · no AI call"):tr("Модель не запущена","Model idle");
  return `<section class="dispatch"><div class="between"><div><small>${esc(where)} · ${esc(state)}${paused(P)?" · "+tr("Запуски на паузе","Runs paused"):""}</small>
    <b>${esc(D.runs.map(r=>profileName(r.profile)).join(" → "))}</b></div>
    <div class="actions">${editable?btn("makePacket",tr("Пакет передачи","Handoff packet"),"zip")+btn("previewReply",tr("Ответ по пакету","Packet reply"),"check"):""}</div></div>
    ${T.next&&!closed(T)?`<div class="next"><b>${tr("Дальше","Next")}</b> ${esc(T.next)}</div>`:""}
    ${packets.length?`<details><summary>${tr("Отчёты о передаче","Handoff reports")} · ${packets.length}</summary>${packets.map(e=>packetSummary(e.meta)).join("")}</details>`:""}
  </section>`;
}
function packetForm(){
  const files=T.files||[];
  const warning=tr("В ZIP войдут текущий контекст, все решения с основаниями и выбранные файлы (до 8). Ссылки остаются ссылками. Проверьте текст и файлы на секреты. Ничего не отправляется автоматически.",
    "The ZIP includes the current brief, all decisions with references and up to 8 selected files. Links remain references. Check text and files for secrets. Nothing is sent automatically.");
  const preview=D.decisions.map(d=>`#${d.id} · ${decisionState(d.state)}\n${d.text}\n${d.evidence}`).join("\n\n");
  return present("makePacket",tr("Собрать пакет передачи","Build handoff packet"),
    `<p>${warning}</p><details><summary>${tr("Проверить текст и решения","Review brief and decisions")}</summary><pre>${esc(assignment()+"\n\n"+preview)}</pre></details>
    ${D.office?tick("includeOffice",tr("Включить технические сведения Office","Include Office metadata"),"1")+officeReference(D.office):""}
    ${files.map(f=>tick("files",f.name+" · "+f.id,f.id)).join("")}
    <small>${tr("Создаст снимок и новую редакцию. Запоздалый ответ можно сравнить с текущей редакцией по полям.",
    "Saves a snapshot and advances the revision. Late replies can be reviewed field by field.")}</small>`,
    tr("Подтвердить и скачать ZIP","Confirm and download ZIP"),{...ident(),projectRev:D.projectRev,requestId:crypto.randomUUID(),confirmed:true,lang:language});
}
async function downloadPacket(p,t,packetId){
  const zip=await api("packetZip",{p,t,packetId});
  saveBlob(zip,t+"-"+packetId+".zip");
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",await zip.arrayBuffer())),v=>v.toString(16).padStart(2,"0")).join("");
  if(T?.t===t&&P?.p===p&&$(".dispatch")){
    $("#sent-packet")?.remove();
    $(".dispatch").insertAdjacentHTML("beforeend",`<div class="move-hash" id="sent-packet"><b>${tr("Передайте частный ZIP исполнителю","Send this private ZIP to the assignee")}</b>
    <small>${tr("В другом Atlas выберите «Открыть задание». Полученный JSON верните сюда через «Ответ по пакету». Сумму передайте отдельно.",
             "In another Atlas choose Open assignment. Bring the JSON back here with Packet reply. Share the checksum separately.")}</small>
    <code>SHA-256 · ${hash}</code></div>`);
  }
}
function previewForm(){
  return present("previewMerge",tr("Ответ по пакету","Packet reply"),
    `<p>${tr("Выберите заполненный reply.json или вставьте его текст. После сверки вы увидите ответ до сохранения.","Choose a completed reply.json or paste its contents. Review the reply before saving.")}</p>
    <label class="field">reply.json · 64 KiB<input type="file" name="file" accept=".json"></label>`+
    field("json",tr("Или текст JSON","Or paste JSON"),"","area",65536),tr("Проверить","Check reply"),ident());
}

// A request records a decision. It never submits a job or grants a capability.
const requestTitle=()=>tr("Запросы решений","Decision requests");
const askTitle=()=>tr("Решение требуется","Request decision");
const requestNames=()=>({
  pending:tr("Ждёт владельца","Needs owner"),clarify:tr("Нужно уточнить","Needs detail"),
  accepted:tr("Принято","Accepted"),stale:tr("Устарело","Outdated"),
  rejected:tr("Отклонено","Rejected"),cancelled:tr("Отозвано","Withdrawn")
});
const requestActions=()=>({
  open:askTitle(),revise:tr("Подать заново","Resubmit"),accept:tr("Принять","Accept"),
  reject:tr("Отклонить","Reject"),clarify:tr("Запросить уточнение","Ask for detail"),cancel:tr("Отозвать","Withdraw")
});
const reqBadge=s=>`<span class="rq-badge ${esc(s)}">${esc(requestNames()[s])}</span>`;
const reqCurrent=t=>t.requests?.[0];
const reqWaiting=t=>["pending","clarify","stale"].includes(reqCurrent(t)?.status);
const canContinue=(p,t)=>active(t)&&!hasMerge(t)&&!locked(t)&&!waiting(p,t)&&!blocked(t)&&
    ["pending","clarify"].includes(reqCurrent(t)?.status)&&!!reqCurrent(t).independent;
const reqSource=r=>r.source==="file"?tr("Файл · автор не проверен","File · unverified author"):tr("Ручная запись","Manual entry");
const reqVersion=c=>[c.version,"r"+c.rev,tr("Проект","Project")+" r"+c.projectRev,profileName(c.profile),c.role,"№"+c.run].filter(Boolean).join(" · ");
const reqData=()=>all().flatMap(([p,t])=>(t.requests||[]).map(r=>({p,t,r})));
const reqCount=()=>reqData().filter(({p,t,r})=>!p.archived&&active(t)&&r.status==="pending").length+all().reduce((n,[p,t])=>n+(!p.archived&&active(t)?t.merges?.length||0:0),0);
const reqNav=()=>tr("Запросы","Requests")+(reqCount()?" · "+reqCount():"");
const reqFields=()=>({
  question:[tr("Какой вопрос нужно решить?","What needs deciding?"),300],
  arguments:[tr("Аргументы","Reasoning"),1200],
  consequences:[tr("Последствия выбора","Trade-offs"),1000],
  action:[tr("Предлагаемое действие","Proposed action"),500],
  scope:[tr("Границы действия","Scope of this action"),500],
  evidence:[tr("Основание или ссылка на доказательство","Evidence or reference"),500],
  independent:[tr("Что можно делать без ответа","Independent step"),400]
});
const reqHint=()=>tr("Только запись в Atlas. Ответ не запускает работу и не даёт внешних прав.","Atlas records the decision only. No work starts and no external rights are granted.");
function requestList(){
  if(!B.owner)return empty(tr("Только владелец","Owner only"));
  const data=reqData(),needle=search.trim().toLowerCase();
  const scope=data.filter(({p,t,r})=>(!projectFilter||projectFilter===p.p)&&
    [p.name,p.p,t.title,t.t,"#"+r.id,r.question,r.context.profile,r.context.role,r.context.version,r.action,r.scope]
      .join(" ").toLowerCase().includes(needle));
  const pending=pendingReplies(needle),queueHtml=pendingQueue(pending);
  const counts=s=>scope.filter(({r})=>!s||r.status===s).length+(!s||s==="pending"?pending.length:0);
  const order=Object.keys(requestNames());
  const visible=scope.filter(({r})=>!filter||r.status===filter).sort((a,b)=>
     (a.r.status==="pending"?0:1)-(b.r.status==="pending"?0:1)||b.r.step-a.r.step);
  return `<div class="title"><div><h1>${requestTitle()}</h1>
    <p>${tr("Откройте вопрос, проверьте границы действия и выберите один вариант.","Open a question, verify the scope and choose one option.")}</p></div>
    <div class="actions">${btn("rqRefresh",tr("Обновить","Refresh"),"clock")}</div></div>
    <section class="panel rq-list"><div class="rq-head">
      <div class="rq-tabs">${["","pending","clarify","stale"].map(s=>`<button class="plain" data-a="rqFilter" data-k="${s}" aria-pressed="${filter===s}">${requestNames()[s]||tr("Все","All")} <b>${counts(s)}</b></button>`).join("")}</div>
      <div class="filters">
      <select id="projectFilter" aria-label="${tr("Проект","Project")}">${options(["",...B.projects.map(x=>x.p)],projectFilter,tr("Все проекты","All projects"),id=>byId(id).name)}</select>
      <select id="filter" aria-label="${tr("Статус","Status")}">${options(["",...order],filter,tr("Все статусы","All statuses"),s=>requestNames()[s])}</select></div></div>
    ${queueHtml}
    ${visible.map(({p,t,r})=>`<a class="rq-item" href="#${esc(taskURL(p,t))}/request-${r.id}" data-state="${esc(r.status)}">
      <div>${letter(p,true)}</div><div><div class="rq-ref">${esc(p.name)} · ${esc(t.title)}</div>
      <h2>${esc(r.question)}</h2><div class="rq-scope">${esc(r.action)} · ${esc(r.scope)}</div>
      <small>#${r.id} · ${esc(profileName(r.context.profile))} · ${esc(r.context.version||t.t)} · r${r.context.rev} · ${reqSource(r)}</small></div>
      <div>${reqBadge(r.status)}<small>${esc(stamp(r.at))}</small></div>${icon("arrow",17)}</a>`).join("")||
      (queueHtml?"":empty(data.length||pending.length?tr("По этим условиям запросов нет","No matching requests"):tr("В открытой задаче нажмите «Решение требуется», чтобы добавить первый вопрос.","Choose Request decision on an open card to add the first question.")))}
    </section><p class="rq-foot">${reqHint()}</p>`;
}
function reqDetails(r){
  const info=Object.entries(reqFields()).filter(([k])=>k!=="question"&&r[k]);
  return `<dl class="rq-detail">${info.map(([k,[label]])=>`<div><dt>${esc(label)}</dt><dd>${esc(r[k])}</dd></div>`).join("")}</dl>
    <ol class="rq-choices">${r.alternatives.map((v,i)=>`<li class="${r.status==="accepted"&&r.choice===i?"picked":""}">${r.status==="accepted"&&r.choice===i?icon("check",16):""}${esc(v)}</li>`).join("")}</ol>`;
}
function reqHistory(r){
  return `<details class="rq-history"><summary>${tr("История запроса","Request history")} · ${r.history.length}</summary>
    ${r.history.map(x=>`<div><small>${esc(stamp(x.at))} · #${x.step} · ${esc(reqVersion(x.context))}</small>
      <b>${esc(requestNames()[x.status])}</b> ${x.choice>=0?esc(x.alternatives[x.choice]):""}
      ${x.comment?`<p>${esc(x.comment)}</p>`:""}
      ${["open","revise"].includes(x.transition)?`<details><summary>${esc(x.question)} · ${reqSource(x)}</summary>${reqDetails(x)}</details>`:""}</div>`).join("")}</details>`;
}
function reqPanel(editable){
  if(!B.owner)return "";
  const [current,...past]=D.requests;
  const canAsk=!current||["rejected","cancelled"].includes(current.status);
  if(!current&&!editable)return "";
  const controls=r=>{
    const acts=r.status==="pending"?["accept","clarify","reject","cancel"]:["clarify","stale"].includes(r.status)?["revise","cancel"]:r.status==="accepted"?["cancel"]:[];
    return acts.map(k=>btn("rqAction",requestActions()[k],k==="accept"?"check":"",k==="accept"||k==="revise"?"primary":k==="cancel"?"plain":"",k)).join("");
  };
  const card=(r,latest)=>`<article id="request-${r.id}" class="rq-card">
      <div class="actions">${reqBadge(r.status)}<small>#${r.id} · ${esc(reqVersion(r.context))} · ${reqSource(r)}</small></div>
      <h2>${esc(r.question)}</h2>
      ${r.status==="stale"?`<div class="attention">${tr("Контекст изменился. Сначала проверьте и подайте запрос заново. Ранее","Context changed. Review and resubmit. Previously")} · ${esc(requestNames()[r.recorded])}<br>${r.context.related!==D.requestContext.related?tr("Изменились связанные задачи","Linked tasks changed"):r.context.projectRev!==D.requestContext.projectRev?tr("Изменился проект","Project changed"):tr("Изменилась карточка","Card changed")} · ${esc(reqVersion(D.requestContext))}</div>`:""}
      ${r.comment?`<p class="rq-comment">${esc(r.comment)}</p>`:""}${reqDetails(r)}
      ${latest&&editable?`<div class="actions">${controls(r)}</div>`:""}${reqHistory(r)}</article>`;
  return `<section class="panel rq-panel"><div class="between"><div>${link("requests",requestTitle(),"link","flag")}
    ${!current?`<small>${tr("Вопрос исполнителя и ответ владельца в этой задаче","The assigned profile’s question and your reply stay here")}</small>`:""}</div>
    ${editable&&canAsk?btn("rqAction",askTitle(),"plus","","open"):""}</div>
    ${current?card(current,true):""}${past.map(r=>`<details><summary>#${r.id} · ${esc(requestNames()[r.status])} · ${esc(r.question)}</summary>${card(r,false)}</details>`).join("")}</section>`;
}
function requestForm(action,imported=null){
  const r=action==="open"?null:D.requests[0];
  const record={p:P.p,t:T.t,action,context:D.requestContext,...(r?{id:r.id,step:r.step}:{})};
  const editing=["open","revise"].includes(action);
  const note=`<small>${esc(T.title)} · ${esc(reqVersion(D.requestContext))}</small>`;
  let body=note;
  if(editing){
    record.source=imported?"file":"manual";
    if(imported){
      record.proposal=imported;
      body+=`<div class="attention">${tr("Проверьте содержимое файла. Автор не подтверждён.","Review the file. The author has not been verified.")}</div>
        <h3>${esc(imported.question)}</h3>${reqDetails(imported)}`;
    }else{
      const entry=k=>field(k,reqFields()[k][0],r?.[k]||"",["arguments","consequences"].includes(k)||r?.[k]?.includes("\n")?"area":"input",reqFields()[k][1],k!=="independent");
      body+=`<small>${tr("Внесите вопрос вручную за назначенного исполнителя или передайте ему пустой бланк. Бланк содержит идентификаторы, роль и версию карточки.","Record a question for the assignee or send a blank form. The form includes IDs, role and card version.")}</small>
      <div class="actions">${btn("rqBlank",tr("Бланк JSON","Blank JSON"),"zip")}${btn("rqFile",tr("Проверить файл","Review JSON"),"book")}
        <input id="rqFile" type="file" accept=".json,application/json" hidden></div>
        ${r?.comment?`<div class="rq-comment">${esc(r.comment)}</div>`:""}
        ${entry("question")}${entry("arguments")}
        ${field("alternatives",tr("Варианты · от 2 до 5, по одному на строку","Options · 2 to 5, one per line"),r?.alternatives.join("\n")||"","area",1504,true)}
        ${entry("consequences")}${entry("action")}${entry("scope")}${entry("evidence")}${entry("independent")}`;
    }
  }else{
    body+=`<h3>${esc(r.question)}</h3>${reqDetails(r)}`;
    if(action==="accept")body+=`<fieldset class="rq-vote"><legend>${tr("Принять только этот вариант","Accept this option only")}</legend>
      ${r.alternatives.map((v,i)=>`<label><input required type="radio" name="choice" value="${i}"><span>${esc(v)}</span></label>`).join("")}</fieldset>`;
  }
  if(action!=="open")body+=field("comment",action==="revise"?tr("Что уточнили","What changed"):tr("Комментарий","Comment"),"","area",1000,["clarify","reject","revise"].includes(action));
  body+=`<small>${reqHint()}</small>`;
  present("ownerRequest",requestActions()[action],body,editing?tr("Записать запрос","Record request"):requestActions()[action],record);
}
function requestBlank(){
  const proposal=Object.fromEntries(Object.keys(reqFields()).map(k=>[k,""]));
  proposal.alternatives=["",""];
  const value={format:"atlas-owner-request/1",context:D.requestContext,proposal};
  saveBlob(new Blob([JSON.stringify(value,null,2)],{type:"application/json"}),"request-"+T.t+".json");
}
async function requestFile(el){
  const file=el.files[0],session=formState;
  if(!file||busy)return;
  busy=true;
  try{
    if(file.size>32768)throw Error(tr("Максимум 32 КиБ","Maximum 32 KiB"));
    const raw=await file.text();
    const preview=await api("previewRequest",{p:P.p,t:T.t,raw});
    if(dialog.open&&session===formState){
      if(JSON.stringify(preview.context)!==JSON.stringify(session.record.context))throw Error(tr("Обновите карточку","Refresh the task"));
      requestForm(session.record.action,preview.proposal);
    }
  }catch(e){fail(e)}finally{el.value="";busy=false}
}
function requestData(record,f){
  const result={...record};
  if(f.has("comment"))result.comment=f.get("comment");
  if(record.action==="accept")result.choice=f.has("choice")?Number(f.get("choice")):-1;
  if(record.source==="manual"){
    result.proposal=Object.fromEntries(Object.keys(reqFields()).map(k=>[k,f.get(k)]));
    result.proposal.alternatives=f.get("alternatives").split("\n").map(v=>v.trim()).filter(Boolean);
  }
  return result;
}

function task(){
  const done=closed(T),archived=T.archived||P.archived,editable=B.owner&&!done&&!archived&&!locked(T);
  const actions=!B.owner||archived?"":locked(T)?"":done?btn("reopen",tr("Вернуть в очередь","Reopen"),"list"):
    btn("edit",tr("Изменить","Edit"),"edit")+btn("handoff",tr("Передать другому ИИ","Hand off to another AI"),"swap","primary");
  const archive=B.owner&&!P.archived&&!locked(T)?btn("archive",T.archived?tr("Восстановить","Restore"):tr("В архив","Archive"),"box","plain"):"";
  const related=[T.parent,...T.deps].filter(Boolean);
  const rows=[[tr("Срок","Due date"),shortDate(T.due)],[tr("Приоритет","Priority"),priorityName(T.priority)],[tr("Цель","Goal"),T.goal],[tr("Критерии результата","Success criteria"),T.criteria],[tr("Сводка","Summary"),T.summary],
    [tr("Факты","Facts"),T.facts],[tr("Ограничения","Constraints"),T.limits],[tr("Последнее решение","Last decision"),T.decision],
    [tr("Последний результат","Latest result"),[T.result,T.result_source].filter(Boolean).join("\n")],
    [tr("Открытые вопросы","Open questions"),T.questions],[tr("Следующий шаг","Next step"),T.next]];
  return `<div class="crumb">${link("home",home())} / ${link(projectURL(P),P.name)} / ${esc(P.p)} · ${esc(T.t)}</div>
    <div class="title"><div><h1>${esc(T.title)}</h1><div class="actions">${dot(T.status)}${person(T.profile)}<span>${esc(T.role)} · №${esc(T.run)} · ${esc(modelName(T.model))}</span></div></div>
    <div class="actions">${btn("schedule",tr("Срок и история","Date & history"),"clock","",P.p+"/"+T.t)}${archive}${actions}</div></div>
    ${archived?`<div class="notice">${P.archived?tr("Проект в архиве","Project archived"):tr("Задача в архиве","Task archived")}</div>`:""}${jobPanel()}${qwenPanel()}${genPanel()}${localPanel()}${trialPanel()}
    ${mergePanel(editable)}
    ${reqPanel(editable)}
    ${handoffPanel(editable)}
    <div class="detail">
      <div class="flow">
        <section class="panel thread"><div class="panelhead"><h2>${tr("Переписка и события","Messages and activity")}</h2><span class="muted">${D.events.length}</span></div>
        <div id="timeline" tabindex="0">${timeline(D.events)}</div>
        ${!B.owner||done||archived?"":`<div class="composer"><form id="note" autocomplete="off"><textarea required name="text" maxlength="4000" rows="2" placeholder="${tr("Записать сообщение в задачу…","Write a task message…")}" aria-label="${tr("Сообщение","Message")}"></textarea>
        <div class="actions">${editable?btn("decision",tr("Решение","Decision"),"check","plain")+btn("import",tr("Импорт ответа","Import response"),"plus","plain"):""}<button class="primary" ${editable?"":"disabled"}>${icon("send")}${tr("Записать","Save")}</button></div></form>
        <small>${editable?tr("Сообщение останется в журнале. Модель не запускается.","Saved to activity only. No model will run."):tr("Черновик можно записать после завершения запуска и сверки расходов.","Save your draft once the run and cost review finish.")}</small></div>`}</section>
        <section class="panel pad"><h2>${tr("Назначения","Assignments")}</h2>${D.runs.map(r=>`<div class="run"><b>№${esc(r.n)} · ${esc(profileName(r.profile))}</b><small>${esc(r.role)} · ${esc(modelName(runModel(r)))} · ${stamp(r.started)}</small><span>${r.ended?tr("Закрыто","Closed"):tr("Текущее","Current")}</span></div>`).join("")}
          ${editable&&T.result?btn("confirm",tr("Подтвердить завершение","Confirm completion"),"check"):""}</section>
      </div>
      <section class="panel pad context"><div class="between"><h2>${tr("Контекст","Context")}</h2><span class="mono">${esc(T.version||tr("Нет версии","No version"))}</span></div>
        <div class="actions">${B.owner&&!archived&&!locked(T)?btn("snapshot",tr("Сохранить контекст","Save context"),"book"):""}${btn("copy",tr("Скопировать задание","Copy brief"),"copy")}${btn("zip",tr("ZIP без файлов","Brief ZIP · no files"),"zip")}</div>
        <small>${tr("Редакция","Revision")} ${T.rev} · ${tr("снимков","snapshots")} ${T.snapshot}</small>
        ${D.office?officeReference(D.office):""}
        ${rows.map(([k,v])=>`<div class="datum"><small>${k}</small><div class="text">${esc(v||"—")}</div></div>`).join("")}
        <div class="datum"><small>${tr("Родитель и зависимости","Parent and dependencies")}</small>${related.map((id,i)=>link("task/"+P.p+"/"+id,(i===0&&T.parent?tr("Родитель ","Parent "):tr("Зависит от ","Depends on "))+id,"link")).join(" ")||"—"}</div>
        <div class="datum"><small>${tr("Материалы по ссылкам","Reference links")}</small>${T.links?.trim()?T.links.split("\n").map(x=>ext(x.trim(),x.trim())).join("<br>"):"—"}</div>
        <div class="datum"><small>${tr("Файлы задачи","Task files")}</small>${(T.files||[]).map(f=>`<div class="file">${btn("download",f.name,"zip","plain",f.id)}<small>${esc(f.id)} · ${f.size} B</small><details><summary>SHA-256</summary><code>${esc(f.sha256)}</code></details></div>`).join("")||"—"}
          ${editable?`<div class="actions">${btn("attach",tr("Прикрепить файл","Attach file"),"attach")}</div>`:""}</div>
      </section>
    </div>`;
}
function mapView(){
  return `<div class="title"><h1>${tr("Карта Atlas","Atlas guide")}</h1>${btn("system",tr("Состояние","Status"),"server")}</div>
  <section class="panel pad"><h2>${tr("Как передать задачу","How to hand off")}</h2>
    <ol class="guide"><li>${tr("Запишите цель, факты, последнее решение и версию в карточке.","Record the goal, facts, latest decision and version in the task.")}</li>
    <li>${tr("Выберите другой профиль, проверьте сводку и подтвердите передачу. Atlas закроет прежнее назначение и сохранит снимок.","Choose another profile, review the summary and confirm. Atlas closes the previous assignment and saves a snapshot.")}</li>
    <li>${tr("В «Пакете передачи» отметьте разрешённые файлы и проверьте решения. Верните заполненный reply.json через «Ответ по пакету».","In Handoff packet, select approved files and check decisions. Use Packet reply to review the completed reply.json.")}</li>
    <li>${tr("Для переноса без вложений скопируйте задание или скачайте краткий ZIP. Сохраните ответ с источником и версией.","For a brief without files, copy the assignment or download the brief ZIP. Import the reply with its source and version.")}</li></ol>
    <p>${tr("Во вкладке Office можно проверить файл с техническими статусами и создать задачи вручную. Вкладка «Команда» показывает доступность подключений и расчёт резерва.","The Office tab previews technical status files and creates tasks with your approval. See Team to plan model access and estimate costs.")}</p>
    <p>${tr("История остаётся в Atlas. Сессии провайдеров не переносятся. Ссылка Office открывает отдельную вкладку без синхронизации.","History stays in Atlas. Provider sessions are not transferred. Office links open in a new tab without syncing.")}</p></section>
  <section class="panel pad"><h2>${tr("Картотека","Workspace")}</h2>
    ${projects().map(p=>`<h3>${link(projectURL(p),p.name,"link")} · ${esc(p.p)}</h3>${p.tasks.filter(t=>!t.archived).map(t=>row(p,t,!!t.parent,true)).join("")||empty(tr("Пока без задач","No tasks yet"))}`).join("")||empty(tr("Пока нет активных проектов","No active projects yet"))}
  </section>`;
}
function draw(){
  const page=location.hash.slice(1).split("/")[0]||"home";
  if(!$("#view"))return;
  $("#view").innerHTML=T?task():P?project(location.hash.split("/")[2]||"tasks"):page==="map"?mapView():overview(page);
  if(T){
    const target=location.hash.split("/")[3];
    const item=/^\d+$/.test(target)?document.getElementById("event-"+target):null;
    const selected=/^(request|review)-\d+$/.test(target)?document.getElementById(target):null;
    if(selected){
      const previous=selected.closest("details");if(previous)previous.open=true;
      selected.classList.add("rq-selected");selected.scrollIntoView({block:"start"});
    }
    const list=$("#timeline");
    if(item&&list.contains(item)){
      item.classList.add("picked-event");list.scrollTop+=item.getBoundingClientRect().top-list.getBoundingClientRect().top;
    }else list.scrollTop=list.scrollHeight;
  }
}
// Keep the draft in the current tab only. Restore it only for the same task.
function paint(){
  const old=$("#note textarea"),timeline=$("#timeline"),cursor=old&&[old.selectionStart,old.selectionEnd];
  const focus=old&&document.activeElement===old;
  const scroll=timeline&&timeline.scrollTop+timeline.clientHeight<timeline.scrollHeight-20?timeline.scrollTop:null;
  document.title=(T?.title||P?.name||(location.hash==="#requests"?requestTitle():location.hash.startsWith("#changes")?inboxTitle():location.hash==="#plan"?tr("Карта задач","Task map"):home()))+" · Qury Atlas";
  root.innerHTML=shell(location.hash.slice(1).split("/")[0]||"home");draw();
  const note=$("#note textarea");
  if(note&&old&&old.dataset.task===taskURL(P,T)){
    note.value=old.value;
    if(focus){note.focus({preventScroll:true});note.setSelectionRange(...cursor)}
    if(scroll!==null)$("#timeline").scrollTop=scroll;
  }
  if(note)note.dataset.task=taskURL(P,T);
}
function schedule(){
  clearTimeout(pollTimer);
  if(location.hash.startsWith("#changes"))return;
  if(!B||!all().some(([,t])=>["running","cancelling"].includes(t.job?.state))&&!["running","cancelling"].includes(T?.job?.state))return;
  pollTimer=setTimeout(async()=>{
    if(dialog.open||busy||document.hidden||$("#search")===document.activeElement)return schedule();
    try{await render(true)}catch(e){fail(e);schedule()}
  },2500);
}
async function render(poll=false){
  clearTimeout(pollTimer);
  const seq=++sequence;
  const [page,p,t]=location.hash.slice(1).split("/");
  const b=await api("board");
  if(!B&&b.language==="en"){try{if(!localStorage.getItem("atlas.language"))language="en"}catch{language="en"}}
  document.documentElement.lang=language;
  const selected=["project","task"].includes(page)?b.projects.find(x=>x.p===p):null;
  if(!selected&&["project","task"].includes(page))throw Error(tr("Проект недоступен","Project unavailable"));
  const detail=selected?await api(page,{p,t}):page==="changes"?await api("changes",{p:p||""}):null;
  if(seq!==sequence)return;
  if(poll&&(dialog.open||busy||$("#search")===document.activeElement||JSON.stringify([b,detail])===JSON.stringify([B,D])))return schedule();
  B=b;P=selected;D=detail;T=detail?.task;
  paint();schedule();
}

const field=(name,title,v="",type="input",max=2000,required=false)=>`<label class="field"><span>${esc(title)}${required?" *":""}</span>${type==="area"?`<textarea name="${name}" rows="3" maxlength="${max}" ${required?"required":""}>${esc(v)}</textarea>`:`<input name="${name}" value="${esc(v)}" maxlength="${max}" ${required?"required":""}>`}</label>`;
const choice=(name,label,items,v,fn=x=>x)=>`<label class="field"><span>${esc(label)}</span><select name="${name}">${options(items,v,"",fn)}</select></label>`;
const tick=(name,label,value,checked=false)=>`<label class="tick"><input type="checkbox" name="${name}" value="${esc(value)}" ${checked?"checked":""}>${esc(label)}</label>`;
const moneyField=(name,label,value="")=>`<label class="field">${esc(label)}<input name="${name}" inputmode="decimal" required placeholder="0.00" value="${value===""?"":Number(value)/1e6}" maxlength="16"></label>`;
const two=(a,b)=>`<div class="pair">${a}${b}</div>`;
const ident=()=>({p:P.p,t:T.t,run:T.run,rev:T.rev});
const assignment=(d=D)=>language==="en"&&d.assignmentEn?d.assignmentEn:d.assignment;
function present(op,title,body,submit=tr("Сохранить","Save"),record={}){
  formState={op,record};
  dialog.innerHTML=`<div class="panelhead"><h2 id="modal-title">${esc(title)}</h2><button class="plain" data-a="close" aria-label="${tr("Закрыть","Close")}">${icon("close")}</button></div>
  <form id="editor"><div class="formbody">${body}</div><div class="error" role="alert"></div>
  ${submit?`<div class="formfoot">${btn("close",tr("Отмена","Cancel"))}<button class="primary" type="submit">${esc(submit)}</button></div>`:""}</form>`;
  if(!dialog.open)dialog.showModal();
  $("#editor").setAttribute("autocomplete","off");
  dialog.scrollTop=0;
}
// Only an explicit owner action can move a complete project. Never fetch external paths.
const transferTitle=()=>tr("Перенести проект","Transfer project");
const importProjectTitle=()=>tr("Импорт проекта","Import project");
const importButton=()=>btn("inspectTransfer",importProjectTitle(),"box");
function transferPicker(){
  present("inspectTransfer",importProjectTitle(),`<div class="move-intro">
    <h3>${tr("Проверка без записи","Preview without saving")}</h3>
    <p>${tr("Выберите частный ZIP из «Перенести проект». Обычный ZIP отчёта и резерв базы имеют другой формат.","Choose the private ZIP from Transfer project. Report ZIPs and database backups use other formats.")}</p></div>
    <label class="field"><span>ZIP · ${tr("до 37 МиБ","up to 37 MiB")}</span><input type="file" name="file" required accept=".zip,application/zip"></label>
    ${field("checksum",tr("SHA-256 от отправителя · необязательно","Sender’s SHA-256 · optional"),"","input",64)}
    <small>${tr("Перенос до 500 задач с архивом. Автоматической синхронизации нет.","Move up to 500 tasks including archived ones. There is no automatic sync.")}</small>
    <small>${tr("Контрольные суммы обнаруживают повреждение. Проверяйте источник файла отдельно.","Checksums detect corruption. Verify the sender separately.")}</small>`,
    tr("Проверить пакет","Check archive"));
}
async function uploadProject(op,data){
  const headers={"Content-Type":"application/zip","X-Atlas-Operation":op};
  if(op==="applyTransfer"){
    headers["X-Atlas-Confirm"]="yes";headers["X-Atlas-Seal"]=data.seal;
  }
  const response=await fetch("/api",{method:"POST",headers,body:data.file});
  if(response.status===401)loginScreen();
  const res=await response.json();
  if(!response.ok)throw Error(res.error||tr("Не удалось проверить архив","Review failed"));
  if(data.checksum&&data.checksum!==res.sha256)throw Error(tr("SHA-256 не совпадает с указанным. Проверьте источник.","Supplied SHA-256 does not match. Verify the source."));
  return res;
}
function transferReview(r,file){
  const exp=r.state==="export",fresh=r.state==="new",available=exp||fresh;
  const states={
    export:tr("Частный пакет","Private archive"),new:tr("Новый проект","New project"),
    conflict:tr("Конфликт · импорт заблокирован","Conflict · import blocked"),same:tr("Уже есть в Atlas","Already in Atlas")
  };
  const issues={
    project:tr("Проект с этим ID изменён. Импорт не синхронизирует версии. Сверьте работу в основном Atlas.","This project ID has different content. Import does not sync versions. Review changes in the primary Atlas."),
    tasks:tr("ID задачи уже занят.","A task ID is already in use."),
    attachments:tr("ID материала уже занят.","An attachment ID is already in use."),
    jobs:tr("ID запуска уже занят.","A job ID is already in use."),
    office:tr("Этот источник Office связан с другим проектом.","This Office source belongs to another project."),
    connection:tr("Для переноса нужен экземпляр без конфигурации провайдеров.","Import requires an instance without provider configuration.")
  };
  const stats=[[r.tasks,tr("Задачи","Tasks")],[r.events,tr("События","Events")],[r.decisions,tr("Решения","Decisions")],
    [r.dated,tr("Со сроком","Dated tasks")],[r.files,tr("Вложения","Attachments")],[r.sources,tr("Снимки Office","Office snapshots")]];
  const explain=exp?tr("Включены история, тексты, решения и сами вложения. Проверьте их перед передачей. Пакет не зашифрован.","Includes history, free text, decisions and attachment bytes. Check them before sharing. This ZIP is not encrypted."):
    fresh?tr("Идентификаторы свободны. Перед добавлением Atlas создаст резерв всей целевой базы. Проект начнёт работу на паузе, без прав других пользователей.","IDs are available. Atlas will back up the whole destination before adding this project. It starts paused with owner-only access."):
    r.state==="same"?tr("Содержимое совпадает. Новая копия не нужна.","Content matches. No new copy is needed."):(issues[r.reason]||"")+" "+tr("Ничего не изменено.","Nothing changed.");
  const next=available?exp?tr("Скачать частный ZIP","Download private ZIP"):tr("Создать резерв и перенести","Back up and import"):"";
  present(available?exp?"transferZip":"applyTransfer":"",exp?transferTitle():importProjectTitle(),`<div class="move-review" data-state="${esc(r.state)}">
    <div class="move-head"><div>${icon("box",22)}</div><div><h3>${esc(r.name)}</h3><small>${esc(r.p)} · r${r.rev}</small></div>
    <span>${esc(states[r.state])}</span></div>
    <div class="move-stats">${stats.map(([n,k])=>`<div><b>${n}</b><small>${k}</small></div>`).join("")}</div>
    <p class="move-impact">${esc(explain)}</p>
    ${r.files?`<details><summary>${tr("Список вложений","Attachment list")} · ${r.files}</summary><ul>${r.names.map(x=>`<li>${esc(x)}</li>`).join("")}</ul></details>`:""}
    <small>${tr("Ссылок в карточках","Card links")} · ${r.links}. ${tr("Внешние пути и ссылки остаются текстом. Файлы по ним не копируются.","External paths and links stay as references. Their files are not copied.")}</small>
    <small>${tr("Без сеансов, ключей, настроек провайдеров и адреса Office.","Excludes sessions, keys, provider settings and the Office URL.")}</small>
    <div class="move-hash"><small>SHA-256 · ${Math.ceil(r.size/1024)} KiB · ${esc(r.format)}</small><code>${esc(r.sha256)}</code></div>
    ${available?`<label class="tick"><input type="checkbox" name="consent" required>${exp?
      tr("Проверил тексты и файлы. В пакете нет личных данных или секретов.","I checked the text and files for personal data and secrets."):
      tr("Я проверил источник и состав. Разрешаю добавить этот проект.","I verified the source and contents and authorize this import.")}</label>`:
      `<div class="actions">${byId(r.p)?link(projectURL(byId(r.p)),tr("Открыть существующий проект","Open existing project"),"link","arrow"):""}${btn("close",tr("Закрыть","Close"))}</div>`}
    </div>`,next,{p:r.p,seal:r.seal,file});
}
function transferReceipt(r){
  const b=r.backup;
  present("",tr("Проект добавлен","Project imported"),`<div class="move-intro"><h3>${esc(r.name)}</h3>
    <p>${tr("Импорт завершён. Запуски на паузе. Сохранены ID проекта, карточек и вложений.","Import complete. Runs are paused. Project, task and attachment IDs retained.")}</p></div>
    <small>${tr("Перенумеровано событий","Events remapped")} · ${r.remapped}</small>
    <div class="move-hash"><small>${tr("Резерв до переноса","Pre-import backup")} · ${esc(b.name)}</small><code>${esc(b.sha256)}</code></div>
    <p>${tr("Для отката восстановите эту копию в отдельное пустое хранилище.","For rollback, restore this backup into a separate empty data folder.")}</p>
    <div class="actions">${link("project/"+r.p+"/tasks",tr("Открыть проект","Open project"),"link","arrow")}${btn("close",tr("Закрыть","Close"))}</div>`,"");
}

function pickPacket(){
  return present("readPacket",openLabel(),`<div class="move-intro"><b>${tr("Задание из другого Atlas","Assignment from another Atlas")}</b>
    <p>${tr("Выберите ZIP из кнопки «Пакет передачи». Этот экземпляр проверит его в памяти, без записи в картотеку. Используйте доверенный Atlas.",
      "Choose the ZIP made with Handoff packet. This Atlas instance checks it in memory without adding records. Use a trusted instance.")}</p></div>
    <label class="field">${tr("Задание · ZIP до 10 МиБ","Assignment · ZIP up to 10 MiB")}<input type="file" name="file" accept=".zip,application/zip" required></label>
    ${field("checksum",tr("SHA-256 от отправителя · необязательно","Sender’s SHA-256 · optional"),"","input",64)}
    <small>${tr("Сверьте источник файла отдельно. Для полного проекта выберите «Импорт проекта».",
    "Check the sender separately. For a whole project choose Import project.")}</small>`,tr("Проверить и открыть","Check and open"));
}
function packetReplyForm(r){
  const c=r.context;
  const decision=d=>`<div class="received-decision ${d.state==="cancelled"?"retired":""}"><b>${decisionState(d.state)} · #${d.id} ${esc(d.version)}</b>
    <p>${esc(d.text)}</p><small>${esc(d.evidence)}${d.evidence?.startsWith("F-")&&!r.files.some(x=>x.id===d.evidence)?tr(" · файл не включён"," · file omitted"):""}</small></div>`;
  const fields=[["goal","Цель","Goal"],["next","Следующий шаг","Next step"],["due","Срок","Due date"],["criteria","Критерии","Criteria"],["summary","Сводка","Summary"],["facts","Факты","Facts"],["limits","Ограничения","Constraints"],["questions","Вопросы","Questions"],["result","Результат","Result"],["result_source","Источник","Source"],["links","Ссылки","References"],["parent","Родитель","Parent"],["deps","Зависимости","Dependencies"]];
  const cancelled=r.decisions.filter(x=>x.state==="cancelled"),active=r.decisions.filter(x=>x.state!=="cancelled").reverse();
  present("composeReply",tr("Ответ на задание","Reply to assignment"),`<div class="received">
    <section class="received-head"><small>${esc(c.project)} · ${esc(c.t)}</small><h2>${esc(c.title)}</h2>
    <small>${esc([profileName(c.profile),c.role,c.version,"r"+c.rev].filter(Boolean).join(" · "))}</small>
    ${fields.slice(0,3).filter(([k])=>c[k]).map(([k,ru,en])=>`<p><b>${tr(ru,en)} </b>${esc(c[k])}</p>`).join("")}</section>
    ${active.map(decision).join("")}
    ${cancelled.length?`<details><summary>${tr("Отменённые решения","Cancelled decisions")} · ${cancelled.length}</summary>${cancelled.map(decision).join("")}</details>`:""}
    <details><summary>${tr("Контекст и проверка ZIP","Context and ZIP verification")}</summary>
      ${fields.slice(3).filter(([k])=>c[k]?.length).map(([k,ru,en])=>`<p><b>${tr(ru,en)} </b>${esc(c[k])}</p>`).join("")}
      ${r.office?`<pre>${esc(JSON.stringify(r.office,null,2))}</pre>`:""}
      <small>${esc(c.p)} · ${esc(r.reply.packetId)} · ${stamp(r.created)}</small><small>SHA-256</small><code>${esc(r.sha256)}</code>
    </details>
    ${r.files.length?`<div><small>${tr("Вложения · проверяйте перед открытием","Attachments · inspect before opening")}</small>
      ${r.files.map((f,i)=>`<div class="file-receive">${btn("evidenceDownload",f.name,"zip","plain",i)}<small>${esc(f.id)} · ${Math.ceil(f.size/1024)} KiB</small></div>`).join("")}</div>`:""}
    <div class="reply-input">${field("source",tr("Источник ответа","Reply source"),"","input",120,true)}
    ${field("text",tr("Результат или замечание","Result or feedback"),"","area",6000,true)}
    <details><summary>${tr("Предложить следующий шаг и срок","Suggest next step and due date")}</summary>
      ${field("next",tr("Новый шаг","Proposed step"))}
      <label class="field">${tr("Новый срок","Proposed date")}<input type="date" name="due"></label>
      <small>${tr("Пустые поля не меняют карточку.","Blank fields suggest no changes.")}</small></details></div>
    <small>${tr("Верните JSON владельцу через закрытый канал. Текст не сохраняется в этом Atlas и исчезнет при закрытии окна.",
      "Return the JSON privately. This Atlas does not save the draft. Closing this dialog discards it.")}</small></div>`,
    tr("Скачать ответ","Download reply"),{reply:r.reply,files:r.files});
}
function composeReply(record,f){
  const source=f.get("source").trim(),text=f.get("text").trim(),next=f.get("next").trim(),due=f.get("due");
  if(!source||!text)throw Error(tr("Заполните источник и результат.","Enter a source and result."));
  if(due&&!/^\d{4}-\d{2}-\d{2}$/.test(due))throw Error(tr("Проверьте срок","Check the date"));
  const changes={...(next?{next}:{}),...(due?{due}:{})};
  const blob=new Blob([JSON.stringify({...record.reply,source,text,changes},null,2)],{type:"application/json"});
  if(blob.size>65536)throw Error(tr("Сократите ответ до 64 КиБ","Shorten reply to 64 KiB"));
  saveBlob(blob,record.reply.t+"-"+record.reply.packetId+"-reply.json");
  toast(tr("Верните JSON в исходную карточку через «Ответ по пакету».","Return the JSON to the original task using Packet reply."));
}
dialog.addEventListener("close",()=>{
  if(!dialog.open&&["readPacket","composeReply","trialAllow","localAllow","generationAllow","generationPreview","qwenPreview","qwenReview","execute"].includes(formState?.op)){formState=null;dialog.replaceChildren()}
});

function projectForm(p){
  const c=p?.connection;
  const controls=`<fieldset><legend>${tr("Разрешённые профили","Allowed profiles")}</legend><div class="checks">${B.profiles.map(x=>tick("allowed",profileName(x),x,!p||allowed(p).includes(x))).join("")}</div></fieldset>
    <small>${tr("Профиль обозначает исполнителя в карточке. Доступ к модели настраивается отдельно на сервере.","A profile identifies the assignee. Model access is configured separately on the server.")}</small>
    ${moneyField("budget",tr("Бюджет проекта, USD","Project budget, USD"),p?.budget||0)}
    ${p?`<small>${tr("Израсходовано","Spent")} ${usd(p.spent)} · ${tr("В резерве","Reserved")} ${usd(p.held)} · ${tr("Доступно","Available")} ${usd(spare(p))}</small>`:""}
    <small>${tr("Нулевой бюджет не допускает платных запусков. Точность до 0,000001 USD.","A zero budget blocks paid runs. Precision up to 0.000001 USD.")}</small>`;
  const status=p?`<div class="connection"><strong>${esc(mode(p))}</strong><small>${esc(c?.enabled?c.kind+" · "+c.model+" · "+tr("резерв","reserve")+" "+usd(c.reserve):c?.reason&&c.reason!=="Провайдер не настроен"?c.reason:tr("Доступна работа вручную","Manual mode available"))}</small>
    ${c?.enabled?btn("probe",tr("Проверить подключение","Check connection"),"server","",p.p)+`<small id="probe-result" role="status"></small>`:""}</div>`:"";
  present(p?"updateProject":"newProject",p?tr("Настройки проекта","Project settings"):tr("Новый проект","New project"),
    field("name",tr("Название","Name"),p?.name,"input",65,true)+field("summary",tr("Краткое описание","Short description"),p?.summary,"area",380)+
    two(choice("color",tr("Цвет","Color"),["blue","teal","amber","iris"],p?.color||"blue",x=>({blue:tr("Синий","Blue"),teal:tr("Зелёный","Green"),amber:tr("Песочный","Sand"),iris:tr("Сиреневый","Lilac")})[x]),
      tick("favorite",tr("В избранное","Add to favorites"),"1",p?.favorite))+
    field("office",tr("Ссылка на Office · необязательно","Office link · optional"),p?.office,"input",500)+
    `<small>${tr("Ссылка открывается вручную. Не вставляйте ключи доступа.","Open the link manually. Never include credentials.")}</small>`+
    `<details class="settings" ${p?"open":""}><summary>${tr("Профили, модель и бюджет","Profiles, model and budget")}</summary><div>${status}${controls}</div></details>`+
    (p?`<div class="between">${btn("pauseProject",p.paused?tr("Снять паузу","Resume runs"):tr("Пауза проекта","Pause project"),p.paused?"play":"pause","",p.p)}${btn("archiveProject",tr("В архив","Archive"),"box","plain",p.p)}</div><small>${tr("Пауза и архив меняют проект отдельно. Сначала сохраните правки.","Pause and archive are separate actions. Save changes first.")}</small>`:""),
    tr("Сохранить","Save"),p?{p:p.p,rev:p.rev}:{});
}
function relations(p,t){
  const list=p.tasks.filter(x=>x.t!==t?.t&&(!x.archived||x.t===t?.parent||t?.deps.includes(x.t)));
  return `<label class="field">${tr("Родительская задача","Parent task")}<select name="parent"><option value="">${tr("Нет","None")}</option>${list.map(x=>`<option value="${esc(x.t)}" ${t?.parent===x.t?"selected":""}>${esc(x.title)}</option>`).join("")}</select></label>
    ${list.length?`<fieldset><legend>${tr("Зависит от","Depends on")}</legend>${list.map(x=>tick("deps",x.title,x.t,t?.deps.includes(x.t))).join("")}</fieldset>`:""}`;
}
function profiles(p,t){
  const list=allowed(p),c=p.connection;
  if(!list.length)return `<div class="notice">${tr("В настройках проекта выберите хотя бы один профиль.","Enable at least one profile in project settings.")}</div>`;
  const modelChoices=c?.enabled&&B.owner?["manual",c.model]:["manual"];
  const selected=t?list.find(x=>x!==t.profile):list[0];
  return two(choice("profile",t?tr("Новый профиль","Next profile"):tr("Профиль","Profile"),list,selected,profileName),
    choice("model",tr("Режим / модель","Mode / model"),modelChoices,"manual",m=>m==="manual"?manual():c.kind==="test"?tr("Тест · ","Test · ")+m:m));
}
function taskForm(t){
  const list=projects(),p=P||list[0];
  if(!p){if(B.owner)projectForm();return}
  const a=t||{};
  present(t?"edit":"newTask",t?tr("Изменить задачу","Edit task"):tr("Новая задача","New task"),
    (P?`<strong>${esc(P.name)}</strong>`:choice("p",tr("Проект","Project"),list.map(x=>x.p),p.p,x=>byId(x).name))+
    field("title",tr("Задача","Task"),a.title,"input",140,true)+
    (t?`<p>${esc(profileName(t.profile)+" · "+t.role)}. ${tr("Роль и профиль меняются при передаче.","Change the profile or role during handoff.")}</p>`:
      `<div id="profiles">${profiles(p)}</div>`+field("role",tr("Роль","Role"),tr("Аналитик","Analyst"),"input",65,true))+
    two(choice("status",tr("Статус","Status"),B.states.slice(0,4),a.status,stateName),field("version",tr("Версия кода или хэш","Version or hash"),a.version,"input",100))+
    planFields(a)+
    field("goal",tr("Цель","Goal"),a.goal,"area")+field("criteria",tr("Критерии результата","Success criteria"),a.criteria,"area")+
    field("summary",tr("Сводка","Summary"),a.summary,"area")+field("facts",tr("Подтверждённые факты","Verified facts"),a.facts,"area")+
    field("limits",tr("Ограничения","Constraints"),a.limits,"area")+field("questions",tr("Открытые вопросы или блокер","Open questions or blocker"),a.questions,"area")+
    field("next",tr("Следующий шаг","Next step"),a.next,"area")+field("links",tr("Материалы · по одной ссылке HTTP(S) на строку","Reference links · one HTTP(S) URL per line"),a.links,"area",2500)+
    `<div id="relations">${relations(p,t)}</div>`,tr("Сохранить","Save"),t?{...ident(),role:t.role}:P?{p:P.p}:{});
}
function handoff(){
  return present("handoff",tr("Передать другому ИИ","Hand off to another AI"),
    `<div class="notice"><div><strong>№${T.run} · ${esc(T.profile)} · ${esc(T.role)}</strong>
    <p>${tr("Atlas закроет текущее назначение, сохранит снимок и откроет новое назначение в той же задаче. Передача не отправляет данные модели.","Atlas will close the current assignment, save a snapshot and create a new assignment in this task. This sends no data to a model.")}</p></div></div>`+
    profiles(P,T)+field("role",tr("Роль","Role"),T.role,"input",65,true)+
    field("summary",tr("Сводка","Summary"),T.summary,"area")+field("next",tr("Следующий шаг и сообщение","Next step and message"),T.next,"area")+
    `<details><summary>${tr("Контекст до изменений","Context before edits")}</summary><pre>${esc(assignment())}</pre></details>`,tr("Подтвердить передачу","Confirm handoff"),{...ident(),confirmed:true});
}
async function executionForm(a){
  const c=P.connection,j=T.job,record={...ident(),confirmed:true};
  if(a==="cancelJob")return present(a,tr("Отменить запуск?","Cancel run?"),
    `<p>${tr("Отмена не гарантирует, что провайдер не спишет деньги. При неопределённом итоге резерв останется до сверки.","The provider may still charge for work. The reserve remains until any uncertain outcome is reconciled.")}</p>`,
    tr("Подтвердить отмену","Confirm cancellation"),record);
  if(a==="settle")return present(a,tr("Сверка расходов","Reconcile cost"),
    `<strong>${esc(j.model)} · ${esc(j.id)}</strong><p>${tr("Проверьте списание у провайдера. Подтверждение зафиксирует сумму и освободит резерв.","Verify the provider charge. Confirmation records this cost and releases the reserve.")}</p>
    <p>${tr("Резерв","Reserve")} ${usd(j.reserve)}</p>`+moneyField("cost",tr("Фактическая стоимость, USD","Actual cost, USD")),
    tr("Подтвердить расход","Confirm cost"),record);
  const approved=await api("providerPreview",record);
  if(T?.t!==record.t||T.p!==record.p||T.rev!==record.rev||c.model!==approved.scope.route.model||c.kind!==approved.scope.route.kind||c.reserve!==approved.scope.route.reserve)
    throw Error(tr("Обновите карточку","Refresh the card"));
  const test=c.kind==="test";
  return present(a,test?tr("Тест адаптера","Adapter test"):tr("Запустить модель?","Run the model?"),
    `<strong>${esc(P.name)} · ${esc(T.t)} · ${esc(c.kind)} / ${esc(c.model)}</strong>
    <p>${test?tr("Это локальная проверка адаптера. ИИ не вызывается.","This local adapter check does not call an AI model."):tr("Задание будет передано внешнему провайдеру. Возможны расходы. Проверьте данные перед отправкой.","The brief will be sent to the external provider and may incur charges. Review it before sending.")}</p>
    <div class="notice"><div><strong>${tr("Резерв","Reserve")} ${usd(c.reserve)}</strong><small>${tr("Доступно до запуска","Available before run")} ${usd(spare(P))}</small></div></div>
    <small>${tr("История, ссылки из поля материалов и вложения исключены. Проверьте содержимое полей.","History, reference links and attachments are excluded. Review these fields.")}</small>
    <details open><summary>${tr("Данные задания","Task data")}</summary><pre>${esc(approved.prompt)}</pre></details>`,
    test?tr("Запустить проверку","Run check"):tr("Подтвердить и отправить","Confirm and send"),{...record,reserve:c.reserve,ticket:approved.ticket});
}

function saveBlob(blob,name){
  const el=document.createElement("a");
  const url=URL.createObjectURL(blob);
  el.href=url;el.download=name;el.click();setTimeout(()=>URL.revokeObjectURL(url),30000);
}
function archiveForm(p){
  const isProject=!!p,item=p||T;
  const title=isProject?(item.archived?tr("Восстановить проект?","Restore project?"):tr("Перенести проект в архив?","Archive project?")):
    (item.archived?tr("Восстановить задачу?","Restore task?"):tr("Перенести задачу в архив?","Archive task?"));
  present(isProject?"projectFlags":"archive",title,
    `<strong>${esc(p?.name||T?.title)}</strong><p>${tr("Содержимое и история сохранятся.","Contents and history will be preserved.")}</p>`,
    item.archived?tr("Восстановить","Restore"):tr("В архив","Archive"),{...(p?{p:p.p,rev:p.rev}:ident()),archived:!item.archived});
}
function pauseForm(p){
  const off=p?p.paused:B.paused;
  const label=off?tr("Снять паузу","Resume"):tr("Приостановить","Pause");
  present(p?"projectFlags":"pauseAll",label+" · "+(p?p.name:tr("Все проекты","All projects")),
    `<p>${off?tr("Автоматического перезапуска заданий не будет.","Tasks will not restart automatically."):tr("Новые запуски будут заблокированы. Atlas запросит отмену активных запусков. Уже выполненная работа может быть оплачена.","New runs will be blocked and Atlas will request cancellation of active runs. Work already done may still be charged.")}</p>`,
    label,{...(p?{p:p.p,rev:p.rev}:{}),paused:!off});
}
async function click(a,k){
  switch(a){
    case "rqFilter":filter=k;draw();return;
    case "rqAction":return requestForm(k);
    case "rqBlank":return requestBlank();
    case "rqFile":return $("#rqFile").click();
    case "rqRefresh":return render();
    case "lang":
      language=tr("en","ru");
      document.documentElement.lang=language;
      try{localStorage.setItem("atlas.language",language)}catch{}
      if(B)paint();else loginScreen(stoppedInstance);
      return;
    case "close":dialog.close();return;
    case "firstProject":return firstProject();
    case "loadExample":await api(a,{lang:language});return render();
    case "readPacket":return pickPacket();
    case "evidenceDownload":{
      const f=formState.record.files[Number(k)];
      const bytes=Uint8Array.from(atob(f.content),v=>v.charCodeAt(0));
      return saveBlob(new Blob([bytes],{type:"application/octet-stream"}),f.name);
    }
    case "newProject":return projectForm();
    case "editProject":return projectForm(P);
    case "office":return projectForm(byId(k));
    case "favorite":{
      const p=byId(k);
      await api("projectFlags",{p:p.p,rev:p.rev,favorite:!p.favorite});await render();return;
    }
    case "archiveProject":return archiveForm(k?byId(k):P);
    case "archive":return archiveForm();
    case "pauseProject":return pauseForm(byId(k));
    case "pauseAll":return pauseForm();
    case "newTask":return taskForm();
    case "edit":return taskForm(T);
    case "makePacket":return packetForm();
    case "packetZip":return downloadPacket(P.p,T.t,k);
    case "previewReply":return previewForm();
    case "resumeMerge":{
      const key=taskURL(P,T),review=await api("previewMerge",{p:P.p,t:T.t,packetId:k});
      if(T&&key===taskURL(P,T))return mergeDialog(review);
      return;
    }
    case "deferRest":
      dialog.querySelectorAll(".merge-pick").forEach(g=>{if(!g.querySelector(":checked"))g.querySelector('[value="defer"]').checked=true});
      return;
    case "undoMerge":
      return present(a,tr("Отменить правки ответа","Undo reply changes"),`<p>${tr("Вернуть прежние значения полей из сверки","Restore the values from before review")} #${esc(k)}?</p>
        <p>${tr("Пакет будет закрыт вместе с отложенными полями. История сохранится. Старые разрешения не восстановятся.","The entire packet will close, including deferred fields. History stays. Past approvals will not be restored.")}</p>`,
        tr("Вернуть поля","Restore fields"),{...ident(),eventId:Number(k),confirmed:true});
    case "decision":return present(a,tr("Принятое решение","Decision"),
      `<label class="field">${tr("Какое решение отменяет новое?","Which decision is replaced?")}<select name="supersedes"><option value="">${tr("Никакое","None")}</option>
      ${D.decisions.filter(x=>x.state!=="cancelled").map(x=>`<option value="${x.id}">#${x.id} · ${esc(x.text.slice(0,100))}</option>`).join("")}</select></label>`+
      field("text",tr("Что решили","Decision text"),"","area",2000,true)+field("version",tr("Версия кода или хэш","Version or hash"),T.version,"input",100)+
      `<label class="field">${tr("Основание · ссылка HTTP(S) или ID файла задачи","Evidence · HTTP(S) URL or task file ID")}<input name="evidence" maxlength="500" list="materials"></label>
      <datalist id="materials">${(T.files||[]).map(f=>`<option value="${esc(f.id)}">${esc(f.name)}</option>`).join("")}</datalist>
      ${(T.files||[]).length?`<div class="actions">${T.files.map(f=>btn("useFile",f.name,"attach","",f.id)).join("")}</div>`:""}`,
      tr("Записать решение","Record decision"),ident());
    case "useFile":$("#editor [name=evidence]").value=k;return;
    case "import":return present(a,tr("Импорт ответа","Import response"),
      `<p>${tr("Укажите источник и автора. Atlas обновит версию и последний результат, пометив запись как ручной импорт.","Enter the source and author. Atlas will update the version and latest result, marked as a manual import.")}</p>`+
      field("source",tr("Источник","Source"),T.profile,"input",120,true)+two(field("version",tr("Версия","Version"),T.version,"input",100,true),field("role",tr("Роль","Role"),T.role,"input",65,true))+
      field("text",tr("Текст или замечание","Response or comment"),"","area",6000,true),tr("Сохранить результат","Save result"),ident());
    case "handoff":return handoff();
    case "qwenSetup":return qwenSetup();
    case "qwenCancel":{
      const [p,t,id]=k.split("/");
      const card=location.hash==="#queue"?byId(p)?.tasks.find(x=>x.t===t):
        T?.p===p&&location.hash.slice(1).split("/").slice(0,3).join("/")===taskURL(P,T)?T:null;
      if(!B.owner||card?.t!==t||card.job?.kind!=="qwen"||card.job.id!==id||card.job.state!=="running")
        throw Error(qwenChanged());
      await api(a,{p,t,id});await render();return toast(tr("Запрошена отмена Qwen","Qwen cancellation requested"));
    }
    case "generationStatus":{
      const ids=ident(),r=await api(a,{p:ids.p});
      if(T?.p===ids.p&&T.t===ids.t&&T.rev===ids.rev)genSetup(r);
      return;
    }
    case "generationInspect":{
      const raw=$("#gen-raw").value,node=$("#gen-report");
      node.textContent="";
      const r=await api("generationStatus",{p:formState.record.p,raw});
      if(node.isConnected&&raw===$("#gen-raw").value){
        node.textContent=(r.report.compatible?tr("Описание соответствует лимитам","Declaration within limits"):
          tr("Не подходит","Incompatible")+" · "+r.report.issues.join(", "))+" · "+disconnected();
      }
      return;
    }
    case "generationCancel":{
      const [p,t,id]=k.split("/");
      await api(a,{p,t,id});await render();return toast(tr("Проверка отменена","Check cancelled"));
    }
    case "localSettings":return localSettings();
    case "localPreview":{
      const ids=ident(),r=await api(a,ids);
      if(T?.p===ids.p&&T.t===ids.t&&T.rev===ids.rev)localReview(r);
      return;
    }
    case "localCancel":{
      const [p,t,id]=k.split("/");
      await api(a,{p,t,id});await render();return toast(tr("Запрос отменён","Request cancelled"));
    }
    case "trialSettings":return trialSettings();
    case "trialPreview":{
      const ids=ident(),r=await api(a,{...ids,model:k});
      if(T?.p===ids.p&&T.t===ids.t&&T.rev===ids.rev)trialReview(r);
      return;
    }
    case "trialCancel":{
      const [p,t,id]=k.split("/");
      await api(a,{p,t,id});await render();return toast(tr("Тест отменён. Резерв освобождён.","Test cancelled. Reservation released."));
    }
    case "execute":case "cancelJob":case "settle":return executionForm(a);
    case "attach":return present(a,tr("Прикрепить файл","Attach file"),
      `<label class="field">${tr("Файл до 1 МиБ","File up to 1 MiB")}<input type="file" name="file" required accept=".txt,.md,.csv,.json,.log,.png,.jpg,.jpeg,.pdf"></label>
      <small>UTF-8 (.txt, .md, .csv, .json, .log), PNG, JPEG, PDF · ${tr("до 32 МиБ на проект. Не добавляйте секреты.","up to 32 MiB per project. Keep secrets out.")}</small>`,
      tr("Прикрепить","Attach"),ident());
    case "download":{
      const d=await api("download",{p:P.p,t:T.t,id:k});
      const bytes=Uint8Array.from(atob(d.content),ch=>ch.charCodeAt(0));
      saveBlob(new Blob([bytes],{type:"application/octet-stream"}),d.name);return;
    }
    case "probe":{
      const output=$("#probe-result");
      output.textContent=tr("Проверка…","Checking…");
      dialog.querySelector(".error").textContent="";
      try{
        const r=await api("probe",{p:k});
        output.textContent=tr("Подключение проверено","Connection checked")+" · "+r.kind+" / "+r.model;
      }catch(e){output.textContent="";throw e}
      return;
    }
    case "copy":
      try{await navigator.clipboard.writeText(assignment());toast(tr("Задание скопировано","Brief copied"))}
      catch{present("",tr("Текст задания","Task brief"),field("copy",tr("Выделите и скопируйте","Select and copy"),assignment(),"area",50000),"");dialog.querySelector("textarea").select()}
      return;
    case "inspectTransfer":return transferPicker();
    case "transferPreview":{
      const id=P.p,res=await api("transferPreview",{p:id});
      if(P?.p===id)return transferReview(res);
      return;
    }
    case "projectZip":{
      if(!confirm(tr("Частный отчёт включает историю и вложения. Сохранить его для просмотра? Для переноса используйте «Перенести проект».","This private report contains history and files. Save for viewing? Use Transfer project for migration.")))return;
      const id=P.p;
      saveBlob(await api(a,{p:id,rev:P.rev,lang:language}),id+"-project.zip");
      toast(tr("ZIP проекта собран. Храните его в защищённом месте.","Project ZIP ready. Keep it in a safe place."));return;
    }
    case "zip":{
      const id=T.t;
      saveBlob(await api("zip",{...ident(),lang:language,...(k?{n:Number(k)}:{})}),id+"-context"+(k?"-"+k:"")+".zip");
      toast(tr("ZIP сформирован в Atlas","Brief ZIP ready"));return;
    }
    case "readSnapshot":{
      const record=ident(),d=await api(a,{...record,n:Number(k)});
      if(record.p!==P?.p||record.t!==T?.t)return;
      return present("",tr("Снимок №","Snapshot #")+k,btn("zip",tr("Скачать этот снимок","Download this snapshot"),"zip","",k)+`<pre>${esc(assignment(d))}</pre>`,"");
    }
    case "system":return systemStatus();
    case "backupForm":return backupForm();
    case "recoveryList":return recoveryList();
    case "saveRecovery":return recoveryDownload();
    case "testRestore":{
      const button=[...dialog.querySelectorAll('[data-a="testRestore"]')].find(b=>b.dataset.k===k);
      const label=button.textContent;
      button.textContent=tr("Проверка…","Testing…");button.disabled=true;
      try{
        const result=await api(a,{name:k});
        if(dialog.open&&button.isConnected)return recoveryReport(result);
      }finally{button.textContent=label;button.disabled=false}
      return;
    }
    case "checkDatabase":{
      const r=await api(a);await systemStatus();
      toast(operationLabel(r.reason||r.outcome));return;
    }
    case "planOpenAI":return planForm();
    case "planLocal":return showPlan(await api("providerPlan",{p:P.p,kind:"local"}));
    case "refreshChanges":return render();
    case "clearChanges":changeFilter=sourceFilter=search="";$("#search").value="";draw();return;
    case "readChanges":{
      const view=D?.selected;
      if(!view?.receipt||k!==view.p||location.hash!=="#changes/"+k||changeFilter||sourceFilter||search.trim())return;
      const receipt=view.receipt;
      await api("markChanges",{p:k,...receipt,confirmed:true});
      if(location.hash==="#changes/"+k){
        await render();toast(tr("Просмотр отмечен. Журнал сохранён.","Marked as read. History retained."));
      }
      return;
    }
    case "horizon":horizon=k||"";draw();return;
    case "pageWeek":weekOffset=k==="0"?0:weekOffset+Number(k);horizon="week";draw();return;
    case "schedule":return scheduleDialog(k);
    case "calendar":return calendarForm(k);
    case "calendarBack":return calendarForm(formState.record.p,formState.record);
    case "pickDates":{
      const clear=!!dialog.querySelector("[name=pick]:checked");
      dialog.querySelectorAll("[name=pick]").forEach((el,i)=>el.checked=!clear&&i<100);
      return updatePick();
    }
    case "resetMap":weekOffset=0;priorityFilter=horizon=filter=search=profileFilter=projectFilter="";$("#search").value="";draw();return;
    case "pickClean":case "pickNone":
      for(const el of dialog.querySelectorAll("[name=accepted]"))el.checked=a==="pickClean"&&!el.disabled&&!el.closest(".conflicted");
      reviewCount();return;
    case "officeReport":{
      const payload=await api("officeReport",{p:P.p});
      saveBlob(new Blob([JSON.stringify(payload,null,2)],{type:"application/json"}),"atlas-office-receipt.json");
      return;
    }
    case "officeConfigure":return officeConfigPicker();
    case "officeConfigFile":{
      const config={schema:"atlas-office-read/1",project:formState.record.p,mode:"read-only",source:"office-"+k,scope:"demo-scope-"+k};
      saveBlob(new Blob([JSON.stringify(config,null,2)],{type:"application/json"}),"atlas-office-"+k+".json");
      return;
    }
    case "officeRead":{
      const p=P.p;
      return officeQueue(p,await api("officeRead",{p,revision:Number(k)}));
    }
    case "officeFile":return officeUpload();
    case "officeDemo":{
      const p=P.p,index=Number(k);
      if(!B.owner||P.archived)return;
      const data={p,...await api("officeSample",{p,index})};
      if(P?.p!==p)return;
      const sample=JSON.parse(data.raw),same=m=>m?.source===sample.source&&m.scope===sample.scope;
      const prior=[...(D.events||[])].reverse().find(e=>["officeImport","officeRejected"].includes(e.kind)&&same(e.meta))?.meta||D.office;
      // Never offer a synthetic continuation of a different file with a similar source label.
      if(prior&&prior.revision<sample.revision){
        const prev=await api("officeSample",{p,index:index-2});
        if(P?.p!==p)return;
        if(prior.sha256!==prev.sha256)throw Error(tr("Последний снимок получен из другого пакета. Выберите файл.","Last snapshot differs from this sample. Select a file instead."));
      }
      return officeReview(data,await api("officePreview",data),true);
    }
    case "stop":return present(a,tr("Остановить Atlas?","Stop Atlas?"),`<p>${tr("Карточки сохранятся. Для нового входа запустите","All records will be kept. To sign in again, run")} Start-Atlas.cmd.</p>`,tr("Остановить","Stop"));
    case "logout":await api(a);loginScreen();return;

    case "confirm": {
    const resultRun=T.result_run||0;
    return present(a,tr("Подтвердить завершение","Confirm completion"),
      `<p>${tr("Проверьте результат. После подтверждения текущее назначение закроется.","Review the result. Confirmation closes the current assignment.")}</p>
      <strong>${esc(T.result_source||tr("Источник не указан","Source unavailable"))}</strong>
      <p>${tr("Назначение результата","Result assignment")} ${resultRun?"№"+resultRun:tr("не указано","unknown")} · ${tr("текущее","current")} №${T.run}</p>
      ${resultRun!==T.run?`<div class="notice paused">${tr("Результат не привязан к текущему назначению. Убедитесь, что он по-прежнему актуален.","This result is not linked to the current assignment. Check that it is still valid.")}</div>`:""}
      ${T.result_version!==T.version||resultRun!==T.run?`<div class="notice paused">${esc(tr("Версия результата","Result version")+" · "+(T.result_version||"?")+" → "+(T.version||"—"))}</div>
      <label class="tick"><input type="checkbox" name="reviewedVersion" required>${tr("Сверил результат с текущей версией","I checked this result against the current version")}</label>`:""}
      <pre>${esc(T.result)}</pre>`,tr("Подтвердить результат","Confirm result"),{...ident(),confirmed:true,resultRun});
    }
    case "snapshot":case "reopen":
      await api(a,ident());await render();toast(a==="snapshot"?tr("Снимок сохранён","Snapshot saved"):tr("Задача возвращена в очередь","Task queued again"));return;
  }
}
function fail(e){
  if(dialog.open)dialog.querySelector(".error").textContent=e.message;
  else toast(e.message);
}
function micros(s){
  const n=s.trim().replace(",",".");
  if(!/^\d+(?:\.\d{1,6})?$/.test(n))throw Error(tr("Введите сумму в USD, до шести знаков после запятой.","Enter a USD amount with up to six decimal places."));
  const [whole,frac=""]=n.split("."),value=Number(whole)*1e6+Number(frac.padEnd(6,"0"));
  if(!Number.isSafeInteger(value))throw Error(tr("Слишком большая сумма","Amount too large"));
  return value;
}
async function dataFor(op,record,f){
  if(op==="qwenPreview"){
    const selection=f.getAll("selection");
    if(!qwenCurrent(record)||!selection.every(k=>Object.hasOwn(genFields(),k)&&T[k]?.trim()))throw Error(qwenChanged());
    return {...record,selection};
  }
  if(op==="generationPreview")return {...record,selection:f.getAll("selection")};
  if(op==="generationAllow")return record;
  if(op==="localSettings")return {...record,limit:Number(f.get("limit"))};
  if(op==="localAllow")return record;
  if(op==="trialSettings")return {...record,limit:Number(f.get("limit")),enabled:f.getAll("enabled")};
  if(op==="trialAllow")return record;
  if(op==="inspectTransfer"||op==="readPacket"){
    const file=f.get("file"),checksum=f.get("checksum").trim().toLowerCase();
    if(op==="readPacket"&&(!file?.size||file.size>10*1024*1024))throw Error(tr("Выберите ZIP до 10 МиБ","Select a ZIP up to 10 MiB"));
    if(!file?.size||file.size>37*1024*1024)throw Error(tr("Выберите ZIP до 37 МиБ","Select a ZIP up to 37 MiB"));
    if(checksum&&!/^[a-f0-9]{64}$/.test(checksum))throw Error(tr("Проверьте формат SHA-256","Check SHA-256 format"));
    return {file,checksum};
  }
  if(op==="transferZip"||op==="applyTransfer"){
    if(!f.has("consent"))throw Error(tr("Нужно подтверждение","Confirmation required"));
    return {...record,confirmed:true};
  }
  if(op==="prepareRollback")return {name:record.name,seal:record.seal,confirmed:true};
  if(op==="ownerRequest")return requestData(record,f);
  if(op==="calendarPreview"){
    const picked=new Set(f.getAll("pick"));
    const items=record.candidates.filter(v=>picked.has(v.t));
    if(!items.length||items.length>100||record.p!==f.get("scope"))throw Error(tr("Выберите от 1 до 100 задач","Select 1–100 tasks"));
    return {p:record.p,items,fields:f.getAll("fields"),lang:language};
  }
  if(op==="calendarExport")return record;
  const data={...record,...Object.fromEntries(f)};
  if(["newTask","handoff"].includes(op)&&!data.profile)throw Error(tr("Включите профиль в настройках проекта.","Enable a profile in project settings."));
  if(["edit","newTask"].includes(op))data.deps=f.getAll("deps");
  if(["updateProject","newProject"].includes(op)){
    data.allowed=f.getAll("allowed");
    data.favorite=f.has("favorite");
    data.budget=micros(data.budget);
  }
  if(op==="confirm")data.reviewedVersion=f.has("reviewedVersion");
  if(op==="decision"){
    if(data.supersedes)data.supersedes=Number(data.supersedes);else delete data.supersedes;
  }
  if(op==="import"&&T.version&&T.version!==data.version.trim()){
    if(!confirm(tr("Заменить версию карточки? ","Replace card version? ")+T.version+" → "+data.version))throw Error(tr("Версия сохранена без изменений","Version unchanged"));
    data.confirmVersion=true;
  }
  if(op==="makePacket"){
    data.files=f.getAll("files");data.includeOffice=f.has("includeOffice");
  }
  if(op==="officeConfigPreview"){
    const file=f.get("file");
    if(!file?.size||file.size>2048)throw Error(tr("Настройки до 2 КиБ","Settings up to 2 KiB"));
    const raw=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer());
    return {p:record.p,raw};
  }
  if(op==="officeConfigApply")return record;
  if(op==="officeDecide"){
    const {keys,...info}=record,choices={accepted:[],rejected:[],deferred:[]};
    f.getAll("officeDecision").forEach((kind,i)=>choices[kind].push(keys[i]));
    return {...info,...choices,confirmed:true};
  }
  if(op==="officeApply"){
    data.accepted=f.getAll("accepted");
    if(!data.accepted.length&&!confirm(tr("Отклонить весь снимок? Решение сохранится в журнале. Для исправления потребуется новая ревизия.","Decline this snapshot? This is recorded. Reconsideration requires a new revision.")))throw Error(tr("Отказ не записан","Rejection cancelled"));
  }
  if(op==="officePreview"){
    const file=f.get("file");
    if(!file?.size||file.size>32768)throw Error(tr("Выберите пакет до 32 КиБ","Choose a packet up to 32 KiB"));
    const raw=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer());
    return {p:record.p,raw,sha256:data.sha256.trim()};
  }
  if(op==="providerPlan"){
    data.input_rate=micros(data.input_rate);data.output_rate=micros(data.output_rate);
    data.input_limit=Number(data.input_limit);
  }
  if(op==="mergeReply")return mergePayload(record,f);
  if(op==="previewMerge"){
    const file=f.get("file"), raw=f.get("json").trim();
    if(file?.size>65536||Boolean(file?.size)===Boolean(raw))throw Error(tr("Укажите один файл или текст до 64 КиБ","Provide one file or paste up to 64 KiB"));
    let text;
    try{text=raw||new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer())}
    catch{throw Error(tr("Нужен JSON в UTF-8","Use a UTF-8 JSON file"))}
    if(new Blob([text]).size>65536)throw Error("64 KiB");
    return {p:record.p,t:record.t,raw:text};
  }
  if(op==="settle")data.cost=micros(data.cost);
  if(op==="attach"){
    const file=f.get("file");
    if(!file?.size||file.size>1048576)throw Error(tr("Выберите непустой файл до 1 МиБ","Choose a non-empty file up to 1 MiB"));
    const bytes=new Uint8Array(await file.arrayBuffer());
    let binary="";
    for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
    delete data.file;
    data.name=file.name;data.content=btoa(binary);
  }
  return data;
}
document.addEventListener("click",async e=>{
  const target=e.target.closest("[data-a]");
  if(!target||busy)return;
  busy=true;
  try{await click(target.dataset.a,target.dataset.k)}catch(err){fail(err)}finally{busy=false}
});
document.addEventListener("submit",async e=>{
  e.preventDefault();if(busy)return;
  const form=e.target, f=new FormData(form);
  const {op,record}=form.id==="note"?{op:"note",record:ident()}:formState;
  if(!op||op==="qwenReview"||op==="qwenAllow")return;
  busy=true;
  try{
    if(op==="composeReply")return composeReply(record,f);
    const data=await dataFor(op,record,f);
    if(op==="readPacket"){
      const packet=await uploadProject(op,data);
      if(dialog.open&&form.isConnected)packetReplyForm(packet);
      return;
    }
    const res=["inspectTransfer","applyTransfer"].includes(op)?await uploadProject(op,data):await api(op,data);
    if(op==="qwenPreview"){
      if(form.isConnected&&dialog.open)qwenReview(data,res);
      return;
    }
    if(op==="generationPreview"){
      if(form.isConnected&&dialog.open&&T?.p===record.p&&T.t===record.t&&T.rev===record.rev)genPreview(res);
      return;
    }
    if(op==="generationAllow"){
      dialog.close();formState=null;await render();
      return toast(tr("Проверка в очереди. На отмену 5 секунд.","Check queued. Cancel within 5 seconds."));
    }
    if(["localAllow","localSettings"].includes(op)){
      dialog.close();formState=null;await render();
      return toast(op==="localAllow"?tr("Запрос в очереди. На отмену 5 секунд.","Queued. You have 5 seconds to cancel."):tr("Лимит сохранён","Limit saved"));
    }
    if(["trialAllow","trialSettings"].includes(op)){
      dialog.close();formState=null;await render();
      return toast(op==="trialAllow"?tr("Тест в очереди. На отмену есть 20 секунд.","Queued. You have 20 seconds to cancel."):tr("Настройки сохранены","Settings saved"));
    }
    if(op==="prepareRollback")return recoveryReport(res,true);
    if(op==="inspectTransfer")return transferReview(res,data.file);
    if(op==="applyTransfer"){
      dialog.close();await render();
      return res.state==="imported"?transferReceipt(res):transferReview(res);
    }
    if(op==="transferZip"){
      saveBlob(res,record.p+"-atlas-transfer.zip");dialog.close();
      return toast(tr("Частный пакет готов","Private archive ready"));
    }
    if(op==="calendarPreview")return calendarReview(data,res);
    if(op==="calendarExport"){
      saveBlob(new Blob([res.ics],{type:"text/calendar;charset=utf-8"}),"atlas.ics");
      dialog.close();return toast(tr("Файл подготовлен · событий ","Calendar ready · events ")+res.count);
    }
    if(op==="schedule"){
      dialog.close();await render();return toast(tr("План обновлён","Schedule updated"));
    }
    if(op==="providerPlan")return showPlan(res);
    if(op==="officeConfigPreview")return form.isConnected?officeConfigReview(data,res):undefined;
    if(op==="officePreview")return officeReview(data,res);
    if(op==="createBackup"){
      await systemStatus();
      toast(operationLabel(res.reason||res.outcome));return;
    }
    if(op==="previewMerge"){dialog.close();if(T&&T.p===record.p&&T.t===record.t)return mergeDialog(res,data.raw);return}
    if(op==="note")form.reset();
    dialog.close();
    if(op==="stop"){loginScreen(true);return}
    search=filter=profileFilter=projectFilter="";
    const dest=op==="newTask"||op==="firstProject"?"task/"+res.p+"/"+res.t:op==="newProject"?"project/"+res.p+"/tasks":"";
    if(dest)location.hash=dest;else await render();
    if(op==="makePacket")await downloadPacket(record.p,record.t,res.packetId);
    if(op==="officeConfigApply")return toast(tr("Канал настроен. Получите первый снимок.","Channel ready. Fetch the first snapshot."));
    if(op==="officeDecide")return toast(res.state==="duplicate"?tr("Новых решений нет","No new choices"):res.state==="deferred"?tr("Отложенные строки сохранены","Deferred rows saved"):tr("Сверка завершена","Review complete"));
    if(op==="officeApply")return toast(res.state==="rejected"?tr("Отказ записан","Rejection recorded"):res.state==="duplicate"?tr("Пакет уже записан","Already recorded"):tr("Пакет Office принят","Office packet accepted"));
    if(res.state==="deferred")return toast(tr("Выбор сохранён. Продолжите в «Запросах».","Saved. Continue in Requests."));
    if(res.state==="duplicate")return toast(tr("Этот ответ уже записан","This reply was already saved"));
    toast(op==="handoff"?tr("Передача записана · контекст сохранён","Handoff recorded · context saved"):tr("Сохранено","Saved"));
  }catch(e){fail(e)}finally{busy=false}
});
document.addEventListener("change",e=>{
  const el=e.target;
  if(el.closest(".merge-pick")){
    const permit=el.closest(".merge-row").querySelector(".merge-permit");
    if(permit){
      permit.hidden=el.value!=="accept";
      const box=permit.querySelector("input");box.required=!permit.hidden;box.checked=false;
    }
  }
  if(el.id==="rqFile")return requestFile(el);
  if(el.id==="changeType"){changeFilter=el.value;draw()}
  if(el.id==="changeSource"){sourceFilter=el.value;draw()}
  if(el.name==="pick")updatePick();
  if(el.name==="scope"&&formState?.op==="calendarPreview")return calendarForm(el.value);
  if(el.id==="priorityFilter"){priorityFilter=el.value;draw()}
  if(el.id==="office-filter"||el.name==="officeDecision")officeQueueCount();
  if(el.name==="accepted")reviewCount();
  if(el.id==="filter"){filter=el.value;draw()}
  if(el.id==="profileFilter"){profileFilter=el.value;draw()}
  if(el.id==="projectFilter"){projectFilter=el.value;draw()}
  if(el.name==="p"&&$("#relations")){
    const p=byId(el.value);
    $("#relations").innerHTML=relations(p);
    $("#profiles").innerHTML=profiles(p);
  }
});
document.addEventListener("input",e=>{
  if(e.target.id==="gen-raw")$("#gen-report").textContent="";
  if(e.target.id==="search"){
    search=e.target.value;
    if(T||P&&!location.hash.endsWith("/tasks")||location.hash==="#map"){
      location.hash="all";return;
    }
    draw();
  }
});
document.addEventListener("keydown",e=>{
  if(e.key==="/"&&!dialog.open&&!/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)&&$("#search")){e.preventDefault();$("#search").focus()}
});
window.addEventListener("hashchange",async()=>{
  dialog.close();changeFilter=sourceFilter="";weekOffset=0;priorityFilter=horizon=filter=profileFilter=projectFilter="";
  if(location.hash!=="#all")search="";
  window.scrollTo(0,0);
  try{await render();if(search&&$("#search")){$("#search").focus();$("#search").setSelectionRange(search.length,search.length)}}
  catch(e){fail(e);if(B)location.hash="home"}
});
async function init(){
  if(location.hash.startsWith("#login=")){
    const code=location.hash.slice(7);history.replaceState(null,"","/");
    await api("login",{code});
  }
  await render();
}
init().catch(e=>{loginScreen();toast(e.message)});
