
from pathlib import Path
from dotenv import load_dotenv, set_key
import os

BASE_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = BASE_DIR.parent / '.env'

# 确保.env文件存在
if not ENV_FILE.exists():
    ENV_FILE.touch()

load_dotenv(ENV_FILE)

# 运行时配置存储
_runtime_config = {
    'LLM_API_KEY': os.getenv('LLM_API_KEY', ''),
    'LLM_BASE_URL': os.getenv('LLM_BASE_URL', 'https://api.openai.com/v1'),
    'LLM_MODEL': os.getenv('LLM_MODEL', 'gpt-4o-mini'),
}

def get_config(key: str) -> str:
    return _runtime_config.get(key, '')

def set_config(key: str, value: str) -> None:
    _runtime_config[key] = value
    # 同步保存到.env文件
    try:
        set_key(str(ENV_FILE), key, value)
    except Exception as e:
        print(f"保存配置到.env失败: {e}")

def get_all_config() -> dict:
    return _runtime_config.copy()

# 保持向后兼容
LLM_API_KEY = _runtime_config['LLM_API_KEY']
LLM_BASE_URL = _runtime_config['LLM_BASE_URL']
LLM_MODEL = _runtime_config['LLM_MODEL']

STORAGE_DIR = BASE_DIR / 'storage'
PPT_DIR = STORAGE_DIR / 'ppt'
AUDIO_DIR = STORAGE_DIR / 'audio'
PPT_SLIDES_DIR = STORAGE_DIR / 'ppt_slides'
PPT_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
PPT_SLIDES_DIR.mkdir(parents=True, exist_ok=True)
