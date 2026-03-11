import fs from "fs";

const segments = {
salaried_private:["Software Engineer","Sales Executive","Marketing Manager","HR Manager","Bank Employee"],
government:["Bank Clerk","Railway Employee","Government Teacher","Police Officer","PSU Engineer"],
self_employed:["Architect","Dentist","Chartered Accountant","Lawyer","Consultant"],
small_business:["Kirana Store Owner","Hardware Shop Owner","Medical Store Owner","Mobile Shop Owner","Textile Trader"],
gig:["Swiggy Driver","Uber Driver","Delivery Partner","Freelance Designer","Zomato Rider"],
tier2_sme:["Distributor","Wholesale Trader","Factory Owner","Transport Contractor","Logistics Operator"],
rural:["Dairy Farmer","Fertilizer Dealer","Tractor Contractor","Rice Mill Operator","Agri Trader"]
};

const cities=[
"Mumbai","Delhi","Bangalore","Hyderabad","Pune","Chennai",
"Indore","Surat","Lucknow","Jaipur","Nagpur","Coimbatore",
"Guntur","Hubli","Bareilly","Jalandhar","Ajmer","Kolhapur"
];

function rand(arr){
return arr[Math.floor(Math.random()*arr.length)];
}

function randomPAN(){
const letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const nums="0123456789";
let pan="";
for(let i=0;i<5;i++)pan+=letters[Math.floor(Math.random()*26)];
for(let i=0;i<4;i++)pan+=nums[Math.floor(Math.random()*10)];
pan+=letters[Math.floor(Math.random()*26)];
return pan;
}

function randomMobile(){
return "9"+Math.floor(100000000+Math.random()*900000000);
}

const segmentKeys=Object.keys(segments);

let personas=[];

for(let i=0;i<5000;i++){

const seg=rand(segmentKeys);
const job=rand(segments[seg]);

personas.push({
name:"Persona_"+i,
pan:randomPAN(),
mobile:randomMobile(),
segment:seg,
occupation:job,
city:rand(cities),
age:22+Math.floor(Math.random()*30),
income:20000+Math.floor(Math.random()*150000)
});

}

fs.writeFileSync(
"synthetic_population.json",
JSON.stringify(personas,null,2)
);

console.log("Generated 5000 synthetic personas");
