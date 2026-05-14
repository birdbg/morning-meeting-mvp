from app.core.config import AUDIO_DIR
async def generate_audio(text: str, meeting_id: int) -> str:
    file_name = f"meeting_{meeting_id}.mp3"
    file_path = AUDIO_DIR / file_name
    try:
        import edge_tts
        communicate = edge_tts.Communicate(text=text, voice='zh-CN-XiaoxiaoNeural', rate='+0%')
        await communicate.save(str(file_path))
    except Exception as e:
        print('TTS生成失败，生成占位音频文件：', e)
        file_path.write_bytes(b'')
    return f"/storage/audio/{file_name}"
