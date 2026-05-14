from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from app.services.meeting_service import generate_meeting, get_meeting, list_meetings, update_meeting_file, update_meeting_from_ppt, update_slide
from app.services.ppt_service import generate_ppt
from pathlib import Path
from datetime import datetime

router = APIRouter(prefix='/api/meeting', tags=['meeting'])

class SlideUpdate(BaseModel):
    title: str
    content: str
    script: str
    recognized_text: str = ''
    duration: float = 0.0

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

@router.post('/{meeting_id}/upload-ppt')
async def upload_ppt(meeting_id: int, file: UploadFile = File(...)):
    meeting = get_meeting(meeting_id)
    if not meeting: raise HTTPException(status_code=404, detail='meeting not found')
    
    # 保存上传的PPT
    storage_dir = Path(__file__).parent.parent / 'storage' / 'ppt'
    storage_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f"uploaded_{meeting_id}_{timestamp}.pptx"
    file_path = storage_dir / filename
    
    content = await file.read()
    with open(file_path, 'wb') as f:
        f.write(content)
    
    # 更新会议内容
    updated_meeting = update_meeting_from_ppt(meeting_id, str(file_path))
    updated_meeting['ppt_url'] = f"/storage/ppt/{filename}"
    
    return updated_meeting

@router.put('/{meeting_id}/slides/{slide_index}')
def update_single_slide(meeting_id: int, slide_index: int, slide_data: SlideUpdate):
    meeting = get_meeting(meeting_id)
    if not meeting: raise HTTPException(status_code=404, detail='meeting not found')
    if slide_index < 0 or slide_index >= len(meeting['slides']):
        raise HTTPException(status_code=400, detail='Invalid slide index')
    
    updated_meeting = update_slide(meeting_id, slide_index, slide_data.dict())
    return updated_meeting

@router.post('/{meeting_id}/slides/{slide_index}/regenerate-script')
def regenerate_slide_script(meeting_id: int, slide_index: int):
    meeting = get_meeting(meeting_id)
    if not meeting: raise HTTPException(status_code=404, detail='meeting not found')
    if slide_index < 0 or slide_index >= len(meeting['slides']):
        raise HTTPException(status_code=400, detail='Invalid slide index')
    
    slide = meeting['slides'][slide_index]
    # 基于内容重新生成播报稿
    slide['script'] = f"下面播报{slide['title']}。{slide['content']}"
    
    # 清除对应的音频
    if 'slide_audio_urls' in meeting and len(meeting['slide_audio_urls']) > slide_index:
        meeting['slide_audio_urls'][slide_index] = None
    
    return meeting
