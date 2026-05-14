import axios from 'axios'
export const api = axios.create({baseURL:'http://127.0.0.1:8000'})
export async function generateMeeting(){const res=await api.post('/api/meeting/generate');return res.data}
export async function getMeeting(id:string|number){const res=await api.get(`/api/meeting/${id}`);return res.data}
export async function generateBroadcast(id:string|number){const res=await api.post(`/api/broadcast/generate/${id}`);return res.data}
