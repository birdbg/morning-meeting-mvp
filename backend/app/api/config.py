
from fastapi import APIRouter
from pydantic import BaseModel
from app.core.config import get_all_config, set_config, get_config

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

@router.get('/models')
def list_models():
    """获取指定Base URL下的可用模型列表"""
    api_key = get_config('LLM_API_KEY')
    base_url = get_config('LLM_BASE_URL')
    
    if not api_key:
        return {'models': [], 'error': '请先配置API Key'}
    
    if not base_url:
        return {'models': [], 'error': '请先配置Base URL'}
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url=base_url)
        models_data = client.models.list()
        models = [m.id for m in models_data.data]
        return {'models': models}
    except Exception as e:
        return {'models': [], 'error': str(e)}
