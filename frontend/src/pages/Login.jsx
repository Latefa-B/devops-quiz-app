import { useState } from 'react';
import { usersAPI } from '../api/client';

export default function Login({ onLogin }) {
  const [username, setUsername] = useState('');
  const [error, setError]       = useState('');
  const [loading, setLoading]   = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true); setError('');
    try {
      const res = await usersAPI.login({ username });
      onLogin(res.data.user);
    } catch (err) {
      setError(err.response?.data?.error || 'Login failed');
    } finally { setLoading(false); }
  };

  return (
    <div style={{minHeight:'100vh',display:'flex',alignItems:'center',justifyContent:'center',padding:'2rem'}}>
      <div className="card" style={{width:'100%',maxWidth:'400px',textAlign:'center'}}>
        <div style={{fontSize:'3rem',marginBottom:'0.5rem'}}>🎯</div>
        <h1 style={{fontSize:'1.8rem',fontWeight:'700',color:'#F59E0B',marginBottom:'0.25rem'}}>DevOps Quiz</h1>
        <p style={{color:'rgba(255,255,255,0.5)',marginBottom:'2rem',fontSize:'14px'}}>
          NuTech Academy · Test your DevOps knowledge
        </p>
        <form onSubmit={handleSubmit}>
          <input
            type="text" placeholder="Enter your username"
            value={username} onChange={e => setUsername(e.target.value)}
            style={{width:'100%',padding:'12px 16px',background:'rgba(255,255,255,0.05)',
                    border:'1px solid rgba(255,255,255,0.1)',borderRadius:'8px',
                    color:'white',fontSize:'15px',marginBottom:'1rem',outline:'none'}}
          />
          {error && <p style={{color:'#EF4444',marginBottom:'0.75rem',fontSize:'13px'}}>{error}</p>}
          <button type="submit" className="btn btn-gold"
                  style={{width:'100%',justifyContent:'center',padding:'12px'}}
                  disabled={loading || !username.trim()}>
            {loading ? 'Loading...' : 'Start Quizzing →'}
          </button>
        </form>
      </div>
    </div>
  );
}
