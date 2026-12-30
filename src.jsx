import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';
import {AudioLines, Link2, Download, LoaderCircle, ShieldCheck, Sparkles} from 'lucide-react';
import './style.css';

const API = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
const qualities = [64,128,192,256,320];

function App(){
  const [url,setUrl]=useState('');
  const [quality,setQuality]=useState(192);
  const [busy,setBusy]=useState(false);
  const [job,setJob]=useState(null);
  const [error,setError]=useState('');

  async function convert(e){
    e.preventDefault(); setError(''); setJob(null); setBusy(true);
    try{
      const r=await fetch(`${API}/api/convert`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url,bitrate:quality})});
      const data=await r.json();
      if(!r.ok) throw new Error(data.detail || 'تعذر بدء التحويل');
      setJob(data);
      const id=data.job_id;
      const poll=async()=>{
        const s=await fetch(`${API}/api/jobs/${id}`);
        const state=await s.json();
        setJob(state);
        if(state.status==='done'){setBusy(false);return;}
        if(state.status==='error'){setError(state.error || 'حدث خطأ أثناء التحويل');setBusy(false);return;}
        setTimeout(poll,1500);
      };
      setTimeout(poll,1000);
    }catch(err){setError(err.message || 'تعذر الاتصال بالخادم');setBusy(false);}
  }

  return <main className="page">
    <header><div className="logo"><AudioLines size={27}/></div><div><h1>Video to MP3</h1><p>حوّل الفيديو إلى صوت بجودة تختارها</p></div></header>
    <section className="panel">
      <div className="eyebrow"><Sparkles size={16}/> تحويل صوتي سريع</div>
      <h2>ضع رابط الفيديو هنا</h2>
      <p className="muted">روابط مباشرة والمواقع المدعومة من محرك التحميل، بحسب صلاحيات الموقع.</p>
      <form onSubmit={convert}>
        <label htmlFor="url">رابط الفيديو</label>
        <div className="urlbox"><Link2 size={20}/><input id="url" type="url" required placeholder="https://example.com/video" value={url} onChange={e=>setUrl(e.target.value)}/></div>
        <label>جودة الصوت</label>
        <div className="qualities">{qualities.map(q=><button type="button" key={q} onClick={()=>setQuality(q)} className={quality===q?'selected':''}>{q}<small>kbps</small></button>)}</div>
        <button className="primary" disabled={busy || !url.trim()}>{busy?<><LoaderCircle className="spin" size={19}/> جارٍ التحويل...</>:<><AudioLines size={19}/> تحويل إلى MP3</>}</button>
      </form>
      {error && <div className="error">{error}</div>}
      {job?.status==='processing' && <div className="status">يتم تجهيز الملف الصوتي…</div>}
      {job?.status==='done' && <a className="download" href={`${API}${job.download_url}`}><Download size={19}/> تحميل ملف MP3</a>}
    </section>
    <footer><ShieldCheck size={17}/> استخدم المحتوى الذي تملكه أو لديك إذن بتنزيله وتحويله.</footer>
  </main>
}
createRoot(document.getElementById('root')).render(<App/>);
