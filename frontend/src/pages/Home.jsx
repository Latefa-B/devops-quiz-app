import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { quizAPI } from '../api/client';

export default function Home({ user, onLogout }) {
  const [categories, setCategories] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    quizAPI.getCategories().then(r => setCategories(r.data.categories));
  }, []);

  return (
    <div>
      <nav className="nav">
        <span className="nav-brand">🎯 DevOps Quiz</span>
        <div className="nav-links">
          <Link to="/progress">My Progress</Link>
          <Link to="/leaderboard">Leaderboard</Link>
        </div>
        <div style={{display:'flex',alignItems:'center',gap:'12px'}}>
          <span className="nav-user">@{user.username}</span>
          <button className="btn btn-ghost" style={{padding:'6px 14px'}} onClick={onLogout}>Logout</button>
        </div>
      </nav>

      <div className="page">
        <h2 style={{fontSize:'1.6rem',fontWeight:'700',marginBottom:'0.5rem'}}>
          Welcome back, {user.name} 👋
        </h2>
        <p style={{color:'rgba(255,255,255,0.5)',marginBottom:'2rem'}}>Choose a category to start a quiz</p>

        <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(240px,1fr))',gap:'1rem'}}>
          {categories.map(cat => (
            <div key={cat.id} className="card"
                 style={{cursor:'pointer',transition:'transform .15s',borderTop:`3px solid ${cat.color}`}}
                 onClick={() => navigate(`/quiz/${cat.id}`)}
                 onMouseEnter={e => e.currentTarget.style.transform='translateY(-4px)'}
                 onMouseLeave={e => e.currentTarget.style.transform='translateY(0)'}>
              <div style={{fontSize:'2rem',marginBottom:'0.75rem'}}>{cat.icon}</div>
              <h3 style={{fontSize:'1.1rem',fontWeight:'600',marginBottom:'4px',color:cat.color}}>{cat.name}</h3>
              <p style={{fontSize:'13px',color:'rgba(255,255,255,0.4)'}}>5 questions · 30s each</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
