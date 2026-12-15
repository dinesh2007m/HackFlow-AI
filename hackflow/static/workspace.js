import {S,actions,pages,filters,hooks,ic,esc,get,evName,nav,btn,ib,badge,empty,header,panel,opt,field,select,area,tick,tip,note,grid,choices,formvals,fmt,when,dateKey,dueDay,relative,localInput,initials,emblem,idTone,modal,close,notify,api,save,finish,safeLink,filterbar,filterSelect,matches,removeBtn,linkButton,clipboard} from "./ui.js";
const eventFields={organizer:"Organizer",website:"Event website",category:"Category",mode:"Online / offline / hybrid",venue:"Venue",start:"Start date",end:"End date",teamSize:"Official team size",fees:"Registration fee",eligibility:"Eligibility",tracks:"Innovation tracks",problem:"Problem statement",rounds:"Rounds and timeline",requirements:"Submission requirements",judging:"Judging criteria",prizes:"Prizes",contact:"Organizer contact",certificate:"Certificate availability",github:"GitHub repository",demo:"Demo video",links:"Other important links",notes:"Idea notes"};
const longFields=["eligibility","tracks","problem","rounds","requirements","judging","prizes","contact","certificate","links","notes"];
let eventTab="Overview",calendarOffset=0;
function cards(events){return events.map(e=>`<button class="event-card" data-act="go" data-id="events/${e.id}"><div class="row spread">${emblem(e.name,idTone(e.id))}${badge(e.status)}</div><h3>${esc(e.name)}</h3><p>${esc(e.organizer||"Organizer pending")}</p><div class="cardfoot">${ic("calendar",15)}${esc(e.start?fmt(e.start):"Date pending")}<span>${esc(e.mode||"")}</span></div></button>`).join("")}
function eventRow(e,i){return `<button class="entityrow" data-act="go" data-id="events/${e.id}">${emblem(e.name,i)}<span class="grow"><strong>${esc(e.name)}</strong><small>${esc(e.organizer||e.category||"Event workspace")}</small></span>${badge(e.status)}${ic("chevron",15)}</button>`}
function sortedTasks(){return [...S.tasks].filter(t=>!t.done&&t.due).sort((a,b)=>dueDay(a.due).localeCompare(dueDay(b.due))||a.due.localeCompare(b.due))}
const activeAdmin=()=>S.events.flatMap(e=>Object.entries(e.admin).filter(([,v])=>["Pending","Requested"].includes(v.status)).map(([name,v])=>({event:e.id,title:name,...v})));
function deadlineRow(t){return `<button class="entityrow deadline-row" data-act="task-edit" data-id="${t.id}"><span class="dateblock"><small>${esc(fmt(t.due,{month:"short",day:undefined}))}</small><strong>${esc(fmt(t.due,{day:"numeric",month:undefined}))}</strong></span><span class="grow"><strong>${esc(t.title)}</strong><small>${esc(evName(t.event))}</small></span><span class="duedesc">${esc(relative(t.due))}</span></button>`}
const openBtn=(page,label="View all")=>btn(label,"go",page,"textbtn","arrow");
function orbitArt(date,mode="date"){return `<div class="orbit-art" aria-hidden="true"><span class="orbit o1"></span><span class="orbit o2"></span><span class="orbit o3"></span><i class="orbital-dot"></i><i class="sparkle s1">✧</i><i class="sparkle s2">✦</i><div class="ticket"><div class="ticketbar"><i></i><i></i></div><small>${esc(date?fmt(date,{month:"long",day:undefined}):"EVENTS")}</small><b>${esc(date?fmt(date,{day:"2-digit",month:undefined}):"+")}</b></div></div>`}
export {orbitArt};
pages.dashboard=()=>{
 const ts=sortedTasks(),next=ts.find(t=>dueDay(t.due)>=dateKey())||ts[0],e=next&&get("events",next.event);
 const pending=activeAdmin();
 const stats=[["Tracked events",S.events.length,"events","events"],["Open tasks",S.tasks.filter(t=>!t.done).length,"tasks","tasks"],["Saved teams",S.teams.length,"teams","teams"],["Achievements",S.events.filter(e=>["Winner","Runner-up","Finalist","Shortlisted"].includes(e.status)).length,"achievements","achievements"]];
 return `<div class="dateline"><span class="live-dot"></span>${esc(fmt(new Date().toISOString(),{weekday:"long",day:"numeric",month:"long",year:"numeric"}))}</div>`+header("Workspace overview","Your hackathons, deadlines and college approvals in one place.",btn("Add hackathon","event-add","","btn primary","plus"))+
 `<section class="hero"><div class="hero-copy"><span class="herolabel">${ic("clock",15)} ${next?"NEXT DEADLINE":"EVENT WORKSPACE"}</span><h2>${esc(next?.title||"Track your first hackathon")}</h2><p>${esc(next?(e?.name||"Personal task")+" · "+when(next.due):"Import an announcement to start your event timeline.")}</p>${btn(next?(e?"Open event":"Open task"):"Import event",next?(e?"go":"task-edit"):"event-import",next?(e?"events/"+e.id:next.id):"","hero-btn","arrow")}</div>${orbitArt(next?.due)}</section>`+
 `<div class="stats">${stats.map(([label,n,icon,p],i)=>`<button data-act="go" data-id="${p}" class="stat"><span class="stat-icon tone${i}">${ic(icon,20)}</span><span><small>${label}</small><b>${n}</b></span></button>`).join("")}</div>`+
 `<div class="twocol">${panel("Upcoming deadlines",ts.length?ts.slice(0,4).map(deadlineRow).join(""):empty("No open deadlines","Add a dated task to see it here."),openBtn("tasks"))}${panel("College desk",pending.length?pending.slice(0,4).map(a=>`<button class="entityrow" data-act="admin-edit" data-id="${a.event}"><span class="softicon">${ic("college")}</span><span class="grow"><strong>${esc(a.title)}</strong><small>${esc(evName(a.event))}</small></span>${badge(a.status)}</button>`).join(""):empty("Approvals are clear","Track a college requirement from an event."),openBtn("college"))}</div>`+
 panel("Your hackathons",S.events.length?S.events.slice(0,4).map(eventRow).join(""):empty("Your event list is empty","Add an event manually or import its announcement."),openBtn("events"));
};
pages.events=(id)=>{
 if(id&&get("events",id))return eventDetail(get("events",id));
 const f=filters.events||{},es=S.events.filter(e=>matches(f.q,e.name,e.organizer,e.category)&&(!f.status||e.status===f.status));
 const v=f.view||"list";
 const toggles=["list","table","board"].map(x=>btn("", "event-view",x,"seg "+(x===v?"selected":""),x,`aria-label="${x} view" title="${x} view"`)).join("");
 let content=es.length?panel("Events · "+es.length,es.map(eventRow).join("")):empty("No matching hackathons","Add an event or adjust your filters.");
 if(es.length&&v==="table")content=panel("Event table",`<div class="tablewrap"><table><thead><tr><th>Event</th><th>Organizer</th><th>Starts</th><th>Team</th><th>Status</th></tr></thead><tbody>${es.map(e=>`<tr><td>${btn(e.name,"go","events/"+e.id,"textbtn")}</td><td>${esc(e.organizer)}</td><td>${esc(fmt(e.start))}</td><td>${esc(get("teams",e.team)?.name||"Solo")}</td><td>${badge(e.status)}</td></tr>`).join("")}</tbody></table></div>`);
 if(es.length&&v==="board")content=`<div class="board">${S.meta.statuses.filter(s=>es.some(e=>e.status===s)).map(s=>`<div class="lane"><h3>${esc(s)}</h3>${cards(es.filter(e=>e.status===s))}</div>`).join("")}</div>`;
 return header("My hackathons","Track each event from discovery to results.",btn("Import event","event-import","","btn","upload")+btn("Add hackathon","event-add","","btn primary","plus"))+filterbar("events",filterSelect("events","status",S.meta.statuses,"All statuses")+`<div class="segments">${toggles}</div>`)+content;
};
actions["event-view"]=({id})=>{filters.events={...filters.events,view:id};hooks.render()};
function eventDetail(e){
 const tabs=["Overview","Project & tasks","Documents","College","Activity"];
 const tasks=S.tasks.filter(t=>t.event===e.id),docs=S.documents.filter(d=>d.event===e.id),team=get("teams",e.team);
 const project=`<div class="facts"><div><small>Team</small><b>${esc(team?.name||"Solo")}</b></div><div><small>Event dates</small><b>${esc(e.start?fmt(e.start)+(e.end?" – "+fmt(e.end):""):"Pending")}</b></div><div><small>Mode / venue</small><b>${esc([e.mode,e.venue].filter(Boolean).join(" · ")||"Pending")}</b></div><div><small>Task progress</small><b>${tasks.length?Math.round(tasks.filter(t=>t.done).length/tasks.length*100):0}%</b></div></div>`;
 let body="";
 if(eventTab==="Overview")body=project+`<div class="twocol">${panel("Event brief",`<dl class="kv">${Object.entries(eventFields).filter(([k])=>e[k]&&!["website","github","demo","links","notes","start","end","organizer","category","mode","venue"].includes(k)).map(([k,l])=>`<div><dt>${l}</dt><dd>${esc(e[k])}</dd></div>`).join("")||"<p>Add the official requirements in Edit event.</p>"}</dl>`)}${panel("Team roster",`<div class="pad">${[S.profile,...e.roster.map(k=>get("people",k)).filter(Boolean)].map(p=>`<div class="personline"><span class="avatar">${esc(initials(p.name))}</span><span><b>${esc(p.name||"You")}</b><small>${esc([p.register,p.collegeEmail].filter(Boolean).join(" · "))}</small></span></div>`).join("")}</div>`,btn("Copy","copy-event-team",e.id,"textbtn","copy"))}</div>`+panel("Important links",`<div class="pad linklist">${[safeLink(e.website,"Event website"),safeLink(e.github,"GitHub repository"),safeLink(e.demo,"Demo video"),esc(e.links)].filter(Boolean).join(" ")||"No links saved."}</div>`);
 else if(eventTab==="Project & tasks")body=project+panel("Round deliverables",tasks.map(taskRow).join("")||empty("No project tasks"),btn("Add task","task-new",e.id,"textbtn","plus"))+panel("Idea notes",`<p class="pad pre">${esc(e.notes||"No idea notes yet.")}</p>`,btn("Edit","event-edit",e.id,"textbtn","edit"));
 else if(eventTab==="Documents")body=panel("Event documents",docs.map(d=>`<button data-act="doc-view" data-id="${d.id}" class="entityrow">${ic("docs")}<span class="grow"><strong>${esc(d.name)}</strong><small>${esc(d.round||d.type)}</small></span>${badge("v"+d.version)}</button>`).join("")||empty("No documents linked"),btn("Add document","doc-new",e.id,"textbtn","plus"));
 else if(eventTab==="College")body=panel("Administrative requirements",adminRows(e),btn("Edit requirements","admin-edit",e.id,"textbtn","edit"))+panel("Form submissions",S.attempts.filter(x=>x.event===e.id).map(a=>`<button class="entityrow" data-act="attempt" data-id="${a.id}"><strong class="grow">${esc(a.name)}</strong>${badge(a.status)}</button>`).join("")||empty("No form drafts yet"),btn("Prepare form","form-prepare",e.id,"textbtn","plus"))+panel("Correspondence",`<div class="pad">${btn("Prepare a message","draft",e.id,"btn","mail") + S.messages.filter(m=>m.event===e.id).map(m=>btn(m.subject,"message-open",m.id,"textbtn","forms")).join("")}</div>`);
 else body=panel("Event history",`<ul class="timeline">${[...e.history.map(h=>({title:h.status,at:h.at})),...S.activity.filter(a=>a.event===e.id)].sort((a,b)=>b.at.localeCompare(a.at)).map(x=>`<li><b>${esc(x.title)}</b><small>${esc(when(x.at))} ${esc(x.detail||"")}</small></li>`).join("")}</ul>`);
 return btn("My hackathons","go","events","backlink","back")+header(e.name,[e.organizer,e.category].filter(Boolean).join(" · "),badge(e.status)+btn("Edit event","event-edit",e.id,"btn","edit"))+
 `<nav class="tabs">${tabs.map(x=>btn(x,"event-tab",x,x===eventTab?"active":"")).join("")}</nav>`+body;
}
actions["event-tab"]=({id})=>{eventTab=id;hooks.render()};
actions["copy-event-team"]=({id})=>{const e=get("events",id);return clipboard([S.profile,...e.roster.map(p=>get("people",p))].filter(Boolean).map(p=>[p.name,p.register,p.collegeEmail].filter(Boolean).join(" | ")).join("\n"))};
function deadlineFields(d={}){
 return `<div class="deadline-fields">${field("dlabel","Deadline / round",d.title||"","text",'placeholder="e.g. Abstract submission"')}${field("ddate","Date",dueDay(d.due),"date")}${field("dtime","Time (optional)",d.due?.length>10?localInput(d.due).slice(11):"","time")}${ib("Remove deadline","row-remove","","close")}</div>`;
}
actions["row-remove"]=(_,el)=>el.closest(".deadline-fields,.question-edit")?.remove();
actions["deadline-more"]=()=>document.querySelector("#deadline-fields").insertAdjacentHTML("beforeend",deadlineFields());
export function eventEditor(e={},imp=null){
 const editing=!!e.id,dt=imp?.deadlines||[];
 const matches=Object.entries(imp?.evidence||{}).filter(([,v])=>v.method.includes("similarity"));
 const review=imp?tip("From "+(imp.origin||"announcement")+" · "+dt.length+" deadline(s). Check all suggestions before saving.")+(matches.length?`<section class="formsection"><h3>Suggested field matches</h3>${matches.map(([key,v])=>`<p>${esc(v.label)} → <b>${esc(eventFields[key]||key)}</b> · ${esc(v.method)}</p>`).join("")}${tip("Scores measure label similarity. You decide whether each value fits.")}</section>`:""):"";
 const renderField=k=>longFields.includes(k)?area(k,eventFields[k],e[k]||""):field(k,eventFields[k],e[k]||"",["start","end"].includes(k)?"date":["website","github","demo"].includes(k)?"url":"text");
 const base=grid(field("name","Event name",e.name||"","text","required maxlength=180")+renderField("organizer")+select("status","Participation status",S.meta.statuses,e.status||"Discovered")+select("team","Team",choices("teams"),e.team||"","Solo / choose later")+renderField("website")+renderField("category")+renderField("start")+renderField("end")+renderField("mode")+renderField("venue"));
 const details=`<details ${imp?"open":""}><summary>Requirements, project and contacts</summary>${grid(Object.keys(eventFields).filter(k=>!["organizer","website","category","start","end","mode","venue"].includes(k)).map(renderField).join(""))}</details>`;
 const deadlines=editing?"":`<section class="formsection"><h3>Deadlines and reminders</h3>${tip("Times use "+S.settings.timezone+". Date-only reminders start at 09:00.")}<div id="deadline-fields">${(dt.length?dt:[{}]).map(deadlineFields).join("")}</div>${btn("Add deadline","deadline-more","","textbtn","plus")}${tick("makeChecklist","Create tasks from the submission requirements (one item per line).",!!e.requirements)}</section>`;
 modal(editing?"Edit hackathon":imp?"Review imported event":"Add a hackathon",(imp?.duplicate?note("Possible duplicate: "+imp.duplicate):"")+review+base+details+deadlines+((imp?.source||e.source)?`<details><summary>Original announcement</summary><pre>${esc(imp?.source||e.source)}</pre></details>`:"")+(editing?removeBtn("events",e.id):""),async f=>{
  const data={...e,...formvals(f),source:imp?.source||e.source||"",makeChecklist:f.elements.makeChecklist?.checked||false};
  data.deadlines=[...f.querySelectorAll(".deadline-fields")].map(row=>{const label=row.querySelector('[name=dlabel]').value.trim(),date=row.querySelector('[name=ddate]').value,time=row.querySelector('[name=dtime]').value;if((label||time)&&!date||date&&!label)throw new Error("Each deadline needs both a label and a date.");return {title:label,due:date+(time?"T"+time:"")}}).filter(x=>x.title);
  const out=await save("events",data,editing?e:null);eventTab="Overview";await finish("Hackathon saved");nav("events/"+out.id);
 },editing?"Save changes":"Save hackathon",true);
}
actions["event-add"]=()=>eventEditor();actions["event-edit"]=({id})=>eventEditor(get("events",id));
actions["sample-event"]=()=>{
 const day=n=>dateKey(new Date(Date.now()+n*86400000));
 const f=document.querySelector("dialog form");
 f.elements.url.value=""; f.elements.file.value="";
 f.elements.text.value=["Event: Harbour Code Sprint","Organizer: Harbour Computing Club","Mode: Hybrid","Venue: Northlight Campus","Eligible participants: Undergraduate students","Participants per team: 2 to 4","Files to submit: Project deck; Repository link","Registration deadline: "+day(2)+" at 6 PM IST","Round 1 submission: "+day(4)+" at 5 PM IST","Round 2 presentation: "+day(8)+" at 10 AM IST","Event dates: "+day(8)+" to "+day(9)].join("\n");
 f.elements.text.focus();
};
actions["event-import"]=()=>modal("Import an event",tip("Choose one source. Review the extracted details before adding the event.")+btn("Use fictional announcement","sample-event","","textbtn")+field("url","Public event or Google Form URL","","url",'placeholder="https://…"')+area("text","Announcement or email text","","placeholder='Paste the event announcement…'")+field("file","Brochure, screenshot or text file","","file",'accept=".pdf,.jpg,.jpeg,.png,.webp,.txt,.eml,.md"'),async f=>{
 const url=f.url.value.trim(),text=f.text.value.trim(),file=f.file.files[0];if([url,text,file].filter(Boolean).length!==1)throw new Error("Choose exactly one import source.");
 let result;if(file){const fd=new FormData();fd.append("file",file);result=await api("/api/import/file","POST",fd)}else result=await api("/api/import/event","POST",{url,text});eventEditor(result.event,result);
},"Extract details");
export function taskRow(t){const p=S.priorities.find(x=>x.id===t.id);return `<div class="entityrow"><button class="check-btn ${t.done?"checked":""}" data-act="task-toggle" data-id="${t.id}" aria-label="${t.done?"Reopen":"Complete"} ${esc(t.title)}">${t.done?ic("check",14):""}</button><button class="plain grow" data-act="task-edit" data-id="${t.id}"><strong>${esc(t.title)}</strong><small>${esc([evName(t.event),t.round,get("people",t.assignee)?.name,p?.reason].filter(Boolean).join(" · "))}</small></button><span class="duedesc">${esc(t.due?when(t.due):"Unscheduled")}</span>${ib("Edit task","task-edit",t.id)}</div>`}
export function taskEdit(t={},event=""){
 const edit=!!t.id;
 modal(edit?"Edit task":"Add task",grid(field("title","Task",t.title||"","text","required maxlength=180")+select("event","Hackathon",choices("events"),t.event||event,"Personal task")+select("type","Task type",S.meta.types,t.type||"Other")+select("importance","Importance",["High","Normal","Low"],t.importance||"Normal")+field("date","Due date",dueDay(t.due),"date")+field("time","Time ("+S.settings.timezone+")",t.due?.length>10?localInput(t.due).slice(11):"","time")+field("round","Round",t.round||"")+select("assignee","Assigned to",choices("people"),t.assignee,"Me")+field("offsets","Remind me before (minutes)",(t.offsets||S.settings.offsets).join(", ")))+tip("For example 1440, 360, 60 reminds you one day, six hours and one hour before the deadline.")+tick("done","Completed",t.done)+(edit?removeBtn("tasks",t.id):""),async f=>{
 const v=formvals(f);if(v.time&&!v.date)throw new Error("Add a date for this time.");await save("tasks",{...t,...v,done:f.done.checked,due:v.date+(v.time?"T"+v.time:""),offsets:parseOffsets(v.offsets)},edit?t:null);await finish("Task saved");
 },edit?"Save task":"Create task");
}
export function parseOffsets(raw){return String(raw).split(",").map(v=>v.trim()).filter(Boolean).map(v=>{if(!/^\d+$/.test(v))throw new Error("Separate reminder minutes with commas.");return Number(v)})}
actions["task-new"]=({id})=>taskEdit({},id);
actions["task-edit"]=({id})=>taskEdit(get("tasks",id));
actions["task-toggle"]=async({id})=>{const t=get("tasks",id);await save("tasks",{...t,done:!t.done},t);await hooks.refresh();notify(t.done?"Task reopened":"Task completed")};
pages.tasks=()=>{
 const f=filters.tasks||{},ts=S.tasks.filter(t=>matches(f.q,t.title,evName(t.event))&&(!f.type||t.type===f.type)&&(!f.status||(f.status==="Complete")===t.done));
 const rank=new Map(S.priorities.map((p,i)=>[p.id,i]));ts.sort((a,b)=>(rank.get(a.id)??99999)-(rank.get(b.id)??99999));
 return header("Tasks & reminders","Open tasks are ordered by deadline proximity and importance.",btn("Add task","task-new","","btn primary","plus"))+filterbar("tasks",filterSelect("tasks","type",S.meta.types,"All types")+filterSelect("tasks","status",["Open","Complete"],"All tasks"))+panel("Task list",ts.map(taskRow).join("")||empty("No matching tasks"))+panel("Items to check",S.insights.map(i=>btn(evName(i.event)+" · "+i.text,"go","events/"+i.event,"entityrow","info")).join("")||empty("No issues found in the tracked requirements"));
};
export function notifications(){
 const rows=S.alerts.map(a=>`<div class="notice-row"><b>${esc(a.title)}</b><small>${esc(evName(a.event)+" · "+when(a.due))}</small><div class="buttons">${btn("Snooze 1h","alert-snooze",a.task,"btn mini","clock")}${btn("Dismiss","alert-dismiss",a.task,"btn mini")}${btn("Reschedule","task-edit",a.task,"textbtn")}</div></div>`).join("");
 modal("Notification center",(rows||empty("You're caught up","Due reminders will appear here."))+tip("Browser notifications run while the workspace is open. Enable email delivery in Settings for background reminders."));
}
actions.alerts=notifications;
for(const action of ["snooze","dismiss"])actions["alert-"+action]=async({id})=>{const t=get("tasks",id);await api("/api/tasks/"+id+"/"+action,"POST",{rev:t.rev,minutes:60});await hooks.refresh();notifications()};
export function adminRows(e){const rows=Object.entries(e.admin).filter(([,v])=>v.status!=="Not tracked");return rows.map(([key,v])=>`<div class="entityrow"><span class="grow"><strong>${esc(key)}</strong><small>${esc(v.reference||"")}</small></span>${badge(v.status)}</div>`).join("")||empty("No requirements tracked","Choose the college items that apply to this event.")}
actions["admin-edit"]=({id})=>{
 const e=get("events",id);
 modal("College requirements",tip(e.name)+[...new Set([...S.meta.admin,...S.settings.adminFields,...Object.keys(e.admin)])].map((k,i)=>`<div class="admin-edit" data-label="${esc(k)}"><b>${esc(k)}</b><select aria-label="${esc(k)} status" name="status${i}">${opt(S.meta.adminStates,e.admin[k]?.status||"Not tracked")}</select><input aria-label="${esc(k)} reference" placeholder="ID, round or note" value="${esc(e.admin[k]?.reference||"")}"></div>`).join(""),async f=>{
 const admin={};for(const row of f.querySelectorAll(".admin-edit")){const status=row.querySelector("select").value;if(status!=="Not tracked")admin[row.dataset.label]={status,reference:row.querySelector("input").value}}await save("events",{...e,admin},e);await finish("College requirements saved");
 },"Save requirements",true);
};
pages.college=()=>header("College approvals","Track logger IDs, On-Duty requests, proof and Activity Points.",btn("Draft a message","draft","","btn primary","mail"))+filterbar("college")+S.events.filter(e=>matches(filters.college?.q,e.name,e.organizer,...Object.keys(e.admin))).map(e=>panel(e.name,adminRows(e),btn("Manage","admin-edit",e.id,"textbtn","edit"))).join("")+(S.events.length?"":empty("Add a hackathon to track its approvals"));
actions.draft=({id})=>{
 if(!S.events.length)return modal("Draft a message",empty("Add an event first","The draft uses saved event details."));
 modal("Draft a college message",select("event","Hackathon",choices("events"),id)+select("kind","Request",S.meta.drafts),async f=>{const r=await api("/api/draft","POST",formvals(f));messageEditor({...r,event:f.elements.event.value});},"Prepare draft");
};
function messageEditor(m){
 modal("Review message draft",field("subject","Subject",m.subject,"text","required")+area("body","Message",m.body,'class="long-text" required')+btn("Copy draft","draft-copy","","btn","copy")+tip("Review the details and send the message from your email or messaging app.")+(m.id?removeBtn("messages",m.id):""),async f=>{await save("messages",{...m,...formvals(f)},m.id?m:null);await finish("Message draft saved")},"Save draft",true);
}
actions["message-open"]=({id})=>messageEditor(get("messages",id));
actions["draft-copy"]=()=>clipboard(document.querySelector('[name=subject]').value+"\n\n"+document.querySelector('[name=body]').value);
pages.calendar=()=>{
 const [y,m]=dateKey().split("-").map(Number),start=new Date(Date.UTC(y,m-1+calendarOffset,1)),first=(start.getUTCDay()+6)%7;
 const end=new Date(Date.UTC(start.getUTCFullYear(),start.getUTCMonth()+1,0)).getUTCDate(),cells=[];
 for(let i=0;i<Math.ceil((first+end)/7)*7;i++){
  const n=i-first+1;if(n<1||n>end){cells.push('<div class="calcell outside"></div>');continue}
  const day=new Date(Date.UTC(start.getUTCFullYear(),start.getUTCMonth(),n)).toISOString().slice(0,10);
  const marks=[...S.events.filter(e=>e.start&&e.start<=day&&(e.end||e.start)>=day).map(e=>[e.name,"go","events/"+e.id]),...S.tasks.filter(t=>!t.done&&dueDay(t.due)===day).map(t=>[t.title,"task-edit",t.id])];
  cells.push(`<div class="calcell ${day===dateKey()?"today":""}"><b>${n}</b>${marks.map(([l,a,id])=>btn(l,a,id,"cal-tag")).join("")}</div>`);
 }
 return header("Calendar","Event dates and task deadlines in "+S.settings.timezone+".",linkButton("Export calendar","/api/export/ics")+btn("Add task","task-new","","btn primary","plus"))+panel(start.toLocaleDateString("en-GB",{month:"long",year:"numeric",timeZone:"UTC"}),`<div class="calgrid">${["Mon","Tue","Wed","Thu","Fri","Sat","Sun"].map(x=>`<div class="weekday">${x}</div>`).join("")}${cells.join("")}</div>`,`<div class="buttons">${ib("Previous month","cal-move","-1","back")}${btn("Today","cal-move","0","btn mini")}${ib("Next month","cal-move","1","chevron")}</div>`);
};
actions["cal-move"]=({id})=>{calendarOffset=id==="0"?0:calendarOffset+Number(id);hooks.render()};
