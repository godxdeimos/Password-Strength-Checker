"use strict";
const $=id=>document.getElementById(id);
const input=$("password"),analyze=$("analyze");
let blocklist=null,result=null,version=0,saving=false;
function reset(message="Enter a sample password."){
 result=null;analyze.disabled=saving;$("status").textContent=message;$("strength").textContent="—";delete $("strength").dataset.strength;$("score").textContent="0 / 100";$("meter").value=0;delete $("meter").dataset.strength;
 const details=$("details");details.replaceChildren();
 for(const label of ["Length","Common password","Predictable patterns","Character types"]){const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=label;dd.textContent="—";details.append(dt,dd);}
 const list=$("suggestions");list.replaceChildren();const empty=document.createElement("li");empty.textContent="Enter a sample password to begin.";list.append(empty);$("save-status").textContent="";
}
function evaluate(){
 version++;reset();if(!blocklist){$("status").textContent="Blocklist unavailable or loading. Try reloading.";return;}if(!input.value)return;
 try{result=analyzePassword(input.value,blocklist);}catch(error){$("status").textContent=error.message;return;}
 const r=result;$("details").replaceChildren();$("suggestions").replaceChildren();$("meter").dataset.strength=r.strength;$("status").textContent="Analysis complete · processed locally";$("strength").textContent=r.strength;$("strength").dataset.strength=r.strength;$("score").textContent=r.score+" / 100";$("meter").value=r.score;
 for(const [label,value] of [["Length",r.length+" characters"],["Common password",r.common?"Detected":"Not in educational list"],["Predictable patterns",r.patterns.join(", ")||"None detected"],["Character types",Object.entries(r.types).map(([k,v])=>k+": "+(v?"Yes":"No")).join(" · ")]]){const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=label;dd.textContent=value;$("details").append(dt,dd);}
 for(const suggestion of r.suggestions){const li=document.createElement("li");li.textContent=suggestion;$("suggestions").append(li);}analyze.disabled=saving;
}
input.addEventListener("input",evaluate);
$("clear").addEventListener("click",()=>{input.value="";input.type="password";$("toggle").textContent="Show";$("toggle").setAttribute("aria-pressed","false");evaluate();input.focus();});
$("toggle").addEventListener("click",()=>{const show=input.type==="password";input.type=show?"text":"password";$("toggle").textContent=show?"Hide":"Show";$("toggle").setAttribute("aria-pressed",String(show));});
$("generate").addEventListener("click",()=>{const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";input.value=Array.from(crypto.getRandomValues(new Uint8Array(24)),b=>alphabet[b&63]).join("");evaluate();});
async function analyzeAndSave(){
 if(saving)return;
 evaluate();
 if(!result)return;
 const current=version;
 const strength=result.strength;
 saving=true;analyze.disabled=true;
 $("save-status").textContent="Saving anonymous result…";
 try {
  const response=await fetch("/history",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({strength})});
  if(!response.ok)throw Error("History request failed");
  if(current===version)$("save-status").textContent="✓ Analysis saved to history.";
 } catch {
  if(current===version)$("save-status").textContent="Analysis complete, but history could not be confirmed. Check History before trying again.";
 } finally {
  saving=false;analyze.disabled=false;
 }
}
analyze.addEventListener("click",analyzeAndSave);
input.addEventListener("keydown",event=>{
 if(event.key==="Enter"){event.preventDefault();analyzeAndSave();}
});
fetch("/blocklist").then(response=>{if(!response.ok)throw Error();return response.text();}).then(text=>{blocklist=new Set(text.toLowerCase().split(/\r?\n/).filter(Boolean));evaluate();}).catch(()=>reset("Blocklist unavailable. Reload the page."));
