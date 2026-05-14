from fastapi import APIRouter, HTTPException
from app.services.meeting_service import get_meeting, MEETING_STORE
from app.services.tts_service import generate_audio

router = APIRouter(prefix='/api/broadcast', tags=['broadcast'])

@router.post('/generate/{meeting_id}')
async def create_audio(meeting_id: int):
    meeting = get_meeting(meeting_id)
    if not meeting: raise HTTPException(status_code=404, detail='meeting not found')
    full_script = '\n'.join([s['script'] for s in meeting['slides']])
    audio_url = await generate_audio(full_script, meeting_id)
    meeting['audio_url'] = audio_url
    return meeting

@router.post('/generate-slide/{meeting_id}/{slide_index}')
async def create_slide_audio(meeting_id: int, slide_index: int):
    meeting = get_meeting(meeting_id)
    if not meeting: raise HTTPException(status_code=404, detail='meeting not found')
    if slide_index < 0 or slide_index >= len(meeting['slides']):
        raise HTTPException(status_code=400, detail='Invalid slide index')
    
    # 初始化 slide_audio_urls 列表
    if 'slide_audio_urls' not in meeting or not isinstance(meeting['slide_audio_urls'], list):
        meeting['slide_audio_urls'] = [None] * len(meeting['slides'])
    
    # 确保列表长度足够
    while len(meeting['slide_audio_urls']) < len(meeting['slides']):
        meeting['slide_audio_urls'].append(None)
    
    script = meeting['slides'][slide_index]['script']
    audio_url = await generate_audio(script, meeting_id, slide_index)
    meeting['slide_audio_urls'][slide_index] = audio_url
    
    return meeting

@router.post('/generate-all-slides/{meeting_id}')
async def create_all_slide_audio(meeting_id: int):
    meeting = get_meeting(meeting_id)
    if not meeting: raise HTTPException(status_code=404, detail='meeting not found')
    
    # 初始化 slide_audio_urls 列表
    if 'slide_audio_urls' not in meeting or not isinstance(meeting['slide_audio_urls'], list):
        meeting['slide_audio_urls'] = [None] * len(meeting['slides'])
    
    # 确保列表长度正确
    while len(meeting['slide_audio_urls']) < len(meeting['slides']):
        meeting['slide_audio_urls'].append(None)
    
    for i, slide in enumerate(meeting['slides']):
        audio_url = await generate_audio(slide['script'], meeting_id, i)
        meeting['slide_audio_urls'][i] = audio_url
    
    return meeting
