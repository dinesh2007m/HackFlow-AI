// Injected only into the active Google Forms responder tab after a user click.
function operateOnForm(action,packet) {
  const match=location.pathname.match(/^\/forms\/(?:u\/\d+\/)?(d\/(?:e\/)?[\w-]+)\/(viewform|formResponse)\/?$/);
  if(location.protocol!=="https:"||location.hostname!=="docs.google.com"||!match) return {error:"Open the expanded Google Forms responder link first."};
  const base="https://docs.google.com/forms/"+match[1]+"/viewform";
  const clean=s=>String(s||"").replace(/\s+/g," ").trim();
  const visible=el=>!!el.getClientRects().length&&getComputedStyle(el).visibility!=="hidden"&&!el.closest('[aria-hidden=true]');
  const rows=[...document.querySelectorAll('[role=listitem]')].filter(visible);
  if(action==="receipt"){
    const accepted=["Your response has been recorded.","Your response has been submitted."];
    const message=document.body.innerText.split("\n").map(clean).find(line=>accepted.includes(line));
    if(!packet||packet.form!==base||!packet.nonce||match[2]!=="formResponse"||!message||rows.some(r=>r.querySelector("input,textarea,[role=radio],[role=checkbox]")))
      return {error:"No matching standard confirmation was found. For a custom receipt, save its screenshot in the event vault."};
    return {nonce:packet.nonce,url:base.replace(/viewform$/,"formResponse"),message,at:new Date().toISOString()};
  }
  if(!rows.length)return {error:"Open a visible question section of the live form."};
  if(action==="fill"&&(packet?.form!==base||!Array.isArray(packet.answers)||!packet.nonce))return {error:"The approved packet must match this exact responder form."};
  const visibleQuestions=[];
  for(const root of rows){
    const heading=root.querySelector('[role=heading],legend,label');
    const label=clean(heading?.innerText).replace(/\s*\*+\s*$/,"").trim();
    if(!label)continue;
    const controls=[...root.querySelectorAll('input:not([type=hidden]),textarea,select,[role=checkbox],[role=radio],[role=listbox]')].filter(visible);
    const isFile=!!root.querySelector('input[type=file]')||/add file|upload file/i.test(root.innerText);
    if(!controls.length&&!isFile)continue;
    const control=controls.find(c=>c.matches('[role=listbox],select,textarea,input[type=date],input[type=time]'))||controls[0];
    const role=control?.getAttribute("role")||control?.type;
    let type=isFile?"file":({radio:"choice",checkbox:"checkbox",listbox:"dropdown","select-one":"dropdown",date:"date",time:"time",textarea:"long"})[role]||"text";
    if(!isFile&&((controls.length>1&&type==="text")||controls.some(c=>c.matches('input[type=password],input[autocomplete=one-time-code],input[type=submit],input[type=button]'))||/\b(password|otp|passcode|captcha|secret|signature)\b/i.test(label)))type="manual";
    const options=[...root.querySelectorAll('[role=option],[role=radio],[role=checkbox],option,input[type=radio],input[type=checkbox]')].map(el=>clean(el.getAttribute("aria-label")||el.dataset.value||el.labels?.[0]?.innerText||el.innerText||el.value)).filter(Boolean);
    const entry=[...root.querySelectorAll("[name]")].map(n=>n.name).find(n=>/^entry\.\d+$/.test(n))||"";
    visibleQuestions.push({root,control,data:{label,type,entry,required:!!root.querySelector('[required],[aria-required=true]')||heading.innerText.includes("*"),options:[...new Set(options)]}});
  }
  if(action==="inspect")return {url:base,name:clean(document.querySelector('[role=heading][aria-level="1"],h1')?.innerText||document.title),questions:visibleQuestions.map(q=>q.data)};
  const filled=[],manual=[];
  for(const {root,control,data} of visibleQuestions){
    const found=packet.answers.filter(a=>clean(a.label).toLowerCase()===data.label.toLowerCase()&&a.type===data.type);
    if(found.length!==1||visibleQuestions.filter(q=>q.data.label.toLowerCase()===data.label.toLowerCase()).length!==1||["manual","file"].includes(data.type)){manual.push(data.label);continue}
    const value=found[0].value;let ok=false;
    if(["text","long","date","time"].includes(data.type)&&control?.matches('input:not([disabled]):not([readonly]),textarea:not([disabled]):not([readonly])')){
      const setter=Object.getOwnPropertyDescriptor(control instanceof HTMLTextAreaElement?HTMLTextAreaElement.prototype:HTMLInputElement.prototype,"value").set;
      setter.call(control,String(value));control.dispatchEvent(new Event("input",{bubbles:true}));control.dispatchEvent(new Event("change",{bubbles:true}));ok=control.value===String(value);
    }else if(control?.matches("select")){
      const op=[...control.options].find(o=>clean(o.textContent)===clean(value));if(op){control.value=op.value;control.dispatchEvent(new Event("change",{bubbles:true}));ok=true}
    }else if(data.type==="dropdown"){
      control.click();const options=[...root.querySelectorAll('[role=option]')].filter(visible);
      const op=options.find(el=>clean(el.dataset.value||el.innerText)===clean(value));if(op){op.click();ok=true}else{control.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true}))}
    }else if(["choice","checkbox"].includes(data.type)){
      const els=[...root.querySelectorAll('[role=radio],[role=checkbox],input[type=radio],input[type=checkbox]')].filter(visible);
      const names=els.map(el=>clean(el.getAttribute("aria-label")||el.dataset.value||el.labels?.[0]?.innerText||el.innerText||el.value));
      const chosen=(Array.isArray(value)?value:[value]).map(clean);
      if(chosen.every(v=>names.includes(v))){
        els.forEach((el,i)=>{const wanted=chosen.includes(names[i]),isOn=el.checked===true||el.getAttribute("aria-checked")==="true";if(wanted!==isOn&&(wanted||data.type==="checkbox"))el.click()});ok=true;
      }
    }
    (ok?filled:manual).push(data.label);
  }
  return {form:base,filled,manual};
}
