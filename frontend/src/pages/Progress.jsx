import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, Tooltip } from 'recharts';
import { usersAPI } from '../api/client';

const CAT_COLORS = { kubernetes:'#326CE5',aws:'#FF9900',terraform:'#7B42BC',docker:'#2496ED',cicd:'#F05032' };

export default function Progress({ user }) {
  const [data, setData] = useState(null);

  useEffect(() => { usersAPI.getProgress(user.username).then(r => setData(r.data)); }, [user]);

  if (!data) return <div className="page">Loading...</div>;

  const radarData = data.scores.map(s => ({
    subject: s.category.charAt(0).toUpperCase() + s.category.slice(1),
    score: s.best_score, fullMark: 100,
  }));

  return (
    <div>
      <nav className="nav">
        <span className="nav-brand">🎯 DevOps Quiz</span>
        <div className="nav-links"><Link to="/home">Home</Link><Link to="/leaderboard">Leaderboard</Link></div>
        <span className="nav-user">@{user.username}</span>
      </nav>
      <div className="page">
        <h2 style={{fontSize:'1.6rem',fontWeight:'700',marginBottom:'2rem'}}>My Progress</h2>

        {radarData.length > 0 && (
          <div className="card" style={{marginBottom:'2rem',height:'280px'}}>
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid stroke="rgba(255,255,255,0.1)" />
                <PolarAngleAxis dataKey="subject" tick={{fill:'rgba(255,255,255,0.6)',fontSize:12}} />
                <Radar dataKey="score" stroke="#F59E0B" fill="#F59E0B" fillOpacity={0.15} />
                <Tooltip formatter={v => [`${v}%`, 'Best Score']} contentStyle={{background:'#1a1a2e',border:'1px solid rgba(255,255,255,0.1)'}} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        )}

        <div style={{display:'flex',flexDirection:'column',gap:'0.75rem'}}>
          {data.scores.map(s => (
            <div key={s.category} className="card">
              <div style={{display:'flex',justifyContent:'space-between',marginBottom:'8px'}}>
                <span style={{fontWeight:'600',textTransform:'capitalize'}}>{s.category}</span>
                <span style={{color:CAT_COLORS[s.category],fontWeight:'700'}}>{s.best_score}%</span>
              </div>
              <div style={{background:'rgba(255,255,255,0.06)',borderRadius:'4px',height:'6px',overflow:'hidden'}}>
                <div style={{width:`${s.best_score}%`,height:'100%',background:CAT_COLORS[s.category],borderRadius:'4px',transition:'width 0.8s ease'}}/>
              </div>
              <p style={{fontSize:'12px',color:'rgba(255,255,255,0.4)',marginTop:'6px'}}>{s.attempts} attempt{s.attempts!==1?'s':''}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
