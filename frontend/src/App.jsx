import { useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Login from './pages/Login';
import Home from './pages/Home';
import Quiz from './pages/Quiz';
import Results from './pages/Results';
import Progress from './pages/Progress';
import Leaderboard from './pages/Leaderboard';
import './App.css';

export default function App() {
  const [user, setUser] = useState(
    () => JSON.parse(localStorage.getItem('quiz_user')) || null
  );

  const handleLogin = (userData) => {
    localStorage.setItem('quiz_user', JSON.stringify(userData));
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('quiz_user');
    setUser(null);
  };

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={!user ? <Login onLogin={handleLogin} /> : <Navigate to="/home" />} />
        <Route path="/home"        element={user ? <Home user={user} onLogout={handleLogout} /> : <Navigate to="/" />} />
        <Route path="/quiz/:category" element={user ? <Quiz user={user} /> : <Navigate to="/" />} />
        <Route path="/results"     element={user ? <Results user={user} /> : <Navigate to="/" />} />
        <Route path="/progress"    element={user ? <Progress user={user} /> : <Navigate to="/" />} />
        <Route path="/leaderboard" element={user ? <Leaderboard user={user} /> : <Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  );
}
