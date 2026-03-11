import fs from "fs";

const population = JSON.parse(
fs.readFileSync("./synthetic_population.json","utf8")
);

async function run(){

for(const p of population){

try{

const r = await fetch("http://localhost:3000/api/persona",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
name:p.name,
pan:p.pan,
mobile:p.mobile
})
});

const data = await r.json();

console.log({
input:p,
persona:data
});

}catch(e){

console.log("FAILED",p);

}

}

}

run();
