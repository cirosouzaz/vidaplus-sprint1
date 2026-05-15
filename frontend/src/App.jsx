import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';

function App(){
  const [health,setHealth]=useState(null);
  useEffect(()=>{fetch(import.meta.env.VITE_API_URL + '/health').then(r=>r.json()).then(setHealth).catch(()=>setHealth({status:'offline'}));},[]);
  return <main className="shell">
    <h1>VidaPlus</h1>
    <p>Protótipo navegável da Sprint 1 para gestão de saúde pessoal.</p>
    <section className="cards">
      <button>Dashboard</button><button>Consultas</button><button>Medicamentos</button><button>Métricas</button><button>Exames</button><button>Análise IA</button>
    </section>
    <pre>Status API: {JSON.stringify(health,null,2)}</pre>
    <p className="note">Protótipo visual completo também disponível em <code>frontend/vidaplus-prototipo.html</code>.</p>
  </main>
}

createRoot(document.getElementById('root')).render(<App/>);
