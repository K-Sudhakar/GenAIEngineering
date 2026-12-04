import React, {useEffect, useState} from "react";
import {createRoot} from "react-dom/client";
import "./style.css";

const labs = [
  {id:"resume", week:"01", name:"Resume & interview", placeholder:"Describe your skills, projects and experience..."},
  {id:"tasks", week:"02", name:"Student task manager", placeholder:"What would you like help prioritizing?"},
  {id:"helpdesk", week:"03", name:"Student helpdesk", placeholder:"Describe your student helpdesk request..."},
  {id:"rag", week:"04", name:"College knowledge", placeholder:"Ask a question about the sample college documents..."},
  {id:"agents", week:"05", name:"AI software team", placeholder:"Describe a software project for the team..."},
  {id:"capstone", week:"06", name:"Campus capstone", placeholder:"Ask the integrated campus assistant..."},
];
async function api(path, options={}) {
  const response = await fetch(path, {headers:{"Content-Type":"application/json"}, ...options});
  const body = await response.json();
  if (!response.ok) throw new Error(typeof body.detail === "string" ? body.detail : "The request could not be completed.");
  return body;
}
function display(value) {
  if (typeof value === "string") return <p className="answer">{value}</p>;
  if (Array.isArray(value)) return <div className="stack">{value.map((x,i)=><article className="result-card" key={i}>{display(x)}</article>)}</div>;
  if (value && typeof value === "object") return <dl>{Object.entries(value).map(([k,v])=><div key={k}><dt>{k.replaceAll("_"," ")}</dt><dd>{typeof v==="object" && v!==null ? display(v) : String(v)}</dd></div>)}</dl>;
  return <span>{String(value)}</span>;
}
function App(){
  const [lab,setLab]=useState(labs[0]); const [prompt,setPrompt]=useState(""); const [mode,setMode]=useState("demo");
  const [result,setResult]=useState(null); const [error,setError]=useState(""); const [busy,setBusy]=useState(false);
  const [tasks,setTasks]=useState([]); const [title,setTitle]=useState("");
  async function loadTasks(){ try {setTasks(await api("/api/tasks"));} catch(e){setError(e.message);} }
  useEffect(()=>{if(lab.id==="tasks") loadTasks();},[lab.id]);
  async function run(e){e.preventDefault();setError("");setResult(null);setBusy(true);
    try {setResult(await api("/api/labs/"+lab.id,{method:"POST",body:JSON.stringify({prompt,mode})}));} catch(e){setError(e.message);} finally {setBusy(false);}}
  async function addTask(e){e.preventDefault();setError("");try{await api("/api/tasks",{method:"POST",body:JSON.stringify({title})});setTitle("");await loadTasks();}catch(e){setError(e.message);}}
  async function changeTask(id,method){setError("");try{await api("/api/tasks/"+id,{method});await loadTasks();}catch(e){setError(e.message);}}
  function select(item){setLab(item);setPrompt("");setResult(null);setError("");}
  return <div className="shell"><aside><div className="brand"><span className="mark">G</span><div>GenAI <b>Engineering</b><small>6-week learning lab</small></div></div>
    <div className="navlabel">YOUR LEARNING PATH</div><nav>{labs.map(x=><button key={x.id} className={lab.id===x.id?"active":""} onClick={()=>select(x)}><span>{x.week}</span>{x.name}</button>)}</nav>
    <div className="aside-note"><strong>Learn by building.</strong><p>Explore practical AI patterns, one solution at a time.</p></div></aside>
    <main><header><div className="eyebrow">GENAI ENGINEERING / WEEK {lab.week}</div><h1>{lab.name}</h1><p>Experiment with the solution, inspect its output, and iterate on your ideas.</p></header>
    <div className="content"><section className="panel"><div className="panel-head"><div><h2>Try it out</h2><p>Choose a mode and provide your input.</p></div><span className="pill">WEEK {lab.week}</span></div>
    <form onSubmit={run}><label htmlFor="mode">Execution mode</label><select id="mode" value={mode} onChange={e=>setMode(e.target.value)}><option value="demo">Offline demo</option><option value="framework">Microsoft Agent Framework</option></select>
    <p className="hint">{mode==="demo"?"Runs locally with sample logic; no model is required.":"Requires a configured, running tool-capable model server."}</p>
    <label htmlFor="prompt">Your input</label><textarea id="prompt" rows="6" value={prompt} onChange={e=>setPrompt(e.target.value)} placeholder={lab.placeholder} required />
    <button className="primary" disabled={busy}>{busy?"Running…":"Run solution →"}</button></form>
    {lab.id==="tasks" && <div className="tasks"><h3>Your tasks</h3><form onSubmit={addTask} className="taskform"><input value={title} onChange={e=>setTitle(e.target.value)} placeholder="Add a task" required/><button>Add</button></form>
      {tasks.length===0?<p className="hint">No tasks yet. Add one to get started.</p>:tasks.map(t=><div className="task" key={t.id}><span className={t.done?"done":""}>{t.done?"✓ ":"○ "}{t.title}</span><div>{!t.done&&<button onClick={()=>changeTask(t.id,"PATCH")}>Complete</button>}<button onClick={()=>changeTask(t.id,"DELETE")}>Delete</button></div></div>)}</div>}
    </section><section className="panel output"><div className="panel-head"><div><h2>Output</h2><p>Results will appear here.</p></div><span className="dot"/></div>
      {error&&<div className="error" role="alert">{error}</div>}{busy&&<p className="hint">Processing your request…</p>}{result&&<><div className="mode">● {result.mode==="demo"?"Offline demo":"Agent framework"}</div>{display(result.result)}</>}
      {!result&&!busy&&!error&&<div className="empty"><div>✦</div><h3>Ready when you are</h3><p>Enter a prompt and run the solution to see the result.</p></div>}</section></div>
    <footer>Built for learning · Sample documents and simulated workflows</footer></main></div>
}
createRoot(document.getElementById("root")).render(<App/>);
