import fs from "fs";

const data = JSON.parse(fs.readFileSync("./test_dataset.json","utf8"));

async function run(){

  for(const user of data){

    try{

      const res = await fetch("http://localhost:3000/api/persona",{
        method:"POST",
        headers:{
          "Content-Type":"application/json"
        },
        body:JSON.stringify(user)
      });

      const result = await res.json();

      console.log("INPUT:",user);
      console.log("OUTPUT:",result);
      console.log("--------------------------------");

    }catch(e){

      console.log("FAILED:",user);

    }

  }

}

run();
