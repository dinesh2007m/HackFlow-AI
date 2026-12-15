import {S,actions,pages,filters,hooks,ic,esc,get,evName,nav,btn,ib,badge,empty,header,panel,opt,field,select,area,tick,tip,note,grid,choices,formvals,when,modal,close,notify,api,save,finish,safeLink,filterbar,matches,removeBtn,clipboard} from "./ui.js";
const qLabels={text:"Short text",long:"Paragraph",choice:"Multiple choice",dropdown:"Dropdown",checkbox:"Checkboxes",date:"Date",time:"Time",file:"File upload",manual:"Manual / unsupported"};
function questionEditor(q={}){
 return `<div class="question-edit"><div class="row spread"><strong>Question</strong>${ib("Remove question","row-remove","","close")}</div>${grid(field("qlabel","Question label",q.label||"","text","required")+select("qtype","Answer type",Object.entries(qLabels),q.type||"text")+field("qentry","Optional prefill ID",q.entry||"","text",'placeholder="entry.12345"')+field("qoptions","Options (separate with |)",(q.options||[]).join(" | ")))}${tick("qrequired","Required",q.required)}</div>`;
}
function collectQuestions(root){
 return [...root.querySelectorAll(".question-edit")].map(row=>{const val=k=>row.querySelector('[name='+k+']').value.trim();return {label:val("qlabel"),type:val("qtype"),entry:val("qentry"),options:val("qoptions").split("|").map(s=>s.trim()).filter(Boolean),required:row.querySelector("[name=qrequired]").checked}});
}
const companionHelp=()=>`<details><summary>Use the Chrome / Edge companion</summary><p>Open your browser’s Extensions page, enable Developer mode and load the <b>extension</b> folder from the download. Open the Google responder page, then choose <b>Inspect visible section</b> in the companion. Copy its questions and paste them below. Repeat for any section you actually visit.</p><p>After approving answers here, copy the answer packet and use <b>Fill visible section</b> in the companion. Review each field in Google. Files, custom widgets, sign-in and the final Submit button stay in your browser.</p></details>`;
function templateEditor(t={}){
 const isNew=!t.id;
 modal(isNew?"Add form template":"Edit form template",field("url","Google Forms responder URL",t.url||"","url",'placeholder="https://docs.google.com/forms/…/viewform"')+`<div class="buttons">${btn("Inspect accessible form","inspect","","btn mini","search")}</div>`+grid(field("name","Template name",t.name||"","text","required")+field("purpose","Purpose",t.purpose||"")+select("adminTarget","College item to track",[...S.meta.admin,...S.settings.adminFields],t.adminTarget??"Internal registration form","No college tracking"))+tick("practice","Local practice form (uses a private test receipt)",t.practice)+companionHelp()+
 `<details><summary>Paste a visible section from the companion</summary>${area("captured","Copied questions","")}${btn("Add captured questions","section-merge","","btn mini","plus")}</details><section class="formsection"><div class="row spread"><h3>Questions</h3>${btn("Add question","q-more","","textbtn","plus")}</div><div id="q-list">${(t.questions?.length?t.questions:[{}]).map(questionEditor).join("")}</div></section><details><summary>Optional independent verification</summary>${field("apiFormId","Editor / Forms API form ID",t.apiFormId||"")}${tip("For a form owner or authorized collaborator with Google Forms read access.")}</details>`+(!isNew?removeBtn("templates",t.id):""),async f=>{
 const v=formvals(f);await save("templates",{name:v.name,url:v.url,purpose:v.purpose,adminTarget:v.adminTarget,practice:f.practice.checked,apiFormId:v.apiFormId,questions:collectQuestions(f)},isNew?null:t);await finish("Form template saved");
 },"Save template",true);
}
actions.template=({id})=>templateEditor(get("templates",id)||{});
actions["q-more"]=()=>document.querySelector("#q-list").insertAdjacentHTML("beforeend",questionEditor());
function mergeCaptured(parsed,overwrite=false){
 const f=document.querySelector("#dialog-form"),qs=collectQuestions(f).filter(q=>q.label);
 if(!Array.isArray(parsed.questions)||!parsed.questions.length)throw new Error("The section contains no visible questions.");
 if(parsed.url&&!/^https:\/\/docs\.google\.com\/forms\/(?:u\/\d+\/)?d\/(?:e\/)?[\w-]+\/viewform(?:[?#].*)?$/.test(parsed.url))throw new Error("Use a capture from a Google Forms responder page.");
 if(f.url.value&&parsed.url&&!f.url.value.includes("forms.gle/")&&f.url.value.split(/[?#]/)[0].replace(/\/u\/\d+\//,"/").replace(/\/$/,"")!==parsed.url.split(/[?#]/)[0].replace(/\/u\/\d+\//,"/").replace(/\/$/,""))throw new Error("The open template and captured section use different forms.");
 if(parsed.url)f.url.value=parsed.url;if(!f.elements.name.value)f.elements.name.value=parsed.name||"";f.practice.checked=false;
 let merged=overwrite?[]:qs.slice();for(const q of parsed.questions){if(!merged.some(x=>x.label===q.label&&x.type===q.type))merged.push(q)}
 document.querySelector("#q-list").innerHTML=merged.map(questionEditor).join("");notify(merged.length+" questions ready for review");
}
actions.inspect=async()=>{const f=document.querySelector("#dialog-form");if(!f.url.value)throw new Error("Enter the Google responder link first.");const data=await api("/api/forms/inspect","POST",{url:f.url.value});mergeCaptured(data)};
actions["section-merge"]=()=>{const f=document.querySelector("#dialog-form");let data;try{data=JSON.parse(f.captured.value)}catch{throw new Error("Paste the JSON section copied from the companion.")}mergeCaptured(data);f.captured.value=""};
pages.forms=()=>{
 const q=filters.forms?.q||"",as=S.attempts.filter(a=>matches(q,a.name,a.status,evName(a.event))),ts=S.templates.filter(t=>matches(q,t.name,t.purpose));
 return header("Form assistant","Prepare a college form using your saved event, profile and team.",btn("Add template","template","","btn","plus")+btn("Prepare form","form-prepare","","btn primary","forms"))+filterbar("forms")+
 panel("Form submissions",as.map(a=>`<button class="entityrow" data-act="attempt" data-id="${a.id}"><span class="softicon">${ic("forms")}</span><span class="grow"><strong>${esc(a.name)}</strong><small>${esc(evName(a.event))}${a.practice?" · Practice":""}</small></span>${badge(a.status)}${ic("chevron",15)}</button>`).join("")||empty("No submissions yet","Choose an event and template to prepare your first draft."))+
 panel("Reusable templates",ts.map(t=>`<div class="entityrow"><span class="grow"><strong>${esc(t.name)}</strong><small>${esc(t.questions.length+" questions · "+(t.practice?"Local practice":t.purpose||"Google Forms"))}</small></span>${btn("Use template","use-template",t.id,"btn mini")}${ib("Edit template","template",t.id)}</div>`).join("")||empty("Add an internal form template","Inspect an accessible Google Form or import a visible section from your browser."))+
 panel("Browser companion",`<div class="pad">${companionHelp()}</div>`);
};
function start(event="",template=""){
 if(!S.events.length||!S.templates.length)return modal("Prepare a form",empty(!S.events.length?"Save an event first":"Add a template first","The assistant needs both a saved event and a form template.",btn(!S.events.length?"Add hackathon":"Add template",!S.events.length?"event-add":"template","","btn primary","plus")));
 const t=get("templates",template),names=t?S.events.filter(e=>(t.name+" "+t.purpose).toLowerCase().includes(e.name.toLowerCase())):[];
 const selected=event||(names.length===1?names[0].id:(S.events.length===1?S.events[0].id:""));
 modal("Prepare form answers",select("event","Hackathon",choices("events"),selected,"Select the matching event","required")+select("template","College form",choices("templates"),template||(S.templates.length===1?S.templates[0].id:""),"Select a form template","required")+tip("Answers use the selected event’s team roster and your current profile."),async f=>{
 const a=await api("/api/forms/prepare","POST",formvals(f));await hooks.refresh();await attempt(a.id);
 },"Match answers");
}
actions["form-prepare"]=({id})=>start(id);actions["use-template"]=({id})=>start("",id);
function inputAnswer(q,a){
 const v=a.value??"";
 if(q.type==="checkbox")return q.options.map(vv=>`<label class="tick"><input type="checkbox" data-av value="${esc(vv)}" ${Array.isArray(v)&&v.includes(vv)?"checked":""}>${esc(vv)}</label>`).join("")||tip("Complete this field in Google Forms.");
 if(["choice","dropdown"].includes(q.type))return `<select aria-label="${esc(q.label)}" data-av>${opt(q.options,v,"Select an option")}</select>`;
 if(q.type==="file")return a.suggestedDoc?`<p>Suggested file: <a href="/api/documents/${esc(a.suggestedDoc)}/file/${get("documents",a.suggestedDoc)?.version||1}">${esc(get("documents",a.suggestedDoc)?.name||"File")}</a></p>`:tip("Choose the file on the Google Forms upload screen.");
 if(q.type==="manual")return tip("Complete this question on the live form.");
 if(q.type==="long")return `<textarea aria-label="${esc(q.label)}" data-av rows="3">${esc(v)}</textarea>`;
 return `<input aria-label="${esc(q.label)}" data-av type="${["date","time"].includes(q.type)?q.type:"text"}" value="${esc(v)}">`;
}
function edited(a,f){
 const ans=JSON.parse(JSON.stringify(a.answers));
 for(const node of f.querySelectorAll(".answer-edit")){
  const q=a.questions.find(x=>x.id===node.dataset.q),values=[...node.querySelectorAll("[data-av]")];
  ans[q.id]={...ans[q.id],value:q.type==="checkbox"?values.filter(x=>x.checked).map(x=>x.value):values[0]?.value||"",manual:!!node.querySelector("[name=manual]")?.checked,source:node.querySelector("[name=mapping]")?.value||"",remember:!!node.querySelector("[name=remember]")?.checked};
 }
 return ans;
}
function preview(a){
 return a.questions.map(q=>{const x=a.answers[q.id];return `<div class="reviewrow"><b>${esc(q.label)}${q.required?" *":""}</b><span>${esc(x.manual?"Complete on Google Forms":(Array.isArray(x.value)?x.value.join(", "):x.value)||"No answer")}</span></div>`}).join("");
}
async function step(a,action,payload={}){
 const out=await api("/api/forms/"+a.id+"/"+action,"POST",{...payload,rev:a.rev});await hooks.refresh();return out;
}
async function attempt(id){
 const a=get("attempts",id);if(!a)throw new Error("Form draft unavailable.");
 const intro=`<div class="row spread"><b>${esc(evName(a.event))}</b>${badge(a.status)}</div>`+tip(a.practice?"Private practice form. Its receipt stays in this workspace.":"Google Forms · "+(get("templates",a.template)?.purpose||"College registration"));
 if(a.status==="Awaiting Approval"){
  return modal("Review before approval",intro+preview(a)+note(a.practice?"Approval sends these answers to the local practice form.":"Approval releases the reviewed answers for this form. Submit on Google and return with its confirmation.")+btn("Edit answers","attempt-edit",id,"btn","edit"),async()=>{await step(a,"approve",{approved:true});await attempt(id)},a.practice?"Approve practice submission":"Approve Google Forms handoff",true);
 }
 if(a.status==="Awaiting confirmation"){
  const pkt=await api("/api/forms/"+id+"/packet");
  return modal("Finish on Google Forms",intro+`<p>Open the form, review your answers, upload any required files and press Submit on Google.</p><div class="buttons">${safeLink(pkt.url,"Open reviewed form")}${btn("Copy approved answers","packet-copy",id,"btn","copy")}</div>`+companionHelp()+`<details><summary>Reviewed answers</summary>${preview(a)}</details>`+btn("Add next visible section","attempt-extend",id,"btn mini","plus")+
  `<h3>Record confirmation</h3>`+area("receipt","Paste confirmation from the browser companion")+select("document","Or select a saved confirmation file",S.documents.filter(d=>d.event===a.event&&d.version).map(d=>[d.id,d.name]),"","Choose a file")+tick("attest","I saw the successful submission and this file shows its confirmation.")+tip("If your confirmation file is new, add it in Document vault, then return to this handoff.")+btn("Record a provider error","attempt-fail",id,"textbtn"),async f=>{
   let receipt={};if(f.receipt.value.trim()){try{receipt=JSON.parse(f.receipt.value)}catch{throw new Error("Paste the confirmation JSON from the companion.")}}
   await step(a,"capture",{receipt,document:f.document.value,attest:f.attest.checked});await attempt(id);
  },"Record submission",true);
 }
 if(["Submitted","Verified"].includes(a.status)){
  return modal(a.status==="Verified"?"Verified submission":"Submission recorded",intro+note(a.evidence)+preview(a)+(a.status==="Submitted"&&!a.practice?`<details><summary>Independent verification with authorized owner access</summary>${tip("Use an access token with forms.body.readonly and forms.responses.readonly. The token is used for this check only.")}${field("responseId","Google response ID")}${field("token","Short-lived OAuth access token","","password",'autocomplete="off"')}</details>`:""),a.status==="Submitted"?async f=>{await step(a,"verify",{responseId:f.elements.responseId?.value||"",token:f.elements.token?.value||""});await attempt(id)}:null,a.practice?"Verify practice receipt":"Verify with Google",true);
 }
 await editAttempt(a,intro);
}
async function editAttempt(a,intro=""){
 const vals=await api("/api/forms/"+a.id+"/fields");
 const boxes=a.questions.map(q=>{const x=a.answers[q.id];return `<section class="answer-edit" data-q="${q.id}"><div class="row spread"><b>${esc(q.label)}${q.required?" *":""}</b>${badge(x.similarity?x.similarity+"% similarity":x.confidence||"Review")}</div>${inputAnswer(q,x)}<details><summary>Field mapping</summary>${select("mapping","Read answer from",Object.keys(vals).sort().map(k=>[k,k]),x.source,"Manual answer")}${tick("remember","Remember this mapping for future drafts")}</details>${a.practice?"":tick("manual","Complete this question on Google Forms",x.manual)}</section>`}).join("");
 modal("Prepare form answers",intro+(a.error?note(a.error):"")+tip("Check blank fields. Scores measure label similarity. Expand Field mapping to correct a match or remember one.")+boxes+btn("Save draft","attempt-save",a.id,"btn","forms"),async f=>{await step(a,"review",{answers:edited(a,f)});await attempt(a.id)},"Preview answers",true);
 const dlg=document.querySelector("#modal");dlg.querySelectorAll("[name=mapping]").forEach(sel=>sel.onchange=()=>{const q=sel.closest(".answer-edit");const v=vals[sel.value]||"";q.querySelectorAll("[data-av]").forEach(input=>{if(input.type==="checkbox")input.checked=v.split(",").map(x=>x.trim()).includes(input.value);else input.value=v})});
}
actions.attempt=({id})=>attempt(id);
actions["attempt-edit"]=({id})=>editAttempt(get("attempts",id));
actions["attempt-save"]=async({id})=>{const a=get("attempts",id);await step(a,"save",{answers:edited(a,document.querySelector("#dialog-form"))});close();notify("Draft saved")};
actions["packet-copy"]=async({id})=>{const r=await api("/api/forms/"+id+"/packet");await clipboard(JSON.stringify(r.packet))};
actions["attempt-fail"]=({id})=>{const a=get("attempts",id);modal("Record a submission error",area("error","Error shown by Google","","required")+tick("confirmedFailure","Google explicitly reported that submission failed."),async f=>{await step(a,"fail",{error:f.error.value,confirmedFailure:f.confirmedFailure.checked});await attempt(id)},"Record error")};
actions["attempt-extend"]=({id})=>{const a=get("attempts",id);modal("Add the next visible section",area("section","Paste the section inspected by the companion","","required")+tip("Your existing answers will be kept. Review the additional answers before continuing on the same form."),async f=>{let data;try{data=JSON.parse(f.section.value)}catch{throw new Error("Paste a valid section from the companion.")}await step(a,"extend",{section:data});await attempt(id)},"Match new questions")};
