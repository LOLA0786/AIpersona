import { useState } from "react";

export default function App(){

  const [name,setName] = useState("");
  const [pan,setPan] = useState("");
  const [mobile,setMobile] = useState("");
  const [result,setResult] = useState(null);
  const [loading,setLoading] = useState(false);

  const generate = async () => {

    if(!name || !pan || !mobile){
      alert("All fields required");
      return;
    }

    setLoading(true);

    const res = await fetch("/api/persona",{
      method:"POST",
      headers:{
        "Content-Type":"application/json"
      },
      body:JSON.stringify({
        name,
        pan,
        mobile
      })
    });

    const data = await res.json();

    setResult(data);
    setLoading(false);
  };

  return (
    <div style={{fontFamily:"system-ui",padding:40}}>

      <h1>AI Persona Engine</h1>

      <div style={{marginBottom:10}}>
        <input
          placeholder="Full Name"
          value={name}
          onChange={e=>setName(e.target.value)}
        />
      </div>

      <div style={{marginBottom:10}}>
        <input
          placeholder="PAN"
          value={pan}
          onChange={e=>setPan(e.target.value)}
        />
      </div>

      <div style={{marginBottom:20}}>
        <input
          placeholder="Mobile"
          value={mobile}
          onChange={e=>setMobile(e.target.value)}
        />
      </div>

      <button onClick={generate}>
        Generate Persona
      </button>

      {loading && <p>Generating...</p>}

      {result && (
        <pre style={{
          marginTop:20,
          background:"#111",
          color:"#0f0",
          padding:20
        }}>
{JSON.stringify(result,null,2)}
        </pre>
      )}

    </div>
  );

}
