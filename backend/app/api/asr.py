from fastapi import APIRouter, HTTPException, UploadFile, File
from app.services.meeting_service import get_meeting
from pathlib import Path
import json

router = APIRouter(prefix='/api/asr', tags=['asr'])

# 模拟语音识别结果（实际项目中应接入真实ASR服务）
MOCK_ASR_RESULT = {
    "text": "各位领导同事，下面开始今日制造管控中心智能早会播报。昨日整体运行基本平稳，生产完成率为98.2%，质量合格率为99.12%，安全事故为0起。",
    "segments": [
        {"start": 0.0, "end": 3.5, "text": "各位领导同事，下面开始今日制造管控中心智能早会播报。"},
        {"start": 3.5, "end": 8.2, "text": "昨日整体运行基本平稳，生产完成率为98.2%。"},
        {"start": 8.2, "end": 12.5, "text": "质量合格率为99.12%，安全事故为0起。"}
    ],
    "duration": 12.5
}

def _distribute_text_to_slides(text: str, slide_count: int) -> list:
    """将长文本按句子分配到各页面"""
    # 按句子分割
    sentences = text.replace('。', '。\n').split('\n')
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # 平均分配
    total = len(sentences)
    per_slide = max(1, total // slide_count)
    
    result = []
    for i in range(slide_count):
        start = i * per_slide
        end = start + per_slide if i < slide_count - 1 else total
        page_text = ' '.join(sentences[start:end])
        result.append(page_text)
    
    return result

@router.post('/recognize/{meeting_id}/{slide_index}')
async def recognize_slide_audio(meeting_id: int, slide_index: int):
    """对指定页面的音频进行语音识别"""
    meeting = get_meeting(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail='meeting not found')
    
    if slide_index < 0 or slide_index >= len(meeting['slides']):
        raise HTTPException(status_code=400, detail='Invalid slide index')
    
    # 检查是否有音频
    audio_url = None
    if meeting.get('slide_audio_urls') and len(meeting['slide_audio_urls']) > slide_index:
        audio_url = meeting['slide_audio_urls'][slide_index]
    
    # 在实际项目中，这里应该调用真实的ASR服务
    # 当前使用模拟结果
    recognized_text = MOCK_ASR_RESULT['text']
    duration = MOCK_ASR_RESULT['duration']
    
    # 更新meeting的slides数据
    meeting['slides'][slide_index]['recognized_text'] = recognized_text
    meeting['slides'][slide_index]['duration'] = duration
    
    return {
        'meeting_id': meeting_id,
        'slide_index': slide_index,
        'recognized_text': recognized_text,
        'duration': duration,
        'segments': MOCK_ASR_RESULT['segments'],
        'audio_url': audio_url
    }

@router.post('/recognize-all/{meeting_id}')
async def recognize_all_slides(meeting_id: int):
    """对所有页面的音频进行语音识别"""
    meeting = get_meeting(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail='meeting not found')
    
    # 在实际项目中，应该依次调用ASR服务
    # 当前使用模拟数据
    results = []
    for i, slide in enumerate(meeting['slides']):
        # 为每一页生成模拟识别结果
        recognized_text = f"第{i+1}页识别文本：{slide.get('script', '')[:50]}..."
        duration = 10.0 + (i * 2)  # 模拟不同页面不同时长
        
        meeting['slides'][i]['recognized_text'] = recognized_text
        meeting['slides'][i]['duration'] = duration
        
        results.append({
            'slide_index': i,
            'recognized_text': recognized_text,
            'duration': duration
        })
    
    return {
        'meeting_id': meeting_id,
        'results': results,
        'total_slides': len(meeting['slides'])
    }

@router.put('/recognized-text/{meeting_id}/{slide_index}')
async def update_recognized_text(meeting_id: int, slide_index: int, text: str, duration: float = 0.0):
    """手动更新识别文本"""
    meeting = get_meeting(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail='meeting not found')
    
    if slide_index < 0 or slide_index >= len(meeting['slides']):
        raise HTTPException(status_code=400, detail='Invalid slide index')
    
    meeting['slides'][slide_index]['recognized_text'] = text
    if duration > 0:
        meeting['slides'][slide_index]['duration'] = duration
    
    return meeting

@router.post('/import-audio/{meeting_id}/{slide_index}')
async def import_audio_for_slide(meeting_id: int, slide_index: int, file: UploadFile = File(...)):
    """上传音频文件并绑定到指定页面"""
    meeting = get_meeting(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail='meeting not found')
    
    if slide_index < 0 or slide_index >= len(meeting['slides']):
        raise HTTPException(status_code=400, detail='Invalid slide index')
    
    # 保存音频文件
    from datetime import datetime
    storage_dir = Path(__file__).parent.parent / 'storage' / 'audio'
    storage_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f"meeting_{meeting_id}_slide_{slide_index}_{timestamp}.mp3"
    file_path = storage_dir / filename
    
    content = await file.read()
    with open(file_path, 'wb') as f:
        f.write(content)
    
    # 更新audio_url
    audio_url = f"/storage/audio/{filename}"
    
    # 初始化slide_audio_urls列表
    if 'slide_audio_urls' not in meeting or not isinstance(meeting['slide_audio_urls'], list):
        meeting['slide_audio_urls'] = [None] * len(meeting['slides'])
    
    while len(meeting['slide_audio_urls']) < len(meeting['slides']):
        meeting['slide_audio_urls'].append(None)
    
    meeting['slide_audio_urls'][slide_index] = audio_url
    
    return {
        'meeting_id': meeting_id,
        'slide_index': slide_index,
        'audio_url': audio_url,
        'file_size': len(content)
    }