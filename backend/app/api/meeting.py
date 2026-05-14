from fastapi import APIRouter, HTTPException
from app.services.meeting_service import generate_meeting, get_meeting, list_meetings, update_meeting_file
from app.services.ppt_service import generate_ppt
router = APIRouter(prefix='/api/meeting', tags=['meeting'])
@router.post('/generate')
def create_meeting():
    meeting = generate_meeting()
    ppt_url = generate_ppt(meeting)
    update_meeting_file(meeting['id'], 'ppt_url', ppt_url)
    return get_meeting(meeting['id'])
@router.get('')
def meetings(): return list_meetings()
@router.get('/{meeting_id}')
def detail(meeting_id: int):
    meeting = get_meeting(meeting_id)
    if not meeting: raise HTTPException(status_code=404, detail='meeting not found')
    return meeting
