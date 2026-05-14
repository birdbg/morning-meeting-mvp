from app.core.config import AUDIO_DIR
from pathlib import Path

async def generate_audio(text: str, meeting_id: int, slide_index: int = None) -> str:
    if slide_index is not None:
        file_name = f"meeting_{meeting_id}_slide_{slide_index}.mp3"
    else:
        file_name = f"meeting_{meeting_id}.mp3"
    file_path = AUDIO_DIR / file_name
    
    try:
        import edge_tts
        communicate = edge_tts.Communicate(text=text, voice='zh-CN-XiaoxiaoNeural', rate='+0%')
        await communicate.save(str(file_path))
        
        # 检查文件是否有效
        if file_path.exists() and file_path.stat().st_size > 100:
            print(f'音频生成成功: {file_path}, 大小: {file_path.stat().st_size} bytes')
        else:
            raise Exception('音频文件太小或不存在')
            
    except Exception as e:
        print('TTS生成失败:', e)
        # 如果失败，删除可能损坏的文件
        if file_path.exists():
            file_path.unlink()
        # 不生成占位文件，让前端知道需要重新生成
        
    return f"/storage/audio/{file_name}"
