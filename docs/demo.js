/* Catalog Parity browser companion — MIT. Runs locally; no network requests. */
(function () {
  "use strict";
  const MAX_CHARS = 2_000_000;
  const MAX_DEPTH = 100;
  const STYLES = ["auto", "brace", "double-brace", "printf", "none"];
  const own = (o,k) => Object.prototype.hasOwnProperty.call(o,k);
  const kind = v => v === null ? "null" : Array.isArray(v) ? "array" : typeof v;
  const pointer = path => path.length ? "/" + path.map(k => String(k).replace(/~/g,"~0").replace(/\//g,"~1")).join("/") : "";
  const compareText = (a,b) => {
    const x = Array.from(a), y = Array.from(b);
    for(let i=0;i<Math.min(x.length,y.length);i++){const n=x[i].codePointAt(0)-y[i].codePointAt(0); if(n) return n;}
    return x.length-y.length;
  };
  const sorted = values => Array.from(values).sort(compareText);

  function parseCatalog(input) {
    if (input.length > MAX_CHARS) throw new Error("Catalog is larger than the browser demo's 2 million character limit.");
    const text = input.replace(/^\uFEFF/,"");
    const object = JSON.parse(text);
    if (kind(object) !== "object") throw new Error("Catalog root must be a JSON object.");
    // JSON.parse accepts duplicate object keys. Scan the already-validated JSON
    // syntax to catch duplicate decoded keys at every object level.
    let i = 0;
    function ws() { while (i < text.length && /[ \t\r\n]/.test(text[i])) i++; }
    function string() {
      const start = i++;
      while (i < text.length) {
        if (text[i] === "\\") { i += 2; continue; }
        if (text[i++] === '"') break;
      }
      return JSON.parse(text.slice(start,i));
    }
    function value(depth) {
      if (depth > MAX_DEPTH) throw new Error("Catalog exceeds the browser demo's nesting limit.");
      ws();
      if (text[i] === "{") {
        i++; ws(); if(text[i]==="}") { i++; return; }
        const keys = new Set();
        while (i < text.length) {
          ws(); const key = string();
          if(keys.has(key)) throw new Error("Duplicate JSON key: " + JSON.stringify(key));
          keys.add(key);
          ws(); i++; value(depth+1); ws();
          if(text[i++]==="}") break;
        }
      } else if (text[i] === "[") {
        i++; ws(); if(text[i]==="]") { i++; return; }
        while(i<text.length){value(depth+1); ws(); if(text[i++]==="]") break;}
      } else if(text[i]==='"') string();
      else while(i<text.length && !/[,\]} \t\r\n]/.test(text[i])) i++;
    }
    value(0);
    return object;
  }

  function tokens(text, style) {
    const found = new Map();
    const add = k => found.set(k,(found.get(k)||0)+1);
    if (style==="brace"||style==="auto")
      for(const m of text.matchAll(/(?<!\{)\{\s*([A-Za-z_][\p{L}\p{N}_.-]*|\p{Nd}+)\s*\}(?!\})/gu)) add("brace:"+m[1]);
    if (style==="double-brace"||style==="auto")
      for(const m of text.matchAll(/(?<!\{)\{\{\s*([A-Za-z_][\p{L}\p{N}_.-]*)\s*\}\}(?!\})/gu)) add("double-brace:"+m[1]);
    if (style==="printf"||style==="auto") {
      let implicit=0;
      for (const m of text.matchAll(/%%|%(?:(\d+)\$|\(([A-Za-z_][\p{L}\p{N}_.-]*)\))?[-+#0]*\d*(?:\.\d+)?([diouxXfFeEgGaAcsp])/gu)) {
        if(m[0]==="%%") continue;
        add("printf:"+(m[2]||m[1]||String(++implicit))+":"+m[3]);
      }
    }
    return found;
  }
  function difference(a,b) {
    const delta=(left,right)=>sorted(left.keys()).filter(k=>left.get(k)>(right.get(k)||0)).map(k=>k+" × "+(left.get(k)-(right.get(k)||0))).join(", ");
    const missing=delta(a,b), extra=delta(b,a);
    return [missing&&"missing "+missing,extra&&"unexpected "+extra].filter(Boolean).join("; ");
  }
  function compare(reference,target,options={}) {
    const {style="auto",allow_missing=false,allow_extra=false,allow_empty=false}=options;
    if(!STYLES.includes(style)) throw new Error("Unknown placeholder style.");
    if(kind(reference)!=="object"||kind(target)!=="object") throw new Error("Catalog roots must be JSON objects.");
    const findings=[];
    const add=(code,path,message)=>findings.push({code,path:pointer(path),message});
    function visit(a,b,path,depth) {
      if(depth>MAX_DEPTH) throw new Error("Catalog exceeds nesting limit.");
      const left=kind(a),right=kind(b);
      if(left!==right){add("TYPE_MISMATCH",path,"Expected "+left+", got "+right);return;}
      if(left==="object") {
        const ak=Object.keys(a),bk=Object.keys(b);
        if(!allow_missing)for(const k of ak)if(!own(b,k))add("MISSING_KEY",[...path,k],"Key is missing in target");
        if(!allow_extra)for(const k of bk)if(!own(a,k))add("EXTRA_KEY",[...path,k],"Key does not exist in reference");
        for(const k of ak)if(own(b,k))visit(a[k],b[k],[...path,k],depth+1);
      } else if(left==="array") {
        if(a.length!==b.length)add("ARRAY_LENGTH",path,"Expected "+a.length+" items, got "+b.length);
        for(let i=0;i<Math.min(a.length,b.length);i++)visit(a[i],b[i],[...path,i],depth+1);
      } else if(left==="string") {
        if(a.trim()&&!b.trim()&&!allow_empty)add("EMPTY_TRANSLATION",path,"Nonempty reference has a blank translation");
        const message=difference(tokens(a,style),tokens(b,style));
        if(message)add("PLACEHOLDER_MISMATCH",path,message);
      }
    }
    visit(reference,target,[],0);
    return findings.sort((a,b)=>compareText(a.path,b.path)||compareText(a.code,b.code));
  }
  const engine={parseCatalog,compare,tokens};
  if(typeof module!=="undefined"&&module.exports)module.exports=engine;
  if(typeof document==="undefined")return;
  const $=id=>document.getElementById(id);
  const english={welcome:"Hello, {name}!",checkout:{title:"Your cart",items:"{{count}} items",total:"Total: %s"},settings:{language:"Language",notifications:"Notifications"},actions:["Save","Cancel"]};
  const broken={welcome:"Merhaba!",checkout:{title:"Sepetiniz",items:"{{count}} ürün",total:"Toplam: %d"},settings:{language:"",notifications:true},actions:["Kaydet"],debug:"Test"};
  const correct={welcome:"Merhaba, {name}!",checkout:{title:"Sepetiniz",items:"{{count}} ürün",total:"Toplam: %s"},settings:{language:"Dil",notifications:"Bildirimler"},actions:["Kaydet","İptal"]};
  let last=null,dirty=false;
  const codeLabels={MISSING_KEY:"Missing key",EXTRA_KEY:"Extra key",TYPE_MISMATCH:"Type mismatch",ARRAY_LENGTH:"Array length",EMPTY_TRANSLATION:"Empty translation",PLACEHOLDER_MISMATCH:"Placeholder mismatch"};
  const sample=(target)=> {
    $("reference").value=JSON.stringify(english,null,2);
    $("target").value=JSON.stringify(target,null,2);
    $("style").value="auto";
    for(const id of ["allow-missing","allow-extra","allow-empty"])$(id).checked=false;
    run();
  };
  function make(tag,txt,cls) {
    const el=document.createElement(tag); if(txt!==undefined)el.textContent=txt;if(cls)el.className=cls;return el;
  }
  function setState(state,message) {
    $("status").textContent=message;
    $("verdict").className="verdict "+state;
  }
  function markDirty() {
    dirty=true; last=null; $("download").disabled=true;
    setState("pending","Edited · run again");
    $("results").replaceChildren(make("p","Run the check to refresh your results.","empty"));
    $("count").textContent="—"; $("types").textContent="—";
  }
  function run() {
    dirty=false; last=null; $("download").disabled=true;
    const options={style:$("style").value,allow_missing:$("allow-missing").checked,allow_extra:$("allow-extra").checked,allow_empty:$("allow-empty").checked};
    let a,b;
    try {a=parseCatalog($("reference").value);}catch(error){renderError("Reference",error);return;}
    try {b=parseCatalog($("target").value);}catch(error){renderError("Target",error);return;}
    try {
      const findings=compare(a,b,options);
      last={schema_version:1,checked:1,finding_count:findings.length,catalogs:[{file:"target.json",findings}],errors:[]};
      $("count").textContent=String(findings.length);
      $("types").textContent=String(new Set(findings.map(f=>f.code)).size);
      $("results").replaceChildren();
      if(!findings.length) {
        setState("pass","Catalogs match");
        $("results").append(make("p","No findings with the selected checks.","empty success"));
      } else {
        setState("fail",findings.length+" finding"+(findings.length===1?"":"s")+" found");
        const list=document.createElement("ol");list.className="finding-list";
        for(const finding of findings.slice(0,200)){
          const row=make("li"); const meta=make("div",undefined,"finding-meta");
          meta.append(make("span",codeLabels[finding.code]||finding.code,"tag"),make("code",finding.path||"(root)","path"));
          row.append(meta,make("p",finding.message));list.append(row);
        }
        $("results").append(list);
        if(findings.length>200)$("results").append(make("p","Showing the first 200 findings. Download JSON for the complete report.","empty"));
      }
      $("download").disabled=false;
    }catch(error){renderError("Comparison",error);}
  }
  function renderError(name,error) {
    last=null; $("count").textContent="—";$("types").textContent="—";
    $("results").replaceChildren(make("p",name+": "+error.message,"empty error"));
    setState("fail","Invalid input");
  }
  $("run").addEventListener("click",run);
  $("broken").addEventListener("click",()=>sample(broken));
  $("correct").addEventListener("click",()=>sample(correct));
  $("clear").addEventListener("click",()=>{$("reference").value="";$("target").value="";markDirty();$("reference").focus();});
  for(const id of ["reference","target","style","allow-missing","allow-extra","allow-empty"])$(id).addEventListener("input",markDirty);
  for(const id of ["reference","target"]){
    $(id+"-file").addEventListener("change",async e=>{
      const f=e.target.files[0];if(!f)return;
      if(f.size>8_000_000){renderError(id,new Error("File exceeds the demo limit."));e.target.value="";return;}
      try {$(id).value=await f.text();markDirty();}catch(err){renderError(id,err);}
      e.target.value="";
    });
  }
  $("download").addEventListener("click",()=> {
    if(!last||dirty)return;
    const url=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)+"\n"],{type:"application/json"}));
    const a=document.createElement("a");a.href=url;a.download="catalog-parity-report.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  $("copy").addEventListener("click",async()=>{
    try{await navigator.clipboard.writeText("pip install catalog-parity");$("copy").textContent="Copied";setTimeout(()=>$("copy").textContent="Copy",1500);}
    catch{$("copy").textContent="Select command";}
  });
  document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key==="Enter"){e.preventDefault();run();}});
  sample(broken);
})();
