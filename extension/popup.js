const statusEl=document.querySelector("#status"),result=document.querySelector("#result");
async function run(action){
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
 if(!tab?.id||!/^https:\/\/docs\.google\.com\/forms\//.test(tab.url||""))throw new Error("Open the expanded Google Forms responder link in this tab.");
 const storageKey="tab-"+tab.id;
 let packet={};
 if(action==="fill"){try{packet=JSON.parse(document.querySelector("#packet").value)}catch{throw new Error("Paste the approved answer packet from HackFlow.")}if(packet.hackflow!==1)throw new Error("Invalid answer packet.")}
 if(action==="receipt")packet=(await chrome.storage.session.get(storageKey))[storageKey]||{};
 const [{result:out}]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:operateOnForm,args:[action,packet]});
 if(out.error)throw new Error(out.error);
 if(action==="fill"){
   await chrome.storage.session.set({[storageKey]:{form:out.form,nonce:packet.nonce}});
   statusEl.textContent=out.filled.length+" filled. Review "+out.manual.length+" other question(s) and submit on Google when ready.";
   result.value="";document.querySelector("#packet").value="";
 }else{result.value=JSON.stringify(out,null,2);statusEl.textContent=action==="inspect"?out.questions.length+" visible question(s). Copy into the HackFlow template.":"Copy the confirmation into the open handoff."}
}
for(const action of ["inspect","fill","receipt"])document.getElementById(action).addEventListener("click",async e=>{const b=e.currentTarget;b.disabled=true;result.value="";try{await run(action)}catch(err){statusEl.textContent=err.message}finally{b.disabled=false}});
document.getElementById("copy").onclick=async()=>{if(!result.value){statusEl.textContent="Inspect a section or read a confirmation first.";return}try{await navigator.clipboard.writeText(result.value);statusEl.textContent="Copied."}catch{result.focus();result.select();statusEl.textContent="Press Ctrl+C or Cmd+C to copy."}};
