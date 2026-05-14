
from fastapi import APIRouter
from pydantic import BaseModel
from app.core.config import get_all_config, set_config

router = APIRouter(prefix='/api/config', tags=['config'])

class ConfigUpdate(BaseModel):
    LLM_API_KEY: str = ''
    LLM_BASE_URL: str = ''
    LLM_MODEL: str = ''

@router.get('')
def get_config():
    config = get_all_config()
    # 不返回完整的API密钥，只返回部分信息
    if config.get('LLM_API_KEY'):
        key = config['LLM_API_KEY']
        if len(key) > 8:
            config['LLM_API_KEY'] = key[:4] + '*' * (len(key) - 8) + key[-4:]
    return config

@router.put('')
def update_config(config_update: ConfigUpdate):
    data = config_update.dict(exclude_unset=True)
    for key, value in data.items():
        if value is not None:
            set_config(key, value)
    return {'status': 'success', 'message': '配置更新成功'}
