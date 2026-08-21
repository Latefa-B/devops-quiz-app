import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { quizAPI } from '../api/client';

export default function Quiz({ user }) {
  const { category } = useParams();
  const navigate     = useNavigate();

  const [questions,  setQuestions]  = useState([]);
  const [current,    setCurrent]    = useState(0);
  const [selected,   setSelected]   = useState(null);
  const [answers,    setAnswers]    = useState([]);
  const [timeLeft,   setTimeLeft]   = useState(30);
  const [startTime,  setStartTime]  = useState(Date.now());
  const [revealed,   setRevealed]   = useState(false);

  useEffect(() => {
    quizAPI.getQuestions(category, 5).then(r => {
      setQuestions(r.data.questions);
      setStartTime(Date.now());
    });
  }, [category]);

  const handleNext = useCallback(async () => {
    if (selected === null) return;
    const newAnswers = [...answers, { question_id: questions[current].id, selected_index: selected }];

    if (current + 1 < questions.length) {
      setAnswers(newAnswers); setCurrent(c => c + 1);
      setSelected(null); setTimeLeft(30); setRevealed(false);
    } else {
      const timeTaken = Math.round((Date.now() - startTime) / 1000);
      const res = await quizAPI.submitAttempt({ username: user.username, category, answers: newAnswers, time_taken: timeTaken });
      navigate('/results', { state: { result: res.data, category } });
    }
  }, [selected, answers, current, questions, category, user, navigate, startTime]);

  useEffect(() => {
    if (!questions.length || revealed) return;
    if (timeLeft <= 0) { if (selected === null) setSelected(-1); setRevealed(true); return; }
    const t = setTimeout(() => setTimeLeft(s => s - 1), 1000);
    return () => clearTimeout(t);
  }, [timeLeft, questions.length, revealed, selected]);

  if (!questions.length) return <div className="page" style={{textAlign:'center',paddingTop:'4rem'}}>Loading...</div>;

  const q       = questions[current];
  const timerPct = (timeLeft / 30) * 100;
  const timerCol = timerPct > 50 ? '#22C55E' : timerPct > 25 ? '#F59E0B' : '#EF4444';

  return (
    <div className="page" style={{maxWidth:'640px'}}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',marginBottom:'1.5rem'}}>
        <span style={{fontSize:'13px',color:'rgba(255,255,255,0.5)'}}>{current+1} / {questions.length}</span>
        <div style={{display:'flex',alignItems:'center',gap:'8px'}}>
          <div style={{width:'120px',height:'6px',background:'rgba(255,255,255,0.1)',borderRadius:'3px',overflow:'hidden'}}>
            <div style={{width:`${timerPct}%`,height:'100%',background:timerCol,borderRadius:'3px',transition:'width 1s linear'}}/>
          </div>
          <span style={{fontSize:'14px',fontWeight:'700',color:timerCol,minWidth:'24px'}}>{timeLeft}s</span>
        </div>
        <span className={`badge badge-${q.difficulty}`}>{q.difficulty}</span>
      </div>

      <div className="card" style={{marginBottom:'1.5rem'}}>
        <p style={{fontSize:'1.05rem',lineHeight:'1.6',fontWeight:'500'}}>{q.question}</p>
      </div>

      <div style={{display:'flex',flexDirection:'column',gap:'0.75rem',marginBottom:'1.5rem'}}>
        {q.options.map((opt, i) => {
          let bg = 'rgba(255,255,255,0.04)', border = 'rgba(255,255,255,0.1)';
          if (revealed) {
            if (i === q.answer_index)      { bg = 'rgba(34,197,94,0.12)';  border = '#22C55E'; }
            else if (i === selected)       { bg = 'rgba(239,68,68,0.12)';  border = '#EF4444'; }
          } else if (i === selected)     { bg = 'rgba(37,99,235,0.2)';   border = '#2563EB'; }
          return (
            <button key={i} onClick={() => { if (!revealed) { setSelected(i); setRevealed(true); } }}
                    style={{background:bg,border:`1px solid ${border}`,borderRadius:'8px',
                            padding:'12px 16px',color:'white',textAlign:'left',cursor:revealed?'default':'pointer',
                            fontSize:'14px',lineHeight:'1.5'}}>
              <span style={{opacity:0.4,marginRight:'8px'}}>{String.fromCharCode(65+i)}.</span>{opt}
            </button>
          );
        })}
      </div>

      {revealed && q.explanation && (
        <div style={{background:'rgba(37,99,235,0.1)',border:'1px solid rgba(37,99,235,0.3)',
                     borderRadius:'8px',padding:'1rem',marginBottom:'1.5rem',fontSize:'14px',lineHeight:'1.6'}}>
          <strong style={{color:'#93C5FD'}}>💡 Explanation:</strong> {q.explanation}
        </div>
      )}

      <button className="btn btn-gold" onClick={handleNext} disabled={selected === null}
              style={{width:'100%',justifyContent:'center',padding:'14px',fontSize:'15px'}}>
        {current + 1 < questions.length ? 'Next Question →' : 'Submit Quiz ✓'}
      </button>
    </div>
  );
}
