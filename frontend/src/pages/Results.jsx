import { useLocation, useNavigate } from 'react-router-dom';

export default function Results({ user }) {
  const { state }  = useLocation();
  const navigate   = useNavigate();
  if (!state) { navigate('/home'); return null; }
  const { result, category } = state;
  const pct = result.percentage;
  const color = pct >= 80 ? '#22C55E' : pct >= 60 ? '#F59E0B' : '#EF4444';
  const msg   = pct >= 80 ? 'Excellent work! 🎉' : pct >= 60 ? 'Good effort! Keep practising.' : 'Keep going — review the explanations.';

  return (
    <div className="page" style={{maxWidth:'560px',textAlign:'center'}}>
      <div style={{fontSize:'5rem',fontWeight:'800',color,margin:'2rem 0 0.5rem'}}>{pct}%</div>
      <p style={{fontSize:'1.1rem',marginBottom:'0.5rem'}}>{result.correct} / {result.total} correct</p>
      <p style={{color:'rgba(255,255,255,0.5)',marginBottom:'2rem'}}>{msg}</p>

      <div style={{display:'flex',gap:'0.75rem',justifyContent:'center',flexWrap:'wrap'}}>
        <button className="btn btn-gold" onClick={() => navigate(`/quiz/${category}`)}>Try Again</button>
        <button className="btn btn-ghost" onClick={() => navigate('/progress')}>My Progress</button>
        <button className="btn btn-ghost" onClick={() => navigate('/home')}>Home</button>
      </div>
    </div>
  );
}
