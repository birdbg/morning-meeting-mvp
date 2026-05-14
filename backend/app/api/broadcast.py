from fastapi import APIRouter, HTTPException
from app.services.meeting_service import get_meeting, update_meeting_file
from app.services.tts_service import generate_audio
router = APIRouter(prefix='/api/broadcast', tags=['broadcast'])
@router.post('/generate/{meeting_id}')
async def create_audio(meeting_id: int):
    meeting = get_meeting(meeting_id)
    if not meeting: raise HTTPException(status_code=404, detail='meeting not found')
    full_script = '\n'.join([s['script'] for s in meeting['slides']])
    audio_url = await generate_audio(full_script, meeting_id)
    update_meeting_file(meeting_id, 'audio_url', audio_url)
    return get_meeting(meeting_id)
