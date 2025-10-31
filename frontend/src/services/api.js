import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadDocument = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/api/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  return response.data;
};

export const sendChatMessage = async (sessionId, message) => {
  const response = await api.post('/api/chat', {
    session_id: sessionId,
    message: message,
  });
  
  return response.data;
};

export const generateDocument = async (sessionId, filledValues) => {
  const response = await api.post('/api/generate', {
    session_id: sessionId,
    filled_values: filledValues,
  });
  
  return response.data;
};

export const getDownloadUrl = (sessionId) => {
  return `${API_URL}/api/download/${sessionId}`;
};

export const cleanupSession = async (sessionId) => {
  const response = await api.delete(`/api/session/${sessionId}`);
  return response.data;
};

export default api;

