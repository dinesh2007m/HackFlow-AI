import {S,actions,pages,filters,hooks,names,ic,esc,get,path,nav,btn,ib,empty,field,tip,formvals,initials,modal,close,notify,showError,api,matches,when} from "./ui.js";
import {orbitArt} from "./workspace.js";
import {resetPrivateViews} from "./records.js";
import "./forms.js";
const root=document.querySelector("#root");
const groups=[["Workspace",["dashboard","events","calendar","tasks","teams"]],["Student tools",["forms","docs","college","achievements","assistant"]]];
let signed=false,viewAuth="signup",lastRoute="",refreshing=null;
const warned=new Set();
const brand=()=>`<div class="brand"><img src="/static/mark.svg" alt="" width="33" height="33"><span>HackFlow <b>AI</b></span></div>`;
function auth(){
 signed=false;resetPrivateViews();Object.keys(S).forEach(k=>delete S[k]);Object.keys(filters).forEach(k=>delete filters[k]);warned.clear();lastRoute="";document.documentElement.dataset.theme="light";
 document.title="HackFlow AI · Student workspace";
 const signup=viewAuth==="signup";
 root.innerHTML=`<main class="auth" id="main"><section class="auth-content">${brand()}<div class="auth-inner"><h1>${signup?"Create your workspace":"Welcome back"}</h1><p>${signup?"Keep your hackathons, team details and college forms together.":"Sign in to your hackathon workspace."}</p><form id="auth-form">${signup?field("name","Your name","","text",'required maxlength="120" autocomplete="name"'):""}${field("email","Email address","","email",'required autocomplete="email"')}${field("password","Password","","password",signup?'required minlength="10" maxlength="200" placeholder="At least 10 characters" autocomplete="new-password"':'required autocomplete="current-password"')}<div id="auth-error" role="alert"></div><button class="btn primary full" type="submit">${signup?"Create account":"Sign in"} ${ic("arrow")}</button></form><div class="or"><span></span>or<span></span></div>${btn("Explore a demo workspace","demo","","btn full","compass")}<p class="auth-switch">${signup?"Already have an account?":"New to HackFlow?"} ${btn(signup?"Sign in":"Create account","auth-switch","","textbtn")}</p></div><small class="auth-foot">Use fictional data for demos. Each demo opens a fresh workspace.</small></section><section class="auth-art"><div class="auth-caption">${ic("calendar",20)} <span>Hackathon workspace</span></div>${orbitArt("2026-12-19")}<div class="auth-bottom"><span class="herolabel">FICTIONAL WORKSPACE PREVIEW</span><h2>Orbit Buildathon</h2><p>Team Meridian · Final presentation</p><div class="preview-check">${ic("check",16)} Team details saved</div><div class="preview-check">${ic("clock",16)} Submission reminder scheduled</div></div></section></main>`;
}
actions["auth-switch"]=()=>{viewAuth=viewAuth==="signup"?"login":"signup";auth()};
actions.demo=async()=>{const result=await api("/api/auth/demo","POST",{});S.csrf=result.csrf;await refresh();nav("dashboard")};
actions.logout=async()=>{await api("/api/auth/logout","POST",{});close();viewAuth="login";history.replaceState(null,"",location.pathname);auth()};
document.addEventListener("submit",async e=>{if(e.target.id!=="auth-form")return;e.preventDefault();const b=e.target.querySelector("button");b.disabled=true;try{const r=await api("/api/auth/"+(viewAuth==="signup"?"signup":"login"),"POST",formvals(e.target));S.csrf=r.csrf;await refresh();nav("dashboard")}catch(err){document.querySelector("#auth-error").textContent=err.message}finally{b.disabled=false}});
function render(){
 if(!signed)return;
 let [page,id]=path();if(!pages[page])page="dashboard";
 const theme=S.settings.theme,system=matchMedia("(prefers-color-scheme: dark)").matches;document.documentElement.dataset.theme=theme==="system"?(system?"dark":"light"):theme;
 const link=(p)=>`<a href="#${p}" class="navlink ${p===page?"current":""}" ${p===page?'aria-current="page"':""}>${ic(p,19)}<span>${esc(names[p])}</span>${p==="tasks"&&S.tasks.some(t=>!t.done)?`<em>${S.tasks.filter(t=>!t.done).length}</em>`:""}</a>`;
 root.innerHTML=`<div class="shell"><aside class="sidebar" aria-label="Main navigation"><a href="#dashboard" class="brandlink" aria-label="HackFlow overview">${brand()}</a><div class="workspace-label"><span class="ws-icon">${ic("layers",16)}</span><div><b>Student workspace</b><small>${S.isDemo?"Private demo":"Personal workspace"}</small></div></div><nav>${groups.map(([label,items])=>`<div class="navgroup"><small>${label}</small>${items.map(link).join("")}</div>`).join("")}</nav><div class="sidefoot">${link("settings")}<button data-act="profile" class="side-profile"><span class="avatar">${esc(initials(S.profile.name))}</span><span><b>${esc(S.profile.name||"My profile")}</b><small>Profile vault</small></span>${ic("chevron",14)}</button></div></aside><button class="nav-overlay" aria-label="Close navigation" data-act="menu"></button><div class="maincol"><header class="topbar"><div class="row">${ib("Open navigation","menu","","menu")}<span class="breadcrumb">Workspace <i>/</i> <b>${esc(names[page])}</b></span></div><div class="toptools"><button class="global-search" data-act="search">${ic("search",16)} Search workspace <kbd>⌘ / Ctrl K</kbd></button><button class="bellbtn" aria-label="Notifications" data-act="alerts">${ic("bell",20)}${S.alerts.length?'<i></i>':""}</button><button data-act="profile" class="profile-circle" aria-label="Open profile">${esc(initials(S.profile.name))}</button></div></header><main id="main" tabindex="-1"><div class="content">${pages[page](id)}</div></main></div></div>`;
 document.title=(id&&page==="events"?get("events",id)?.name||names[page]:names[page])+" · HackFlow AI";
 const route=page+"/"+(id||"");if(route!==lastRoute){window.scrollTo(0,0);lastRoute=route}
}
function desktopAlerts(){
 if(!("Notification" in window)||Notification.permission!=="granted")return;
 for(const a of S.alerts.slice(0,4)){const key=a.task+a.at;if(warned.has(key))continue;warned.add(key);try{new Notification(a.title,{body:when(a.due),tag:"hackflow-"+a.task,icon:"/static/mark.svg"})}catch{}}
}
async function refresh(){
 if(refreshing)return refreshing;
 refreshing=(async()=>{try{const st=await api("/api/state");Object.assign(S,st);signed=true;render();desktopAlerts()}
 catch(err){if(err.status===401){auth();return}throw err}finally{refreshing=null}})();return refreshing;
}
hooks.refresh=refresh;hooks.render=render;hooks.auth=auth;
actions.menu=()=>document.querySelector(".shell")?.classList.toggle("menu-open");
function search(){
 const groups=[["events","Hackathon",S.events],["task-edit","Task",S.tasks],["doc-view","Document",S.documents],["team","Team",S.teams],["attempt","Form",S.attempts]];
 modal("Search workspace",field("query","Search events, tasks, teams, forms and documents","","search",'id="global-query" autocomplete="off"')+'<div id="search-results"></div>');
 const inp=document.querySelector("#global-query"),box=document.querySelector("#search-results");
 const update=()=>{const q=inp.value.trim();box.innerHTML=groups.flatMap(([act,type,arr])=>arr.filter(v=>matches(q,v.name,v.title,v.tags,v.organizer)).slice(0,12).map(v=>`<button type="button" class="entityrow" data-act="search-hit" data-kind="${act}" data-id="${v.id}"><span class="grow"><b>${esc(v.name||v.title)}</b><small>${type}</small></span>${ic("chevron")}</button>`)).slice(0,30).join("")||empty("No matching records")};inp.addEventListener("input",update);update();inp.focus();
}
actions.search=search;
actions["search-hit"]=async({kind,id})=>{close();if(kind==="events")nav("events/"+id);else await actions[kind]({id})};
document.addEventListener("click",async e=>{const b=e.target.closest("[data-act]");if(!b)return;const fn=actions[b.dataset.act];if(!fn)return;e.preventDefault();if(b.dataset.busy)return;b.dataset.busy="1";try{await fn(b.dataset,b)}catch(err){showError(err)}finally{delete b.dataset.busy}});
function filterInput(e){
 const el=e.target,pg=el.dataset.filter;if(!pg)return;const key=el.dataset.key;filters[pg]={...filters[pg],[key]:el.value};
 const pos=el.type==="text"||el.type==="search"?el.selectionStart:null;render();const n=document.querySelector(`[data-filter="${pg}"][data-key="${key}"]`);n?.focus();if(pos!==null&&n)n.setSelectionRange(pos,pos);
}
document.addEventListener("input",e=>{if(e.target.tagName==="INPUT"&&e.target.type!=="date")filterInput(e)});
document.addEventListener("change",e=>{if(e.target.tagName==="SELECT"||e.target.type==="date")filterInput(e)});
window.addEventListener("hashchange",()=>{if(signed){close();render()}});
document.addEventListener("keydown",e=>{if(signed&&(e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==="k"){e.preventDefault();search()}});
setInterval(()=>{if(signed&&!document.querySelector("#modal").open){const a=document.activeElement;if(a&&/INPUT|SELECT|TEXTAREA/.test(a.tagName))return;refresh().catch(()=>{})}},60000);
window.addEventListener("offline",()=>notify("Connection lost. Keep your form open and save after reconnecting.",true));
window.addEventListener("online",()=>notify("Connection restored"));
refresh().catch(err=>{root.innerHTML=`<main class="loading"><h1>Workspace unavailable</h1><p>${esc(err.message)}</p><button class="btn" data-act="reload">Retry</button></main>`});
actions.reload=()=>location.reload();
