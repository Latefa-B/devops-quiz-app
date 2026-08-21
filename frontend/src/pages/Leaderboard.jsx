import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { leaderboardAPI } from '../api/client';

const TABS = [
  { id: null,        label: 'Overall'  },
  { id: 'kubernetes', label: 'K8s'      },
  { id: 'aws',        label: 'AWS'      },
  { id: 'terraform',  label: 'Terraform' },
  { id: 'docker',     label: 'Docker'   },
  { id: 'cicd',       label: 'CI/CD'    },
];

export default function Leaderboard({ user }) {
  const [category, setCategory] = useState(null);
  const [rows, setRows]         = useState([]);

  useEffect(() => {
    leaderboardAPI.get(category).then(r => setRows(r.data.leaderboard));
  }, [category]);

  return (
    <div>
      <nav className="nav">
        <span className="nav-brand">🎯 DevOps Quiz</span>
        <div className="nav-links"><Link to="/home">Home</Link><Link to="/progress">My Progress</Link></div>
        <span className="nav-user">@{user.username}</span>
      </nav>
      <div className="page">
        <h2 style={{fontSize:'1.6rem',fontWeight:'700',marginBottom:'1.5rem'}}>🏆 Leaderboard</h2>

        <div style={{display:'flex',gap:'6px',marginBottom:'1.5rem',flexWrap:'wrap'}}>
          {TABS.map(t => (
            <button key={String(t.id)} onClick={() => setCategory(t.id)}
                    className={`btn ${category===t.id?'btn-gold':'btn-ghost'}`}
                    style={{padding:'6px 14px'}}>{t.label}</button>
          ))}
        </div>

        <div className="card">
          {rows.map((r, i) => (
            <div key={r.username} style={{display:'flex',alignItems:'center',padding:'12px 0',
                                          borderBottom:i < rows.length-1?'1px solid rgba(255,255,255,0.06)':'none'}}>
              <span style={{width:'32px',fontWeight:'700',fontSize:'14px',
                            color:r.rank===1?'#F59E0B':r.rank===2?'#94A3B8':r.rank===3?'#B45309':'rgba(255,255,255,0.3)'}}>
                {r.rank === 1 ? '🥇' : r.rank === 2 ? '🥈' : r.rank === 3 ? '🥉' : `#${r.rank}`}
              </span>
              <div style={{flex:1}}>
                <p style={{fontWeight:'600',fontSize:'14px',color:r.username===user.username?'#F59E0B':'white'}}>
                  {r.name} {r.username===user.username && <span style={{fontSize:'11px',opacity:0.6}}>(you)</span>}
                </p>
                <p style={{fontSize:'12px',color:'rgba(255,255,255,0.4)'}}>@{r.username}</p>
              </div>
              <span style={{fontWeight:'800',fontSize:'16px',color:'#22C55E'}}>
                {r.avg_score ?? r.best_score}%
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
