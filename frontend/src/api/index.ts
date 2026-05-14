import axios from 'axios'
export const api = axios.create({baseURL:'http://127.0.0.1:8000'})
export async function generateMeeting(){const res=await api.post('/api/meeting/generate');return res.data}
export async function getMeeting(id:string|number){const res=await api.get(`/api/meeting/${id}`);return res.data}
export async function generateBroadcast(id:string|number){const res=await api.post(`/api/broadcast/generate/${id}`);return res.data}
export async function uploadPPT(id:string|number, file:File){
  const formData = new FormData()
  formData.append('file', file)
  const res = await api.post(`/api/meeting/${id}/upload-ppt`, formData, {
    headers: {'Content-Type': 'multipart/form-data'}
  })
  return res.data
}
export async function updateSlide(id:string|number, slideIndex:number, data:{title:string, content:string, script:string, recognized_text?:string, duration?:number}){
  const res = await api.put(`/api/meeting/${id}/slides/${slideIndex}`, data)
  return res.data
}
export async function regenerateScript(id:string|number, slideIndex:number){
  const res = await api.post(`/api/meeting/${id}/slides/${slideIndex}/regenerate-script`)
  return res.data
}
export async function generateSlideAudio(id:string|number, slideIndex:number){
  const res = await api.post(`/api/broadcast/generate-slide/${id}/${slideIndex}`)
  return res.data
}
export async function generateAllSlideAudio(id:string|number){
  const res = await api.post(`/api/broadcast/generate-all-slides/${id}`)
  return res.data
}
export async function getConfig(){const res=await api.get('/api/config');return res.data}
export async function updateConfig(data:{LLM_API_KEY?:string, LLM_BASE_URL?:string, LLM_MODEL?:string}){
  const res=await api.put('/api/config', data);return res.data
}
export async function listModels(){const res=await api.get('/api/config/models');return res.data}
export async function recognizeSlideAudio(id:string|number, slideIndex:number){
  const res=await api.post(`/api/asr/recognize/${id}/${slideIndex}`);return res.data
}
export async function recognizeAllSlides(id:string|number){
  const res=await api.post(`/api/asr/recognize-all/${id}`);return res.data
}
export async function updateRecognizedText(id:string|number, slideIndex:number, text:string, duration?:number){
  const res=await api.put(`/api/asr/recognized-text/${id}/${slideIndex}?text=${encodeURIComponent(text)}&duration=${duration || 0}`);return res.data
}
