import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

export const efficiencyAPI = {
  getEfficiency: (days = 30) => 
    api.get('/efficiency', { params: { days } }),
  
  recalculate: (days = 30) =>
    api.get('/efficiency/recalculate', { params: { days } }),
}

export const weightsAPI = {
  getWeights: () => api.get('/weights'),
  
  updateWeights: (weights) =>
    api.post('/weights/batch', { weights }),
  
  resetWeights: () => api.post('/weights/reset'),
}

export const webhookAPI = {
  gitlab: (data) => api.post('/webhooks/gitlab', data),
  jira: (data) => api.post('/webhooks/jira', data),
  sonarqube: (data) => api.post('/webhooks/sonarqube', data),
}

export default api
