import express from "express";
import dotenv from "dotenv";

dotenv.config();

const app = express();
app.use(express.json());

app.post("/api/persona", async (req,res)=>{

  const {name,pan,mobile} = req.body;

  try {

    const r = await fetch("https://api.x.ai/v1/chat/completions",{
      method:"POST",
      headers:{
        "Content-Type":"application/json",
        "Authorization":`Bearer ${process.env.GROK_API_KEY}`
      },
      body:JSON.stringify({
        model:"grok-4-1-fast-non-reasoning",
        messages:[
          {
            role:"system",
            content:"You generate synthetic Indian borrower personas and must output ONLY valid JSON."
          },
          {
            role:"user",
            content:`Create a realistic Indian borrower persona.

Name: ${name}
PAN: ${pan}
Mobile: ${mobile}

Return JSON with fields:
segment,age,city,state,occupation,creditBand,incomeEstimate,riskScore,intentScore,productFit,behaviorTags,lifeStage,outreachWindow,bestChannel,nudge,keyInsight,confidenceScore,monthlyEMICapacity`
          }
        ],
        temperature:0.7
      })
    });

    const data = await r.json();

    console.log("GROK RAW:", JSON.stringify(data,null,2));

    const text = data?.choices?.[0]?.message?.content;

    if(!text){
      return res.json({error:"Empty response from Grok", raw:data});
    }

    const start = text.indexOf("{");
    const end = text.lastIndexOf("}");

    if(start === -1 || end === -1){
      return res.json({error:"JSON not found in response", raw:text});
    }

    const json = text.substring(start,end+1);

    res.json(JSON.parse(json));

  } catch(e){

    console.error(e);
    res.json({error:e.message});

  }

});

app.listen(3000,()=>{
  console.log("API running on http://localhost:3000");
});
