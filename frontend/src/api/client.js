import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
})

export const endpoints = {
  hcps: () => api.get('/hcps/'),
  searchHcps: (q) => api.get(`/hcps/search?q=${encodeURIComponent(q)}`),
  createHcp: (payload) => api.post('/hcps/', payload),

  listInteractions: (hcpId) =>
    api.get('/interactions/', { params: hcpId ? { hcp_id: hcpId } : {} }),
  createInteraction: (payload) => api.post('/interactions/', payload),
  updateInteraction: (id, payload) => api.put(`/interactions/${id}`, payload),
  interactionHistory: (id) => api.get(`/interactions/${id}/history`),

  sendChatMessage: (payload) => api.post('/chat/', payload),
}
