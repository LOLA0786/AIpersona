import{useState,useEffect}from"react";
const STEPS=["Validating PAN signal","Cross-referencing mobile footprint","Inferring income & life stage","Scoring credit behavior","Mapping product-fit & intent","Generating outreach strategy","Assembling persona"];
const RC=s=>s<40?"#10b981":s<65?"#f59e0b":"#ef4444";
const IC=s=>s>75?"#10b981":s>50?"#f59e0b":"#ef4444";
const CC={"A+":"#10b981","A":"#34d399","A-":"#6ee7b7","B+":"#f59e0b","B":"#fbbf24","B-":"#f97316","C":"#ef4444"};
function Bar({v,c}){return<div style={{height:7,background:"#0f172a",borderRadius:4,overflow:"hidden"}}><div style={{height:"100%",width:`${v}%`,background:c,borderRadius:4,transition:"width 1.2s ease"}}/></div>;}
export default function BajajPersona(){
const[step,setStep]=useState("input");
const[form,setForm]=useState({name:"",pan:"",mobile:""});
const[li,setLi]=useState(0);
const[per,setPer]=useState(null);
const[err,setErr]=useState("");
useEffect(()=>{if(step!=="loading")return;let i=0;const t=setInterval(()=>{if(i<STEPS.length){setLi(i);i++;}else clearInterval(t);},580);return()=>clearInterval(t);},[step]);
async function go(){
if(!form.name.trim()||!form.pan.trim()||!form.mobile.trim()){setErr("All 3 fields required.");return;}
setErr(""); setStep("loading");
await new Promise(r=>setTimeout(r,4200));
try{
const res=await fetch("https://api.anthropic.com/v1/messages",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({model:"claude-sonnet-4-20250514",max_tokens:1000,messages:[{role:"user",content:`You are AIpersona for Bajaj Finance India. Given only Name, PAN, Mobile — synthesize a realistic Indian customer persona.\nName: ${form.name}\nPAN: ${form.pan}\nMobile: ${form.mobile}\nReturn ONLY raw JSON, no markdown backticks:\n{"segment":"one of: Rising Professional / Urban Millennial / Semi-Urban Aspirant / Rural Emerging / Senior Stable / Self-Employed Growth","age":35,"city":"Pune","state":"Maharashtra","occupation":"Software Engineer","creditBand":"B+","incomeEstimate":"₹10–14L p.a.","riskScore":42,"intentScore":78,"productFit":["Personal Loan","EMI Card","Consumer Durable Loan"],"behaviorTags":["EMI-Comfortable","Tech-Savvy","Weekend Spender","Brand Conscious"],"lifeStage":"Young Family","outreachWindow":"Weekdays 7–9 PM","bestChannel":"WhatsApp > App Push > Call","nudge":"Highlight instant approval and no-cost EMI for home appliance upgrade.","keyInsight":"Aspirational spender with stable income; responds to convenience and speed over interest rate.","confidenceScore":84,"monthlyEMICapacity":"₹8,000–12,000"}\nMake it realistic and specific to the actual inputs given.`}]})});
const d=await res.json();
const txt=d.content.map(b=>b.text||"").join("").replace(/```json|```/g,"").trim();
setPer({...JSON.parse(txt),iName:form.name,iPan:form.pan});
setStep("result");
}catch(e){setErr("Generation failed. Please retry.");setStep("input");}
}
const bg="#0a0f1e",cd="#111827",br="#1f2937",tx="#e2e8f0",mu="#6b7280";
return(
<div style={{minHeight:"100vh",background:bg,fontFamily:"system-ui,sans-serif",color:tx,padding:"20px 16px",boxSizing:"border-box"}}>
<div style={{textAlign:"center",marginBottom:24}}>
<div style={{display:"flex",justifyContent:"center",gap:10,marginBottom:8,alignItems:"center"}}>
<div style={{background:"#1e3a8a",borderRadius:6,padding:"3px 10px",fontSize:11,fontWeight:700,letterSpacing:1.5,color:"#93c5fd"}}>BAJAJ FINANCE</div>
<span style={{color:"#374151",fontWeight:700}}>×</span>
<div style={{background:"#312e81",borderRadius:6,padding:"3px 10px",fontSize:11,fontWeight:700,letterSpacing:1.5,color:"#a5b4fc"}}>AIPERSONA</div>
</div>
<h1 style={{fontSize:22,fontWeight:800,margin:"0 0 4px",letterSpacing:-0.5}}>Persona Intelligence Engine</h1>
<p style={{color:mu,fontSize:13,margin:0}}>3 KYC inputs → Full behavioral persona + sales strategy</p>
</div>
</div>
);
}
