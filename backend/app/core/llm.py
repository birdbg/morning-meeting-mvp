from app.core.config import get_config

def call_llm(prompt: str) -> str:
    api_key = get_config('LLM_API_KEY')
    base_url = get_config('LLM_BASE_URL')
    model = get_config('LLM_MODEL')
    
    if not api_key:
        return ''
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url=base_url)
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {'role': 'system', 'content': '你是制造管控中心智能早会助手，输出正式、简洁、可播报的中文。'},
                {'role': 'user', 'content': prompt},
            ],
            temperature=0.3,
        )
        return resp.choices[0].message.content or ''
    except Exception as e:
        print('LLM 调用失败，转本地规则生成：', e)
        return ''
