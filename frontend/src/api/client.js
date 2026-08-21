import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || '';

const client = axios.create({ baseURL: `${API_URL}/api` });

export const quizAPI = {
  getCategories:  () => client.get('/quiz/categories'),
  getQuestions:   (cat, count=5) => client.get(`/quiz/questions/${cat}?count=${count}`),
  submitAttempt:  (data) => client.post('/quiz/submit', data),
};

export const usersAPI = {
  login:       (data) => client.post('/users/login', data),
  getProgress: (username) => client.get(`/users/${username}/progress`),
};

export const leaderboardAPI = {
  get: (category=null) => client.get('/leaderboard' + (category ? `?category=${category}` : '')),
};
