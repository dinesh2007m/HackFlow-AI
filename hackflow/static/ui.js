export const S={};
export const actions={};
export const pages={};
export const filters={};
export const hooks={render:()=>{},refresh:()=>{},auth:()=>{}};
const names={dashboard:"Overview",events:"My hackathons",calendar:"Calendar",teams:"Teams",forms:"Form assistant",tasks:"Tasks & reminders",
 docs:"Document vault",college:"College approvals",achievements:"Achievements",assistant:"AI assistant",settings:"Settings"};
export {names};
const paths={
 dashboard:'<rect x="3" y="3" width="7" height="7" rx="1.4"/><rect x="14" y="3" width="7" height="7" rx="1.4"/><rect x="3" y="14" width="7" height="7" rx="1.4"/><rect x="14" y="14" width="7" height="7" rx="1.4"/>',
 events:'<path d="m3 8 9-5 9 5-9 5zM3 12l9 5 9-5M3 16l9 5 9-5"/>',
 calendar:'<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4m10-4v4M3 10h18m-13 4h2m3 0h2"/>',
 teams:'<circle cx="9" cy="8" r="3"/><path d="M2 20v-2a6 6 0 0 1 12 0v2m1-15a3 3 0 0 1 0 6m2 3c3 0 5 2 5 5"/>',
 forms:'<path d="M14 3H5v18h14V8zM14 3v5h5m-11 5h7m-7 4h5"/>',
 tasks:'<rect x="3" y="3" width="18" height="18" rx="4"/><path d="m7 12 3 3 7-7"/>',
 docs:'<path d="M3 8V5h6l3 3h9v11a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/>',
 college:'<path d="m2 9 10-6 10 6zm2 11h16M6 11v6m6-6v6m6-6v6"/>',
 achievements:'<path d="M8 4h8v5a4 4 0 0 1-8 0zM8 6H4v2a4 4 0 0 0 4 4m8-6h4v2a4 4 0 0 1-4 4m-4 2v4m-4 2h8"/>',
 assistant:'<path d="m12 3 2.7 6.3L21 12l-6.3 2.7L12 21l-2.7-6.3L3 12l6.3-2.7zM20 2v4m-2-2h4"/>',
 settings:'<path d="M3 7h5m5 0h8M3 17h9m5 0h4"/><circle cx="10.5" cy="7" r="2.5"/><circle cx="14.5" cy="17" r="2.5"/>',
 search:'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',bell:'<path d="M5 16h14l-2-3V9a5 5 0 1 0-10 0v4zm5 3a2 2 0 0 0 4 0"/>',
 plus:'<path d="M12 5v14M5 12h14"/>',arrow:'<path d="M4 12h15m-6-6 6 6-6 6"/>',upRight:'<path d="M6 18 18 6M7 6h11v11"/>',
 chevron:'<path d="m9 5 7 7-7 7"/>',down:'<path d="m5 9 7 7 7-7"/>',clock:'<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
 bolt:'<path d="m13 2-9 12h7l-1 8L21 9h-8z"/>', check:'<path d="m4 12 5 5L20 6"/>',close:'<path d="m6 6 12 12M18 6 6 18"/>',
 flag:'<path d="M5 21V4c5-4 9 4 15 0v10c-6 4-10-4-15 0"/>', menu:'<path d="M3 6h18M3 12h18M3 18h18"/>',
 filter:'<path d="M3 6h18m-15 6h12m-9 6h6"/>',list:'<path d="M8 6h13M8 12h13M8 18h13M3 6h1m-1 6h1m-1 6h1"/>',
 board:'<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18m6-18v18"/>',table:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18m-12 0v11"/>',
 grid:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
 upload:'<path d="M12 16V3m-5 5 5-5 5 5M4 16v5h16v-5"/>',download:'<path d="M12 3v13m-5-5 5 5 5-5M4 17v4h16v-4"/>',
 link:'<path d="m9 15 6-6m-5-2 2-2a5 5 0 0 1 7 7l-2 2m-3 3-2 2a5 5 0 0 1-7-7l2-2"/>',
 copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V3H3v13h5"/>',
 edit:'<path d="m4 16 12-12 4 4L8 20l-5 1z"/>',trash:'<path d="M3 6h18M9 6V3h6v3m-10 0 1 15h12l1-15M10 9v8m4-8v8"/>',
 user:'<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',mail:'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>',
 shield:'<path d="m12 2 9 4v6c0 4-5 8-9 10-4-2-9-6-9-10V6z"/><path d="m8 12 3 3 5-6"/>',
 layers:'<path d="m12 3 9 5-9 5-9-5zm-9 9 9 5 9-5m-18 9 9 5"/>',
 compass:'<circle cx="12" cy="12" r="9"/><path d="m16 8-2 6-6 2 2-6z"/>',
 info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v1"/>',logout:'<path d="M9 3H4v18h5m5-14 5 5-5 5m-6-5h11"/>',back:'<path d="m14 5-7 7 7 7"/>',
 pin:'<path d="M19 10c0 5-7 12-7 12s-7-7-7-12a7 7 0 1 1 14 0z"/><circle cx="12" cy="9" r="2"/>',
 spark:'<path d="m12 2 2.2 7.8L22 12l-7.8 2.2L12 22l-2.2-7.8L2 12l7.8-2.2z"/>',target:'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>'
};
export const ic=(name,size=18)=>`<svg class="icon" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name]||paths.flag}</svg>`;
export const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
export const get=(kind,id)=>(S[kind]||[]).find(x=>x.id===id);
export const evName=id=>get("events",id)?.name||"Workspace";
export function path(){return (location.hash.slice(1)||"dashboard").split("/").map(x=>{try{return decodeURIComponent(x)}catch{return ""}})}
export function nav(to){if(location.hash==="#"+to)hooks.render();else location.hash=to;}
export function btn(label,action,id="",cls="btn",icon="",extra=""){
 return `<button type="button" class="${cls}" data-act="${esc(action)}" data-id="${esc(id)}" ${extra}>${icon?ic(icon):""}${esc(label)}</button>`;
}
export function ib(label,action,id="",icon="edit"){return btn("",action,id,"icon-btn",icon,`aria-label="${esc(label)}" title="${esc(label)}"`)}
export const badge=(label)=>`<span class="badge b-${esc(String(label||"").toLowerCase().replace(/[^a-z0-9]+/g,"-"))}">${esc(label)}</span>`;
export const empty=(title,desc="",action="")=>`<div class="empty">${ic("compass",26)}<strong>${esc(title)}</strong>${desc?`<p>${esc(desc)}</p>`:""}${action}</div>`;
export const header=(title,sub="",buttons="")=>`<header class="pagehead"><div><h1>${esc(title)}</h1>${sub?`<p>${esc(sub)}</p>`:""}</div><div class="buttons">${buttons}</div></header>`;
export const panel=(title,content,tools="")=>`<section class="panel"><div class="panelhead"><h2>${esc(title)}</h2>${tools}</div>${content}</section>`;
export const opt=(list,selected="",blank=null)=>(blank===null?"":`<option value="">${esc(blank)}</option>`)+list.map(x=>{let [v,l]=Array.isArray(x)?x:[x,x];return `<option value="${esc(v)}" ${String(v)===String(selected)?"selected":""}>${esc(l)}</option>`}).join("");
export const field=(name,label,value="",type="text",attrs="")=>`<label class="field"><span>${esc(label)}</span><input name="${esc(name)}" type="${type}" value="${esc(value)}" ${attrs}></label>`;
export const select=(name,label,list,value="",blank=null,attrs="")=>`<label class="field"><span>${esc(label)}</span><select aria-label="${esc(label)}" name="${esc(name)}" ${attrs}>${opt(list,value,blank)}</select></label>`;
export const area=(name,label,value="",attrs="")=>`<label class="field wide"><span>${esc(label)}</span><textarea name="${esc(name)}" rows="3" ${attrs}>${esc(value)}</textarea></label>`;
export const tick=(name,label,on=false)=>`<label class="tick"><input name="${esc(name)}" type="checkbox" ${on?"checked":""}>${esc(label)}</label>`;
export const tip=t=>`<p class="hint">${esc(t)}</p>`;
export const note=t=>`<div class="notice">${ic("info",17)}<span>${esc(t)}</span></div>`;
export const grid=content=>`<div class="fieldgrid">${content}</div>`;
export const choices=(kind,prop="name")=>(S[kind]||[]).map(x=>[x.id,x[prop]]);
export const formvals=f=>Object.fromEntries(new FormData(f));
export function safeLink(url,label){try{const u=new URL(url);if(!["https:","http:"].includes(u.protocol))return "";return `<a class="textlink" href="${esc(u.href)}" target="_blank" rel="noopener noreferrer">${esc(label)} ${ic("upRight",14)}</a>`}catch{return ""}}
export function fmt(v,options={}){
 if(!v)return "Unscheduled";const dateOnly=v.length===10;
 const d=new Date(dateOnly?v+"T12:00:00Z":v);
 return Number.isNaN(+d)?String(v):new Intl.DateTimeFormat("en-GB",{timeZone:dateOnly?"UTC":S.settings?.timezone||"Asia/Kolkata",day:"numeric",month:"short",...options}).format(d);
}
export function when(v){return v?.length>10?fmt(v,{hour:"numeric",minute:"2-digit",hour12:true}):fmt(v)}
export function dateKey(v=new Date()){
 const date=typeof v==="string"?new Date(v):v;
 const parts=new Intl.DateTimeFormat("en-GB",{timeZone:S.settings?.timezone||"Asia/Kolkata",year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(date);
 const pick=type=>parts.find(part=>part.type===type).value;
 return [pick("year"),pick("month"),pick("day")].join("-");
}
export const dueDay=v=>v?.length===10?v:v?dateKey(v):"";
export function localInput(v){if(!v||v.length===10)return v||"";return dueDay(v)+"T"+new Intl.DateTimeFormat("en-GB",{timeZone:S.settings.timezone,hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).format(new Date(v))}
export function relative(v){if(!v)return "No date";const delta=Math.round((Date.parse(dueDay(v))-Date.parse(dateKey()))/86400000);return delta===0?"Today":delta===1?"Tomorrow":delta<0?Math.abs(delta)+"d overdue":"In "+delta+" days";}
export const initials=s=>(s||"You").trim().split(/\s+/).slice(0,2).map(x=>x[0]).join("").toUpperCase();
export const emblem=(name,i=0)=>`<span class="emblem tone${Math.abs(i)%5}">${ic(["compass","bolt","layers","spark","target"][Math.abs(i)%5],22)}</span>`;
export const idTone=id=>[...String(id)].reduce((n,c)=>n+c.charCodeAt(0),0)%5;
const dialog=document.querySelector("#modal");
let onSave=null;
export function modal(title,body,save=null,label="Save",wide=false){
 onSave=save;dialog.className=wide?"large":"";
 dialog.innerHTML=`<form id="dialog-form"><header class="modalhead"><h2 id="modal-title">${esc(title)}</h2>${ib("Close dialog","close","","close")}</header><div class="modalbody">${body}</div><div class="form-error" role="alert" hidden></div>${save?`<footer><button type="button" class="btn" data-act="close">Cancel</button><button class="btn primary" type="submit">${esc(label)}</button></footer>`:""}</form>`;
 if(!dialog.open)dialog.showModal();dialog.querySelector(".modalbody").scrollTop=0;
}
export function close(){if(dialog.open)dialog.close();onSave=null;}
actions.close=close;
export function notify(msg,error=false){const el=document.querySelector("#toast");el.textContent=msg;el.className=error?"show error":"show";clearTimeout(notify.timer);notify.timer=setTimeout(()=>el.className="",4500);}
export function showError(err){const msg=err.message||String(err);if(dialog.open){const box=dialog.querySelector(".form-error");box.hidden=false;box.textContent=msg;}else notify(msg,true)}
document.addEventListener("submit",async e=>{if(e.target.id!=="dialog-form")return;e.preventDefault();if(!onSave)return;
 const button=e.target.querySelector("button[type=submit]");if(button?.disabled)return;if(button)button.disabled=true;
 try{await onSave(e.target)}catch(err){showError(err)}finally{if(button?.isConnected)button.disabled=false}});
dialog.addEventListener("click",e=>{if(e.target===dialog){const b=dialog.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)close()}});
export async function api(url,method="GET",data=null,as="json"){
 const head={"X-Hackflow":"1"};if(S.csrf)head["X-CSRF"]=S.csrf;
 const opts={method,headers:head,credentials:"same-origin"};
 if(data!==null){if(data instanceof FormData)opts.body=data;else{head["Content-Type"]="application/json";opts.body=JSON.stringify(data)}}
 const res=await fetch(url,opts);
 if(!res.ok){let m="Request failed ("+res.status+").";try{const r=await res.json();m=typeof r.detail==="string"?r.detail:m}catch{}throw Object.assign(new Error(m),{status:res.status})}
 return as==="blob"?res.blob():as==="text"?res.text():res.json();
}
export const save=(kind,data,old=null)=>api("/api/records/"+kind+(old?"/"+old.id:""),old?"PUT":"POST",old?{...data,rev:old.rev}:data);
export async function finish(message="Saved"){await hooks.refresh();close();notify(message)}
export function confirmAction(title,text,label,work){modal(title,note(text),async()=>{await work()},label)}
export async function clipboard(value){try{await navigator.clipboard.writeText(value);notify("Copied to clipboard")}catch{modal("Copy text",area("copy","Select and copy",value,"readonly"))}}
export function download(blob,name){const u=URL.createObjectURL(blob),a=document.createElement("a");a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),3000)}
export const linkButton=(label,href,icon="download")=>`<a class="btn" href="${esc(href)}">${ic(icon)}${esc(label)}</a>`;
actions.go=({id})=>nav(id);
actions.remove=({id,kind})=>{const o=get(kind,id);confirmAction("Delete "+(o.name||o.title)+"?","This removes the selected record from your workspace.","Delete record",async()=>{await api("/api/records/"+kind+"/"+id+"?rev="+o.rev,"DELETE");await finish("Record deleted");if(kind==="events")nav("events")})};
export const removeBtn=(kind,id)=>btn("Delete","remove",id,"btn danger","trash",`data-kind="${esc(kind)}"`);
export function filterbar(page,extra=""){return `<div class="filters"><label class="searchbox">${ic("search")}<input data-filter="${page}" data-key="q" placeholder="Search ${esc(names[page]?.toLowerCase()||"records")}…" aria-label="Search ${esc(names[page]||"records")}" value="${esc(filters[page]?.q||"")}"></label>${extra}</div>`}
export function filterSelect(page,key,list,blank){return `<select aria-label="${esc(blank)}" data-filter="${page}" data-key="${key}">${opt(list,filters[page]?.[key]||"",blank)}</select>`}
export const matches=(query,...vals)=>!query||vals.some(v=>String(v||"").toLowerCase().includes(query.toLowerCase()));
